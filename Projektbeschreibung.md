# Projektbeschreibung

## 📌 Projekt-Statement – Übergabe an VS Code Codex

- **Projekt:** SGK_Library – ELEKTRO Schema (FreeCAD Addon)
- **Stand:** v1.4.20.1_ELEKTRO_pages_switch_reopen_title_libfix_FULL
- **Status:** stabiler Zwischenstand, Architektur steht

## 🎯 Ziel des Projekts

Entwicklung eines elektrischen Schema-Editors in FreeCAD, als eigenständige 2D-Arbeitsfläche (Programm im Programm), vollständig kompatibel mit:

- SGK-Projektverwaltung
- FreeCAD Dokumentenmodell
- späteren Verknüpfungen zu 3D, Assets und DB

Kein klassisches TechDraw, sondern eigener MDI-basierter Schema-Workspace.

## 🧱 Grundarchitektur (IST)

Ein FreeCAD Dokument in einem SGK_Projekt.
Schemas mehrseitig als Dokument 2D kommen in eignen Container.
Jedes Schema hat mehrere Pages (Seiten).
Pages sind keine 3D-Objekte, sondern reine 2D-Datenobjekte.
Darstellung erfolgt über QGraphicsView im QMdiArea.

```text
FreeCAD Projekt
└─ SGK_Schemas (Group)
   └─ Schema001 (Group, GUID)
      └─ Pages (Group)
         ├─ Page001
         ├─ Page002
         └─ ...
```

## 🪟 UI / View-Konzept

- Ein MDI-Fenster pro Schema
- Seitenwechsel lädt Inhalt in dasselbe MDI-Fenster
- Seitenwechsel im selben fenster
- Fenster schliessbar & wieder öffnbar
- Zoom / Pan / Fit / 1:1 funktionieren
- Koordinatensystem: (0,0) links unten, Y-Achse invertiert

**Datei:**
`sgk_library/elektro/ui/schema_mdi_view.py`

## 🗂 Seiten-Logik

Aktive Seite wird im Dokument gespeichert:

- `Doc.SGK_active_page`

Seiten haben Properties:

- `SGK_page_w_mm`
- `SGK_page_h_mm`
- `SGK_page_title`

Page-Titel wird im View-Header gerendert.
Seitenliste im Panel ist synchron zum Dokument.

**Commands:**

- `sgk_library/elektro/commands/schema_pages.py`
- `sgk_library/elektro/commands/page_tools.py`

**Toolbar:**

- Seite +
- Seite –
- Titel setzen

## 🧭 ElektroPanel (linkes Dock)

**Datei:**
`sgk_library/elektro/ui/panel.py`

**Funktionen:**

- Seitenliste (Page001…)
- Klick auf Seite → öffnet / fokussiert Schema-MDI
- Library Manager Button funktioniert wieder
- Kein Tab-System mehr → 2-Spalten-Layout mit Scrollbars

**Wichtig:**

Panel hat Methode:

- `open_library_manager()`

(Alias, nicht umbennen → stabil für Toolbar)

## 📚 Symbol Library (DB)

- QElectroTech Import abgeschlossen
- ~8593 Symbole in DB
- Kategorienbaum + Icon-Grid laden korrekt
- Library Manager ist vorhanden, aber noch nicht integriert in Schema-View
- Symbole werden NOCH NICHT platziert

## ✅ Aktuell funktionierend

- Schema erstellen
- Mehrere Pages pro Schema
- Page wechseln
- Page schliessen & erneut öffnen
- Page-Titel setzen
- MDI stabil (kein Zombie-Fenster)
- Panel stabil
- Toolbar stabil

## ❌ Noch NICHT implementiert (TODO)

### Phase 2.2 – Symbol & Logik

- Symbol aus Library auf Page platzieren
- Pins anzeigen und anpassen
- Pins visuell verschiebbar
- Netze / Linien zwischen Pins
- Seitenverweise (Pfeile → Zielseite/Zielobjekt)
- Dropdown-Suche für Symbole (Toolbar)
- Referenzlogik: Sicherung → Relaiskontakt auf anderer Seite

## ⚠️ Wichtige Design-Entscheidungen

- KEIN TechDraw verwenden
- KEINE 3D-Blätter
- Pages sind reine Datenobjekte + 2D View
- MDI-Fenster ist Schema-zentriert, nicht Page-zentriert

Alles schema-relevant MUSS im Dokument speicherbar sein (DB-ready).

## 🧠 Empfehlung für Weiterarbeit

Nächster sauberer Schritt:

### Phase 2.2.1

- Das MID fertig stellen
- Symbole Katalog und auswahlfenster als docfenster bei Tap Daten anbringen
- Symbol als QGraphicsItem auf Page platzieren
- Speicherung der Platzierung im Page-Objekt
- Redraw beim Page-Wechsel
