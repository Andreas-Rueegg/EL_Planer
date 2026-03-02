# TITLEBLOCK DB INTEGRATION - Analyse (SGK_Library)

Stand: 2026-02-03

## Eingangslage
- Quelle: `titleblocks/*.titleblock`
- Format: XML (`<titleblocktemplate ...>`) aus QElectroTech-Umfeld.
- Inhalt:
  - `information`
  - `logos` (teils grosse eingebettete SVG/Base64-Daten)
  - `grid` mit `field`-Definitionen
  - Variablen-Placeholder in `%name`-Form

## Kurzbefund (Dateianalyse)
- Gefundene Dateien: 10
- Gemischte Qualitaet:
  - Einige Templates mit klaren Variablen (`%title`, `%author`, ...)
  - Einige praktisch ohne Variablen (z. B. nur statische Inhalte)
- Beispiel-Auswertung (automatisch gescannt):
  - `default.titleblock`: vars=5, named_fields=5
  - `DIN_A4.titleblock`: vars=14, named_fields=23
  - `A4_1.titleblock`: vars=12, named_fields=15
  - `ISO7200_A4_V1.titleblock`: vars=0, named_fields=17

## Zielbild fuer FreeCAD (stabil)
- Ein Schema hat:
  - 1x `master_titleblock_id`
  - 1x `master_variables` (dict)
- Jede Seite hat optional:
  - `titleblock_id` (Override)
  - `variables` (page overrides)
- Aufloesungslogik je Seite:
  1) `page.titleblock_id` falls gesetzt
  2) sonst `schema.master_titleblock_id`
  3) sonst Fallback `default`
- Variablen-Merge:
  - `effective = system_defaults + schema.master_variables + page.variables`

## Empfohlene DB-Tabellen

### 1) Template-Kopf
- Tabelle: `sgk_elec_titleblock_template`
- Felder:
  - `id` (PK)
  - `code` (unique, stabil)
  - `name`
  - `format_default` (`A4..A0`)
  - `orientation_default` (`portrait|landscape`)
  - `xml_raw` (LONGTEXT oder LONGBLOB)
  - `sha256` (unique)
  - `is_active` (bool)
  - `created_at`, `updated_at`

### 2) Template-Variablenkatalog
- Tabelle: `sgk_elec_titleblock_var`
- Felder:
  - `id` (PK)
  - `template_id` (FK)
  - `var_name` (z. B. `title`, `author`)
  - `label`
  - `default_value`
  - `sort_order`

### 3) Projekt-/Seiten-Zuweisung (optional DB-seitig)
- Entweder in bestehendem Seiten-JSON belassen (einfach)
- Oder normalisiert:
  - `sgk_elec_schema_master_template`
  - `sgk_elec_schema_page_template`

## Importstrategie (stabil)
1. Filesystem-Import aus `titleblocks/` via Admin-Dialog.
2. Jede Datei:
   - XML parse + Validation
   - `sha256` bilden
   - falls Hash schon existiert -> skip/update
3. Variablen (`%...`) und `field name` extrahieren.
4. Transaktion pro Template (atomic).
5. Fehler in Import-Log schreiben (Datei + Grund).

## Renderingstrategie in FreeCAD
- In MDI pro Seitenwechsel:
  - aktives Template laden (ggf. Cache nach `template_id+sha256`)
  - effective variables aufloesen
  - vorberechnetes `QGraphicsItem`-Layer fuer Titleblock zeichnen
- Caching:
  - In-Memory cache keyed by `template_id + sha256`
  - nur invalidieren bei Template-Update

## Sicherheits-/Stabilitaetspunkte
- Keine direkte Ausfuehrung von eingebettetem Script/XML-externen Referenzen.
- Groesse limitieren (z. B. max 5 MB je Template) fuer UI-Stabilitaet.
- Parse-Timeout/Fehlerbehandlung beim Import.
- Immer Fallback-Template verfuegbar halten.

## Nächste konkrete Umsetzungsschritte
1. DB-Migration fuer `sgk_elec_titleblock_template` + `sgk_elec_titleblock_var`.
2. Importer-Modul `sgk_library/elektro/titleblock_importer.py` bauen.
3. Popup im MDI:
   - Master-Template waehlen
   - Seite: Template Override + Variableneditor
4. Seite-JSON erweitern um:
   - `titleblock_id`
   - `variables` dict
5. Draw-Layer fuer titleblock in `schema_mdi_view.py` integrieren.

## Bewertung
- Ein stabiler DB-Einbau ist **klar moeglich**.
- Technisch risikoarm, wenn Import validiert, Hash-basiert versioniert und Rendering gecacht wird.
- Empfehlung: zuerst DB + Import, dann Popup + Zuordnung, danach Render-Layer.
