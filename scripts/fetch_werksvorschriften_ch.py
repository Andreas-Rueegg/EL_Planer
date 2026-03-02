#!/usr/bin/env python3
"""Fetch Swiss electricity grid operators and download Werksvorschriften PDFs."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable


SPARQL_ENDPOINT = "https://lindas.admin.ch/query"
SPARQL_QUERY = """
PREFIX schema: <http://schema.org/>
SELECT ?org ?name ?url
FROM <https://lindas.admin.ch/elcom/electricityprice>
WHERE {
  ?org a schema:Organization ;
       schema:name ?name .
  OPTIONAL { ?org schema:url ?url }
}
ORDER BY LCASE(STR(?name))
"""

USER_AGENT = "Mozilla/5.0 (compatible; SGK-Library-EVU-Crawler/1.0; +https://example.invalid)"
TIMEOUT_SECONDS = 20
MAX_HOME_LINKS = 400
MAX_SUBPAGES = 8
MAX_PDFS_PER_OPERATOR = 6
MAX_THREADS = 10
MAX_PDF_SIZE = 50 * 1024 * 1024

KEYWORDS = [
    "werksvorschrift",
    "werksvorschriften",
    "werkvorschrift",
    "werkvorschriften",
    "wv-ch",
    "wvch",
    "anschlussbedingungen",
    "technische anschlussbedingungen",
    "netzanschluss",
    "raccordement",
    "conditions de raccordement",
    "prescriptions",
    "allacciamento",
    "condizioni di allacciamento",
]

SECONDARY_HINTS = [
    "downloads",
    "download",
    "dokumente",
    "documents",
    "publikationen",
    "service",
    "netz",
    "strom",
]


@dataclass
class Operator:
    org_uri: str
    name: str
    website: str


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[tuple[str, str]] = []
        self._href: str | None = None
        self._txt: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "a":
            return
        href = None
        for k, v in attrs:
            if k.lower() == "href":
                href = v
                break
        if href:
            self._href = href.strip()
            self._txt = []

    def handle_data(self, data: str) -> None:
        if self._href is not None and data:
            self._txt.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "a" and self._href is not None:
            text = " ".join(t.strip() for t in self._txt if t.strip())
            self.links.append((self._href, text.strip()))
            self._href = None
            self._txt = []


def slugify(text: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "_", text).strip("_").lower()
    return clean[:120] or "operator"


def sanitize_url(url: str) -> str:
    """Percent-encode unsafe URL characters while preserving URL structure."""
    p = urllib.parse.urlsplit((url or "").strip())
    scheme = p.scheme or "https"
    netloc = p.netloc
    path = urllib.parse.quote(urllib.parse.unquote(p.path or "/"), safe="/:@%._-~+")
    query = urllib.parse.quote(urllib.parse.unquote(p.query or ""), safe="=&;%:@%._-~+/?")
    fragment = urllib.parse.quote(urllib.parse.unquote(p.fragment or ""), safe=":@%._-~+")
    return urllib.parse.urlunsplit((scheme, netloc, path, query, fragment))


def request_url(url: str) -> tuple[bytes, str, str]:
    req = urllib.request.Request(sanitize_url(url), headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
        data = resp.read()
        ctype = resp.headers.get("Content-Type", "")
        final_url = resp.geturl()
    return data, ctype, final_url


def get_operators() -> list[Operator]:
    params = urllib.parse.urlencode({"query": SPARQL_QUERY})
    url = f"{SPARQL_ENDPOINT}?{params}"
    xml_data, _, _ = request_url(url)
    root = ET.fromstring(xml_data)
    ns = {"s": "http://www.w3.org/2005/sparql-results#"}
    out: list[Operator] = []
    for res in root.findall(".//s:result", ns):
        row: dict[str, str] = {}
        for b in res.findall("s:binding", ns):
            key = b.attrib.get("name", "")
            val = ""
            for node_name in ("uri", "literal", "bnode"):
                node = b.find(f"s:{node_name}", ns)
                if node is not None and node.text:
                    val = node.text.strip()
                    break
            row[key] = val
        out.append(
            Operator(
                org_uri=row.get("org", ""),
                name=row.get("name", "").strip(),
                website=row.get("url", "").strip(),
            )
        )
    return out


def normalize_website(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""
    if url.startswith("http://") or url.startswith("https://"):
        return sanitize_url(url)
    return sanitize_url("https://" + url.lstrip("/"))


def is_pdf_link(url: str) -> bool:
    u = url.lower()
    return ".pdf" in u


def link_score(url: str, text: str) -> int:
    s = f"{url} {text}".lower()
    score = 0
    for kw in KEYWORDS:
        if kw in s:
            score += 10
    for hint in SECONDARY_HINTS:
        if hint in s:
            score += 1
    return score


def extract_links(html_bytes: bytes, base_url: str) -> list[tuple[str, str]]:
    try:
        html = html_bytes.decode("utf-8", errors="replace")
    except Exception:
        return []
    parser = LinkParser()
    try:
        parser.feed(html)
    except Exception:
        return []

    links: list[tuple[str, str]] = []
    for href, text in parser.links[:MAX_HOME_LINKS]:
        href = (href or "").strip()
        if not href:
            continue
        if href.startswith("#") or href.startswith("mailto:") or href.startswith("javascript:") or href.startswith("tel:"):
            continue
        abs_url = sanitize_url(urllib.parse.urljoin(base_url, href))
        links.append((abs_url, text))
    return links


def same_domain(a: str, b: str) -> bool:
    pa = urllib.parse.urlparse(a)
    pb = urllib.parse.urlparse(b)
    ha = (pa.hostname or "").lower()
    hb = (pb.hostname or "").lower()
    if not ha or not hb:
        return False
    return ha == hb or ha.endswith("." + hb) or hb.endswith("." + ha)


def dedupe_keep_order(items: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for it in items:
        if it in seen:
            continue
        seen.add(it)
        out.append(it)
    return out


def fetch_html_with_fallback(url: str) -> tuple[bytes, str, str]:
    attempts = [url]
    p = urllib.parse.urlparse(url)
    if p.scheme == "https":
        attempts.append(urllib.parse.urlunparse(("http", p.netloc, p.path, p.params, p.query, p.fragment)))
    elif p.scheme == "http":
        attempts.append(urllib.parse.urlunparse(("https", p.netloc, p.path, p.params, p.query, p.fragment)))

    last_err: Exception | None = None
    for u in dedupe_keep_order(attempts):
        try:
            data, ctype, final_url = request_url(u)
            if "text/html" in ctype.lower() or "<html" in data[:500].decode("latin-1", errors="ignore").lower():
                return data, ctype, final_url
        except Exception as e:  # noqa: PERF203
            last_err = e
    if last_err:
        raise last_err
    raise RuntimeError(f"Cannot fetch HTML from {url}")


def download_pdf(url: str, target_file: Path) -> tuple[bool, str, int, str]:
    try:
        data, ctype, final_url = request_url(url)
    except Exception as e:
        return False, f"request_error: {e}", 0, ""

    if len(data) > MAX_PDF_SIZE:
        return False, f"file_too_large: {len(data)}", len(data), final_url

    looks_pdf = data.startswith(b"%PDF-") or "pdf" in ctype.lower() or ".pdf" in final_url.lower()
    if not looks_pdf:
        return False, f"not_pdf_content_type: {ctype}", len(data), final_url

    target_file.parent.mkdir(parents=True, exist_ok=True)
    target_file.write_bytes(data)
    sha = hashlib.sha256(data).hexdigest()
    return True, sha, len(data), final_url


def collect_pdf_candidates(home_url: str, home_html: bytes) -> list[str]:
    links = extract_links(home_html, home_url)

    scored_pdf: list[tuple[int, str]] = []
    scored_pages: list[tuple[int, str]] = []
    for url, text in links:
        if not same_domain(home_url, url):
            continue
        score = link_score(url, text)
        if is_pdf_link(url):
            if score > 0:
                scored_pdf.append((score, url))
        else:
            if score > 0:
                scored_pages.append((score, url))

    scored_pdf.sort(key=lambda x: x[0], reverse=True)
    scored_pages.sort(key=lambda x: x[0], reverse=True)

    pdf_candidates = [u for _, u in scored_pdf]
    pages = dedupe_keep_order([u for _, u in scored_pages])[:MAX_SUBPAGES]

    for page_url in pages:
        try:
            page_html, _, final_url = fetch_html_with_fallback(page_url)
        except Exception:
            continue
        for u, txt in extract_links(page_html, final_url):
            if not same_domain(home_url, u):
                continue
            if is_pdf_link(u) and link_score(u, txt) > 0:
                pdf_candidates.append(u)

    return dedupe_keep_order(pdf_candidates)[:MAX_PDFS_PER_OPERATOR]


def write_csv(path: Path, rows: list[dict[str, str]], headers: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in rows:
            writer.writerow({h: row.get(h, "") for h in headers})


def main() -> int:
    run_date = date.today().isoformat()
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("downloads") / f"werksvorschriften_ch_{run_date}"
    pdf_dir = out_dir / "pdfs"
    out_dir.mkdir(parents=True, exist_ok=True)
    pdf_dir.mkdir(parents=True, exist_ok=True)

    print("Fetching operator list from ElCom/LINDAS ...")
    operators = get_operators()
    print(f"Operators found: {len(operators)}")

    ops_rows: list[dict[str, str]] = []
    for op in operators:
        ops_rows.append(
            {
                "org_uri": op.org_uri,
                "name": op.name,
                "website_raw": op.website,
                "website_normalized": normalize_website(op.website),
            }
        )
    write_csv(
        out_dir / "operators.csv",
        ops_rows,
        ["org_uri", "name", "website_raw", "website_normalized"],
    )

    work_items = [op for op in operators if normalize_website(op.website)]
    print(f"Operators with website: {len(work_items)}")

    lock = threading.Lock()
    download_rows: list[dict[str, str]] = []
    status_rows: list[dict[str, str]] = []
    sha_to_file: dict[str, str] = {}

    def process_operator(op: Operator) -> None:
        website = normalize_website(op.website)
        op_slug = slugify(op.name)
        row_base = {
            "org_uri": op.org_uri,
            "name": op.name,
            "website": website,
        }
        try:
            home_html, _, home_final = fetch_html_with_fallback(website)
        except Exception as e:
            with lock:
                status_rows.append({**row_base, "status": "homepage_error", "detail": str(e), "found_pdfs": "0"})
            return

        candidates = collect_pdf_candidates(home_final, home_html)
        if not candidates:
            with lock:
                status_rows.append({**row_base, "status": "no_candidate", "detail": "", "found_pdfs": "0"})
            return

        found = 0
        for idx, pdf_url in enumerate(candidates, start=1):
            parsed = urllib.parse.urlparse(pdf_url)
            name_hint = Path(parsed.path).name or f"doc_{idx}.pdf"
            if not name_hint.lower().endswith(".pdf"):
                name_hint = f"{name_hint}.pdf"
            clean_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", name_hint)[:120]
            target = pdf_dir / f"{op_slug}__{idx:02d}__{clean_name}"

            ok, info, size, final_url = download_pdf(pdf_url, target)
            if ok:
                sha = info
                with lock:
                    if sha in sha_to_file:
                        try:
                            target.unlink(missing_ok=True)
                        except Exception:
                            pass
                        local_path = sha_to_file[sha]
                    else:
                        sha_to_file[sha] = str(target)
                        local_path = str(target)

                    download_rows.append(
                        {
                            **row_base,
                            "pdf_url": pdf_url,
                            "pdf_final_url": final_url,
                            "local_path": local_path,
                            "bytes": str(size),
                            "sha256": sha,
                            "status": "downloaded",
                            "detail": "",
                        }
                    )
                found += 1
            else:
                with lock:
                    download_rows.append(
                        {
                            **row_base,
                            "pdf_url": pdf_url,
                            "pdf_final_url": final_url,
                            "local_path": "",
                            "bytes": str(size),
                            "sha256": "",
                            "status": "failed",
                            "detail": info,
                        }
                    )

        with lock:
            status_rows.append({**row_base, "status": "processed", "detail": "", "found_pdfs": str(found)})

    started = time.time()
    with ThreadPoolExecutor(max_workers=MAX_THREADS) as ex:
        futs = [ex.submit(process_operator, op) for op in work_items]
        done = 0
        total = len(futs)
        for fut in as_completed(futs):
            done += 1
            if done % 25 == 0 or done == total:
                elapsed = time.time() - started
                print(f"Progress: {done}/{total} in {elapsed:.1f}s")
            try:
                fut.result()
            except Exception as e:
                print(f"Worker error: {e}", file=sys.stderr)

    write_csv(
        out_dir / "download_log.csv",
        download_rows,
        ["org_uri", "name", "website", "pdf_url", "pdf_final_url", "local_path", "bytes", "sha256", "status", "detail"],
    )
    write_csv(
        out_dir / "status_log.csv",
        status_rows,
        ["org_uri", "name", "website", "status", "detail", "found_pdfs"],
    )

    downloaded_ok = sum(1 for r in download_rows if r.get("status") == "downloaded")
    failed = sum(1 for r in download_rows if r.get("status") == "failed")
    ops_with_docs = sum(1 for r in status_rows if int(r.get("found_pdfs", "0") or "0") > 0)
    summary = {
        "date": run_date,
        "operators_total": len(operators),
        "operators_with_website": len(work_items),
        "operators_processed": len(status_rows),
        "operators_with_downloads": ops_with_docs,
        "pdf_downloaded": downloaded_ok,
        "pdf_failed": failed,
        "output_dir": str(out_dir.resolve()),
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
