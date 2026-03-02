# UEBERGABE - SGK_Library (FreeCAD ELEKTRO)

Stand: 2026-03-01



## Session Update 2026-03-01 15:37 (Handover fuer neue Session)
- Branch:
  - `pin-connection-controller`
  - HEAD: `7261c00`
- Nicht committed (WIP):
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/pin_connection_control.py`
- WIP-Inhalt:
  - Gruppenkopf-Selection/Visibility im Shapes-Tab erweitert.
  - Symbol-Insert Rechtsklick-Regel (Delete nur auf Symbol; leer beendet Tool).
  - Pfeiltasten fuer Verschieben selektierter Shapes eingebunden.
  - Auto-Gruppierung bei Pin-Connect + Basis-Achsenlock im Connection Pin Control.
- Pflicht vor Fortsetzung:
  - WIP im UI verifizieren.
  - Danach committen oder sauber zurueckrollen.
## Verbindliche Arbeitsanweisung (neu)
- Revisionshistorie ist Pflicht: `REVISION_HISTORY.md` immer vor und nach jeder Code-Aenderung pflegen.
- Vor Aenderung: neuen Eintrag mit `Status: PLANNED`.
- Nach Aenderung: denselben Eintrag mit `Status: DONE` oder `PARTIAL` aktualisieren.
- Jeder Eintrag muss enthalten: Ziel, Dateien, Ergebnis, TODO offen, Bugs (open/closed).
- Lokaler Commit nach jeder sinnvollen Aenderung ist Pflicht (keine Sammel-Commits ueber zu viele Themen).
- Stable Code nicht ohne klaren Root-Cause anfassen.

## Session-Kontext
- Projekt: SGK_Library, ELEKTRO Schema-Editor als eigenes 2D-MDI im FreeCAD.
- Zielmodell: Ein Schema hat ein Dokumentobjekt im Baum; Seiten leben intern im Schema-Dokument (kein Pages-Ordner, keine Page-Objekte im Baum).
- APN-Anforderung: Seiten sind immer fortlaufend 1..N (Page001..PageNNN).

## Session Update 2026-03-01 (Multiline V2 finalisiert + Master-Merge)
- Status: DONE
- Branch-Stand:
  - `schema-design` in `master` gemerged (`4ad483f`).
- Abgeschlossene Kernthemen:
  - Connection-Pin- und Dock-Mapping in V2 stabilisiert (inkl. Reihenfolge-/Mapping-Kopplung).
  - Corner-Hook fuer V2 sauber getrennt und in den Klickfluss integriert.
  - Corner-Flip per `CTRL` in der Ghost-View angebunden.
  - Quick-Select neben Ribbon-Multiline-V2 als Runtime-Master eingebunden.
  - Shape-Fadein fuer selektierte Linien erweitert (u.a. Start/Endtyp, Farbe, Dicke, Label sichtbar/Position).
  - Tooltip fuer Ribbon-Mehrfachtool mit Zusatz-Tastenbeschreibung hinzugefuegt.
  - Andock-Endpunktfuehrung auf Mausfokus fuer Master-Linie verbessert.
- Wichtig fuer Folgesessions:
  - Keine V1/V2-Mischlogik im Template; V2-Engine bleibt primar in `multiline_v2_tool.py`.
  - Bei Geometrieproblemen zuerst Runtime-Log sammeln, dann Root-Cause fixen.
  - `Log/` bleibt lokal und wird nicht mit committed.


## In dieser Session umgesetzt

### 1) Datenmodell auf internes Seitenmodell umgebaut
- Datei: `sgk_library/elektro/commands/schema_pages.py`
- Seiten werden in `SGK_pages_json` im Schema-Dokument gespeichert.
- Struktur im Baum: `SGK_Schemas -> SchemaXXX -> Dokument`.
- Legacy-Migration: alte `Pages/Page001..`-Objekte werden gelesen, in JSON migriert und aus dem Baum entfernt.
- Fortlaufende Renummerierung wird bei Save/Move/Insert/Delete erzwungen.

### 2) Aktives/markiertes Schema priorisiert
- `get_active_schema(..., prefer_selection=True)` nimmt die aktuelle Baum-Auswahl als Quelle.
- `set_active_schema(...)` setzt zusätzlich die Baum-Selektion sichtbar auf das aktive Schema.

### 3) Doppelklick-Verhalten angepasst
- Schema-Doppelklick oeffnet MDI (gewollt).
- Dokument-Doppelklick ist absichtlich deaktiviert (`return False`), um Fehlverhalten beim Reopen zu vermeiden.

### 4) MDI-Seitenmanager erweitert
- Datei: `sgk_library/elektro/ui/schema_mdi_view.py`
- Neue Navigation: `<<`, `<`, `>`, `>>`.
- Linke Seitenleiste (Kastenliste) mit Aktionen:
  - `+` (Seite hinten anhaengen)
  - `Einf` (nach aktueller einfuegen)
  - `-` (loeschen)
  - `Name` (Seitentitel umbenennen)
  - `^`, `v` (hoch/runter)
  - `Move` (direkt auf Zielposition verschieben)
- Bei Verschieben bleibt Nummerierung immer konsistent 1..N (APN-konform).
- Kontextmenue in der Seitenliste deckt Copy/Rename/Insert/Delete ab.

### 5) Pro-Seite Seiten-Settings
- Format pro Seite: `A4/A3/A2/A1/A0`.
- Orientierung pro Seite: `Portrait/Landscape`.
- Speicherung pro Seite in JSON (`format`, `orientation`, `w_mm`, `h_mm`, `template`).
- MDI-Toolbar hat Combos fuer Format und Orientierung.
- Orientation-Auswahl ist icon-basiert (kein Text im Dropdown).

### 6) Commands/Integration angepasst
- Datei: `sgk_library/elektro/commands/page_tools.py`
  - Add/Delete/Title laufen auf dem aktiven/markierten Schema.
- Datei: `sgk_library/elektro/commands/open_schema_view.py`
  - `Schema Ansicht` oeffnet markiertes/aktives Schema.
- Datei: `sgk_library/elektro/commands/schema_init.py`
  - erstellt Schema + Dokumentobjekt und oeffnet Ansicht.

### 7) MDI UX + Seitenliste erweitert (Update)
- Feldbreite der Seitenliste im MDI reduziert.
- Kontextmenue fuer Seitenliste:
  - Seite davor einfuegen
  - Seite danach einfuegen
  - Seite kopieren
  - Titel umbenennen
  - Seite loeschen
- Drag & Drop fuer Seiten-Reihenfolge aktiv.
- APN-konforme Renummerierung nach DnD ueber `reorder_pages(...)`.
- Wichtiger Fix: Reorder/Move persistiert jetzt korrekt (kein Ruecksortieren nach alter Seitennummer).

### 8) Titleblock-Analyse fuer DB-Integration
- Analyse-Datei neu: `TITLEBLOCK_DB_INTEGRATION.md`
- Quelle geprueft: `titleblocks/*.titleblock`
- Ergebnis: stabiler DB-Einbau moeglich (Hash-Versionierung, Import-Validation, Master + Seite-Override).

### 9) Titleblock-Importformular + DB-Kompatibilitaet
- Datei: `sgk_library/elektro/ui/library_manager_dialog.py`
  - Neuer Tab: `Import Titleblocks`
  - Scan von `*.titleblock`
  - DB-Statusanzeige fuer `sgk_elec_titleblock*`
  - Import-Start aus dem Dialog
- Datei: `sgk_library/elektro/db.py`
  - DB-Driver Fallback: erst `pymysql`, sonst `mysql.connector`.
- Neue Icons:
  - `Resources/icons/sgk_orientation_portrait.svg`
  - `Resources/icons/sgk_orientation_landscape.svg`
  - `Resources/icons/sgk_schema_edit_sample.svg`
- MDI hat zusaetzliche Edit-Toolbar (aktive Seite) mit Sample-Icon-Aktion.

### 10) Titleblock-Importer neu (exakt auf reale Tabellen)
- Neue Datei: `sgk_library/elektro/importer/titleblock_importer.py`
- Feste Zieltabellen:
  - `sgk_elec_titleblock_template`
  - `sgk_elec_titleblock_field`
  - `sgk_elec_titleblock_import_log`
- Importablauf:
  - Parse `.titleblock` XML (Name + Grid-Fields + Variablen)
  - Upsert Template per `xml_hash` (Fallback `source_file`)
  - Field-Saetze fuer Template neu schreiben
  - Import-Log Eintrag erstellen
- `library_manager_dialog.py` wurde auf dieses Modul umgestellt (statt generischer Heuristik).
- Validierter Stand:
  - Tabellen vorhanden, keine fehlend.
  - `titleblocks/` Scan liefert 10 Dateien, 0 Fehler.

### 11) MDI Template-Workflow (Auswahl + Editor + Zuweisung)
- Datei: `sgk_library/elektro/ui/schema_mdi_view.py`
  - Top-Toolbar: Seiten-Umbenennen oben entfernt.
  - Neuer Button `Template` oeffnet separates Auswahlfenster.
  - Bei Zuweisung:
    - Wenn mehrere Seiten: Nachfrage `alle Seiten` oder `nur Seite 1`.
    - Regel erzwungen: Seite 1 hat immer Template-Zuweisung.
  - Template-Zone unten im Blatt gezeichnet; Hoehe wird aus Template-Daten berechnet.
  - Rechtsklick/Doppelklick in Template-Zone oeffnet Variablen-Dialog.
- Neue Datei: `sgk_library/elektro/ui/template_editor_dialog.py`
  - `TemplateSelectDialog` mit rechter Aktionsspalte:
    - `1) Add zur Seite`
    - `2) Edit Template`
  - `TemplateEditorDialog` (separates Popup) mit Menues:
    - Datei / Feld / Format
    - Schriftart/Schriftgroesse je Feld editierbar.
- Datei: `sgk_library/elektro/commands/schema_pages.py`
  - Seiten-JSON erweitert um:
    - `titleblock_id`
    - `tb_detached`
    - `tb_vars`
  - Schema-Dokument erweitert um:
    - `SGK_tb_master_template_id`
    - `SGK_tb_master_vars_json`
  - Neue API:
    - `assign_titleblock(...)`
    - `get_effective_page_variables(...)`
    - `set_page_template_variables(...)`
    - `set_master_template_variables(...)`

### 12) Logo-DB Tabelle erstellt
- Datei: `sgk_library/elektro/importer/titleblock_importer.py`
  - Funktion `ensure_logo_table(conn)` legt an:
    - `sgk_elec_titleblock_logo`
      - `id`, `name`, `mime_type`, `image_blob`, `image_hash`, `is_active`, Timestamps
- Tabelle wird beim Oeffnen der Template-Auswahl automatisch sichergestellt.

### 13) Template sichtbar rendern + 2-Spalten-Editor
- Datei: `sgk_library/elektro/ui/schema_mdi_view.py`
  - Template-Zone rendert jetzt echte Feldgrenzen (Linien) und Feldtexte.
  - Werte mit Platzhaltern (`%var`, `%{var}`) werden gegen aktive Variablen aufgeloest.
- Datei: `sgk_library/elektro/ui/template_editor_dialog.py`
  - Editor wurde auf 2-Spalten-Layout umgebaut:
    - Links: Templateansicht (klickbar, Feldauswahl)
    - Rechts: Bearbeitungsoptionen fuer markiertes Feld
  - Live-Preview bei Aenderungen.
- Datei: `sgk_library/elektro/importer/titleblock_importer.py`
  - Neue Utility: `resolve_text_with_variables(...)`.

### 14) QET-nahe Geometrie-Interpretation (Masse/Fit)
- Datei: `sgk_library/elektro/importer/titleblock_importer.py`
  - Neue Grid-Parser:
    - `_parse_grid_tokens(...)`
    - `_col_sizes_from_tokens(...)`
    - `_row_sizes_from_tokens(...)`
    - `parse_template_layout(...)`
  - `cols` werden QET-nah interpretiert (`t..%`, `r..%`), `rows` als absolute Einheiten.
- Datei: `sgk_library/elektro/ui/schema_mdi_view.py`
  - Template passt sich an Seiteninnenbreite an (mit Druckrand).
  - Feldpositionen basieren auf realer Grid-Geometrie statt gleichmaessiger Zeilen-/Spaltenaufteilung.
- Datei: `sgk_library/elektro/ui/template_editor_dialog.py`
  - Editor-Vorschau nutzt dieselbe Grid-Geometrie.
  - Initialer Zoom/Fit gefixt (`showEvent`/`resizeEvent` + `fitInView`), damit direkt korrekte Groesse sichtbar ist.

### 15) Header ausserhalb Blatt + Template entfernen
- Datei: `sgk_library/elektro/ui/schema_mdi_view.py`
  - Headertext (Projekt/Schema/Seite + Titel/Format) wird im oberen Header-Band gerendert, nicht mehr im Blatt.
  - Szene hat jetzt Aussenrand + Header-Band.
  - Neue Toolbar-Aktion: `Template-` (Template entfernen).
  - Entfernen mit Nachfrage:
    - Ja = aktuelle Seite
    - Nein = alle Seiten
    - Abbrechen = keine Aenderung
- Datei: `sgk_library/elektro/commands/schema_pages.py`
  - Neue Funktion: `clear_titleblock(...)` fuer Entfernen auf aktueller Seite oder allen Seiten.

### 16) Visual-Fixrunde Template (Text/Zoom/Minimal-Header)
- Datei: `sgk_library/elektro/ui/schema_mdi_view.py`
  - Template-Feldtext zeigt nur den aufgeloesten Inhalt (`default_value`), kein `Label: ...` Prefix mehr.
  - Unbekannte Platzhalter `%var` werden leer aufgeloest (kein Variablenname sichtbar).
  - Textplatzierung in Feldzellen nutzt `align_h`/`align_v` fuer bessere Zuordnung pro Feld.
  - Text wird mit der Template-Skalierung gerendert, damit Schriftgroesse besser zur Zellhoehe passt.
  - Grosse Zusatztexte im Blattkopf entfernt; Blattansicht ist ruhiger.
  - Template-Tag innerhalb der Seite (`Template: ...`) wurde entfernt.
- Datei: `sgk_library/elektro/ui/template_editor_dialog.py`
  - Vorschau hat jetzt Zoom-Steuerung: `Zoom+`, `Zoom-`, `Fit`.
  - Mausrad-Zoom in der Vorschau aktiviert.
  - `Fit` setzt zuerst den Transform zurueck und passt dann sauber ein.
- Datei: `sgk_library/elektro/importer/titleblock_importer.py`
  - Grid-Token akzeptieren jetzt optional `px`/`mm` Einheiten (`10px`, `10mm` etc.).

### 17) Template Feld-Background + Sprachumschaltung (Basis)
- Datei: `sgk_library/elektro/importer/titleblock_importer.py`
  - Neue optionale Feldattribute:
    - `bg_color` (HEX)
    - `bg_alpha` (0..100)
  - DB-Migration eingebaut:
    - `ensure_field_style_columns(conn)` fuegt fehlende Spalten in `sgk_elec_titleblock_field` automatisch hinzu.
  - Feld-SELECT/INSERT wurde auf diese Spalten erweitert.
  - XML Import/Export liest/schreibt `bgcolor` und `bgalpha`.
- Datei: `sgk_library/elektro/ui/template_editor_dialog.py`
  - Feldeditor hat jetzt:
    - Hintergrundfarbe (`Farbe...`)
    - Transparenz `%`
  - Live-Preview rendert Hintergrundfarben pro Feld inkl. Alpha.
- Datei: `sgk_library/elektro/ui/schema_mdi_view.py`
  - Template-Renderer zeichnet Feldhintergrund aus `bg_color/bg_alpha` im MDI.
- Sprache / i18n:
  - Neue zentrale i18n-Basis:
    - `sgk_library/i18n/__init__.py`
  - Sprachdateien:
    - `sgk_library/i18n/locales/de.json`
    - `sgk_library/i18n/locales/en.json`
    - `sgk_library/i18n/locales/fr.json`
    - `sgk_library/i18n/locales/es.json`
    - `sgk_library/i18n/locales/it.json`
  - Neuer Command:
    - `SGK_ELEKTRO_SetLanguage` (`sgk_library/elektro/commands/set_language.py`)
  - Command ist in SGK- und ELEKTRO-Toolbar/Menue eingebunden (`InitGui.py`).
  - Gewaehlte Sprache wird in FreeCAD-Params gespeichert (`ui_language`).
  - Hinweis: Bereits geoeffnete Fenster ggf. kurz neu oeffnen.

### 18) Fixrunde: Assign-Dialog, Template-Speichern, Feldposition
- Datei: `sgk_library/elektro/ui/schema_mdi_view.py`
  - Assign-Template bei mehreren Seiten jetzt mit klaren Buttons:
    - `Ja alle`
    - `Nur Seite 1`
    - `Abbrechen`
  - Vertikale Textplatzierung in Template-Feldern korrigiert (besserer Sitz in den vorgesehenen Zellen).
- Datei: `sgk_library/elektro/importer/titleblock_importer.py`
  - Save-Revision gegen UNIQUE(Name)-Konflikte abgesichert:
    - automatische Vergabe eines eindeutigen Revisionsnamens (`_rev2`, `_rev3`, ...).
  - Ergebnis: Kein `Duplicate entry ... uq_sgk_elec_titleblock_template_name` mehr bei gleicher Namensbasis.
- Datei: `sgk_library/elektro/ui/template_editor_dialog.py`
  - Speichern-Fehler wird als klare Meldung angezeigt.
  - Erfolgsdialog zeigt jetzt ID + finalen Namen der gespeicherten Revision.

### 19) Save-Mode, Template-Kontextdesign, Delete, Auto-Blattnr
- Datei: `sgk_library/elektro/ui/template_editor_dialog.py`
  - Neuer Schalter `Speichermodus`:
    - `1: Original speichern` (bestehendes Template ueberschreiben)
    - `2: Als Revision` (neues Template anlegen)
  - Template-Auswahlfenster hat neuen Button `Template loeschen`.
  - Speichern im Modus "Original" zeigt eigene Erfolgsrueckmeldung.
- Datei: `sgk_library/elektro/importer/titleblock_importer.py`
  - Neue Funktionen:
    - `save_template_original(...)`
    - `delete_template(...)`
  - Revisions- und Overwrite-Save sind gegen Name-Konflikte abgesichert.
- Datei: `sgk_library/elektro/ui/schema_mdi_view.py`
  - Rechtsklick im Template-Bereich hat jetzt:
    - `Template Variablen bearbeiten`
    - `Edit Template design`
  - Beim Speichern als Revision aus dem Kontext wird die neue Revision der aktuellen Seite zugewiesen.
  - Auto-Variable fuer Blattnummer gesetzt (ohne fuehrende Null):
    - `blatt_nr`, `page_no`, `page_nr`, `sheet_no`, `pageno`
  - Reihen-/Feldmapping fuer Grid-Zeilen auf bottom-edge-basiertes Mapping umgestellt.

## Aktueller Testfokus (nach User-Feedback)
1. Schema per Doppelklick oeffnen -> MDI muss korrekt laden.
2. Dokument-Doppelklick darf MDI nicht oeffnen.
3. `+ Seite` muss immer im markierten Schema landen.
4. `<< < > >>` Navigation muss stabile Seiten laden.
5. Move 10 -> 5 muss korrekt renummerieren (5..10 verschieben sich nach hinten).
6. Format/Orientation pro Seite muessen beim Wechsel erhalten bleiben.
7. Bei Reopen duerfen keine extra Dokumentobjekte erzeugt werden.

## Bekannte offene Punkte / naechste Schritte
- Neu (REV-014):
  - Vollwertiges Template-Modeling-Fenster ist noch offen (Zeichenwerkzeuge, Objektselektion, Save-Guard beim Schliessen).
  - Feld-/Textposition ist deutlich stabiler, kann aber templateabhaengig weiter feinjustiert werden.
- Optional: eigene Seitenleiste im Haupt-Panel reduzieren/entkoppeln, da Seitenmanager jetzt im MDI voll integriert ist.
- Optional: Persistente Zoom/View-States pro Seite.
- Titleblock-Import gegen reales Spaltenschema der vorhandenen `sgk_elec_titleblock*` Tabellen im Live-System validieren.
- Logo-Manager UI (Upload/Zuordnung/Loeschen) als naechsten Schritt auf `sgk_elec_titleblock_logo`.
- Template-Editor Vorschau (visuell) optional weiter an QET angleichen.
- i18n-Abdeckung auf verbleibende Legacy-Dialoge ausweiten (Project Manager / DB Browser Texte).
- Template-Feldpositionierung weiter gegen QET Pixel-feinjustieren (falls fuer einzelne Fonts/Layouts noetig).
- Optional: Template-Delete um "in use"-Check erweitern.
- TODO: Live-Vorschau von Unternehmensdaten/Schema-Variablen im Template-Preview (ohne Dialog schliessen).
- TODO: Button "Unternehmensdaten -> Schema uebernehmen" im Schema-Dialog.
- Danach Phase 2.2: Symbolplatzierung + Speichern/Redraw + APN-Referenzen zwischen Seiten.

## Geaenderte Kerndateien in dieser Session
- `sgk_library/elektro/commands/schema_pages.py`
- `sgk_library/elektro/ui/schema_mdi_view.py`
- `sgk_library/elektro/commands/page_tools.py`
- `sgk_library/elektro/commands/open_schema_view.py`
- `sgk_library/elektro/commands/schema_init.py`
- `sgk_library/elektro/ui/library_manager_dialog.py`
- `sgk_library/elektro/importer/titleblock_importer.py`
- `sgk_library/elektro/ui/template_editor_dialog.py`
- `sgk_library/elektro/ui/schema_mdi_view.py`
- `sgk_library/elektro/importer/titleblock_importer.py`
- `sgk_library/elektro/ui/schema_mdi_view.py`
- `sgk_library/elektro/ui/template_editor_dialog.py`
- `sgk_library/elektro/importer/titleblock_importer.py`
- `sgk_library/i18n/__init__.py`
- `sgk_library/i18n/locales/de.json`
- `sgk_library/i18n/locales/en.json`
- `sgk_library/i18n/locales/fr.json`
- `sgk_library/i18n/locales/es.json`
- `sgk_library/i18n/locales/it.json`
- `sgk_library/elektro/commands/set_language.py`
- `sgk_library/elektro/commands/__init__.py`
- `sgk_library/elektro/commands/open_schema_view.py`
- `sgk_library/elektro/commands/open_library_manager.py`
- `sgk_library/elektro/commands/open_workbench.py`
- `sgk_library/elektro/commands/page_tools.py`
- `sgk_library/elektro/commands/schema_init.py`
- `sgk_library/commands.py`
- `InitGui.py`
- `sgk_library/elektro/db.py`
- `Resources/icons/sgk_orientation_portrait.svg`
- `Resources/icons/sgk_orientation_landscape.svg`
- `Resources/icons/sgk_schema_edit_sample.svg`
- `Resources/icons/sgk_schema_settings.svg`
- `Resources/icons/sgk_template_assign.svg`
- `Resources/icons/sgk_template_remove.svg`
- `Resources/icons/sgk_page_insert.svg`
- `Resources/icons/sgk_page_copy.svg`
- `TITLEBLOCK_DB_INTEGRATION.md`
- `REVISION_HISTORY.md`

## Update REV-014 (2026-02-04)
- Template-Auswahldialog erweitert:
  - Neue Aktionen:
    - `Edit Template Name`
    - `Neues Template`
  - Rechtsklick-Menue auf der Template-Liste:
    - `Assign Template`, `Edit Template design`, `Edit Template Name`, `Neues Template`, `Template loeschen`
  - Neues Template kann erstellt werden:
    - aus bestehendem Template (Klon im Editor)
    - leer (direkt im Editor)
- Template-Editor:
  - Zusatzbutton `Als neu speichern` (Revision direkt).
- MDI:
  - Assign-Dialogtext jetzt mit `Nur 1 Seite`.
  - Template-Kontextmenue enthaelt zusaetzlich `Template entfernen`.
  - Toolbar-Icons auf selbsterstellte, aussagekraeftige SVGs erweitert.
  - Wichtiger Hinweis zu Copyright:
    - Keine Sketcher-Icons oder Sketcher-Code uebernommen; neue Icons sind projektintern neu erstellt.

## Update REV-015 (2026-02-04)
- Hotfix auf direktes User-Feedback:
  - `Template Edit` wieder direkt in der oberen MDI-Toolbar.
  - `Template Auswahl` bleibt separat fuer Zuweisung/Liste.
  - Doppelte Menueleiste reduziert:
    - Zweite Edit-Toolbar wird standardmaessig nicht mehr eingeblendet.
- Neues Icon:
  - `Resources/icons/sgk_template_edit.svg`

## Update REV-016 (2026-02-04)
- Schema Einstellungen erweitert:
  - Basisfelder + `Erweiterte Felder`.
  - Neue Buttons:
    - `+ Feld`
    - `Edit`
    - `- Feld`
    - `Variablenliste`
  - Erweiterte Felder enthalten:
    - Feldname
    - Variablenname
    - Wert
  - Metadaten fuer Anzeigenamen werden in `__sgk_var_labels` abgelegt.
- Variable-Listenpopup:
  - Zeigt alle Variablen als Tabelle (`Feldname`, `Variablenname`, `Wert`).
- Workbench-Umbenennung:
  - Haupt-Workbench heisst jetzt `Elektro Schematic`.
  - Toolbars:
    - `Elektro Schematic T1`
    - `Elektro Schematic T2` (enthaelt Elektro-Befehle als zweite Toolbar).
- Template-Positionslogik:
  - Renderpfad MDI auf bottom-up Reihenberechnung + Summenformel umgestellt.
  - Reservierte Global-Keys (`__...`) werden beim Variablenauflosen im Rendern ignoriert.
  - Template-Editor-Vorschau wurde auf dasselbe Reihenmodell angeglichen.

## Update REV-017 (2026-02-04)
- Hotfix:
  - Zwischenraum zwischen benachbarten Feldern entfernt (`inner margin = 0.0` in MDI + Editor-Vorschau).
- Wichtiger offener Punkt (TODO):
  - Textpositionierung wurde auf "offen" gesetzt.
  - Naechste Konzeption:
    - exakte Feldanker aus XML (optional Marker/Metadaten),
    - feste Nullpunkt-/Margin-Regeln,
    - reproduzierbare Formel fuer X/Y pro Zeile/Feld.

## Update REV-018 (2026-02-04)
- Layout/Textposition fuer unterschiedliche Seitenformate verbessert:
  - Getrennte Skalierung in X/Y im MDI-Renderer (`scale_x`, `scale_y`).
  - Font-Skalierung orientiert sich an `min(scale_x, scale_y)` fuer stabileres Verhalten bei Portrait/Querformat.
- XML-Marker-System vorbereitet (ohne DB-Migration):
  - Implementiert in `titleblock_importer.py` via `parse_template_field_markers(...)`.
  - Unterstuetzte Marker pro `<field>`:
    - `text_dx`, `text_dy` (auch Varianten `text-dx`, `text_x`, `xoff`, ...)
    - `text_margin`
    - `text_halign`, `text_valign`
  - Anwendung im MDI-Renderer ist deterministisch (auch bei mehrfach gleichen Feld-Keys).
- Hinweis:
  - Bestehende Templates nutzen Marker noch nicht aktiv; Engine ist jetzt bereit dafuer.

## Update REV-019 (2026-02-04)
- Vertikal-Offset-Korrektur:
  - Renderer und Editor-Vorschau erkennen jetzt automatisch 0-basierte vs. 1-basierte `row_idx`.
  - Bei 1-basiger Datenlage wird intern `row_base=1` abgezogen.
- Text-Margin normalisiert:
  - `QTextDocument`-Margin fuer Textitems auf `0.0` gesetzt, um vertikale Spruenge zu reduzieren.

## Update REV-020 (2026-02-04)
- Template-Editor Eingabe/Selektion verbessert:
  - `Value`-Editor explizit LTR.
  - Kein Cursor-Sprung mehr beim Tippen (List-Refresh pro Keystroke entfernt).
  - Vorschau hat jetzt Mouseover-Highlight pro Feld.
  - Textoverlay blockiert Feldauswahl nicht mehr (Text als Child des Feld-Rects, NoButton auf Textitem).

## Update REV-021 (2026-02-04) - Start Template Modeling
- Editor kann Grid-Spezifikation jetzt direkt bearbeiten:
  - `Grid Cols`
  - `Grid Rows`
  - `Raster anwenden`
- Grid-Spezifikation bleibt beim Speichern erhalten:
  - wird aus XML gelesen und beim Save/Create wieder geschrieben.
- Speicherpfade erweitert:
  - `save_template_original/revision/create` nehmen `cols_spec/rows_spec` entgegen.
- Renderer-Basis verbessert:
  - `parse_template_layout` akzeptiert Grid-Overrides.
  - Fallback ohne explizites Grid erzeugt gleichmaessige Prozentspalten statt `r100% + t10%*N`.
- Das ist bewusst **Phase 1** von Template Modeling.
  - Vollwertige Werkzeugpalette (Linien/Rechtecke/Kreise/Text zeichnen) folgt als naechster Block.

## Update REV-022 (2026-02-04)
- Edit-Template Formular:
  - Dropdown `Speichermodus` jetzt unten direkt links neben dem Speichern-Bereich.
  - Default ist jetzt `Original speichern`.

## Update REV-023 (2026-02-04) - Template Modeling Phase 2
- Template-Editor um Zeichnungsfunktionen erweitert:
  - Toolbar in der Vorschau:
    - `Select`
    - `Linie`
    - `Rechteck`
    - `Ellipse`
    - `Text`
    - `- Shape` (markiertes Shape loeschen)
- Rechte Editor-Spalte erweitert:
  - Separate Shape-Liste.
  - Shape-Formular:
    - Stroke / Fill (inkl. Farbdialog)
    - Linienbreite
    - Text + Font + Bold/Italic + Align H/V
- Interaktive Bedienung:
  - Linie/Rechteck/Ellipse per Drag im Preview zeichnen.
  - Text-Shape per Klick erzeugen.
  - Shape-Hover + Shape-Selektion in der Vorschau.
- Persistenz:
  - Shapes werden in XML unter `information/sgk_shapes_json` gespeichert.
  - Save/Create-APIs nehmen jetzt `shapes` entgegen.
- Renderer:
  - MDI zeichnet die gespeicherten Shapes im Templatebereich mit (Line/Rect/Ellipse/Text).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

## Update REV-024 (2026-02-04) - Move/Resize + Undo/Redo
- Select-Mode im Template-Editor erweitert:
  - Shape per Drag verschieben.
  - Shape per Handle-Drag skalieren.
  - Linien-Endpunkte (`p1`, `p2`) als Handles direkt ziehbar.
  - Rect/Ellipse/Text mit Eck-Handles (`nw`, `ne`, `sw`, `se`).
- Vorschau-UX verbessert:
  - Sichtbare Selektionsrahmen + Handles.
  - Kontextabhaengige Maus-Cursor fuer Move/Resize.
- History eingebaut:
  - Buttons `Undo` / `Redo` in der Shape-Toolbar.
  - Shortcuts: `Ctrl+Z` / `Ctrl+Y`.
  - History erfasst Draw/Edit/Delete und Drag/Resize.
- Shortcut:
  - `Delete` / `Backspace` loescht markiertes Shape (bei Fokus auf Liste/Preview).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

## Update REV-025 (2026-02-04) - Snap + Multi-Select
- Shape-Toolbar erweitert:
  - Neuer Toggle `Snap` (default aktiv).
- Snap-Logik:
  - X/Y-Snap auf:
    - Gridlinien
    - Feldgrenzen
    - Seitenrand
  - Aktiv bei:
    - Zeichnen neuer Shapes
    - Move/Resize bestehender Shapes
- Multi-Select:
  - Shape-Liste nutzt `ExtendedSelection`.
  - Mehrere markierte Shapes lassen sich gemeinsam verschieben.
- Preview-Verhalten:
  - Shape-Hit-Test auf oberstes Objekt.
  - Klick auf unmarkiertes Shape -> exklusive Selektion.
  - Klick auf bereits markiertes Shape -> Gruppenselektion bleibt erhalten.
  - Kontext-Cursor fuer Move/Resize verbessert.
- Delete:
  - Loescht alle aktuell selektierten Shapes in einem Schritt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

## Update REV-026 (2026-02-04) - Multi-Select-Resize + Snap-Toleranz
- Snap-UI erweitert:
  - `Tol(px)` direkt neben Snap-Toggle in der Toolbar.
  - Bereich: 1..20 px (Default 5 px).
- Multi-Select-Resize:
  - Bei Mehrfachauswahl + Drag an Eck-Handle (`nw/ne/sw/se`) wird die gesamte Gruppe skaliert.
  - Umsetzung ueber Gruppen-Bounds + relative Transformation pro Shape.
  - Funktioniert mit gemischten Typen (Line/Rect/Ellipse/Text).
- Move/Resize weiter mit Undo/Redo kompatibel.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

## Update REV-027 (2026-02-04) - Shift-Lock + Snap-Guides
- Achsen-Lock per Modifier:
  - `Shift` sperrt beim Ziehen/Zeichnen auf dominante Achse (X oder Y).
- Visueller Snap-Hinweis:
  - Bei eingerastetem Snap zeigt die Preview gestrichelte Guide-Linien
    (vertikal/horizontal) auf dem aktiven Snap-Anchor.
  - Marker verschwindet beim Loslassen.
- Snap-Interna:
  - Snap-Auswertung liefert jetzt auch Marker-Informationen (`_snap_rel_axis_info`).
  - Snap-Disable loescht Marker sofort.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

## Update REV-028 (2026-02-04) - Snap-Status + Resize-Axis-Lock
- Snap-Status jetzt sichtbar in der Toolbar:
  - Label `Snap: ...` zeigt live aktive Snap-Werte (X/Y).
  - Bei gedrueckter `Shift`-Taste zusaetzlich `LOCK` im Status.
- Axis-Lock erweitert:
  - `Shift` wirkt jetzt auch auf `resize` und `resize_group` (nicht nur Move/Draw).
- Konsistenz:
  - Marker/Lock werden bei Toolwechsel und Mouse-Release sauber zurueckgesetzt.
  - Snap-Auswertung + Statusupdate laufen zentral.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

## Update REV-029 (2026-02-04) - Snap-HUD kompakt + zoomabhaengige Genauigkeit
- Snap-Feedback in der Preview erweitert:
  - Kompakte HUD-Anzeige oben rechts im Preview.
  - Sichtbar bei aktiver Interaktion (Snap-Marker/Drag/Draw/Shift-Lock).
- Snap-Werte dynamisch formatiert:
  - Nachkommastellen passen sich an die aktuelle Zoomstufe an.
- Zoom/Fit Verhalten verbessert:
  - Snap-Statuslabel wird nach Zoom/Fit konsistent aktualisiert.
  - Bei aktivem HUD wird die Preview nachgezogen, damit Werte aktuell bleiben.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

## Update REV-030 (2026-02-04) - Template-Designer ohne Arbeitsbereichsgrenze
- Shape-Workspace im Template-Editor ist jetzt unbounded:
  - Kein 0..1-Clamp mehr fuer Shape-Koordinaten beim Zeichnen/Verschieben/Resize.
  - Off-Sheet-Geometrie bleibt erhalten.
- Preview-Szene vergroessert sich dynamisch:
  - Scene-Rect wird aus Blatt + Shape-Ausdehnung berechnet.
  - Dadurch keine harte Arbeitsbereichsgrenze mehr beim Design.
- Persistenz/Rendering ebenfalls entgrenzt:
  - Importer normalisiert Shapes ohne 0..1-Clamp.
  - Schema-Renderer zeichnet Shapes ohne harte Begrenzung auf Blattbereich.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

## Update REV-031 (2026-02-04) - Pan + Fit Blatt/Fit Szene
- Navigation im unbounded Template-Designer verbessert:
  - Neues Tool `Hand` fuer Pan/Scroll.
  - Pan-Modus verhindert Shape-Erstellung beim Ziehen.
- Zoom/Navigation erweitert:
  - `Fit Blatt` = Ansicht auf Blattbereich.
  - `Fit Szene` = Ansicht auf gesamten Inhalt (inkl. Off-Sheet-Shapes).
- Technisch:
  - Blattrechteck wird separat verwaltet (`_shape_page_scene_rect`) und fuer `Fit Blatt` genutzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

## Update REV-032 (2026-02-04) - Middle-Mouse Pan + Mini-Map
- Navigation weiter ausgebaut:
  - Middle-Mouse-Pan funktioniert in allen Tools.
  - Cursor wechselt dabei automatisch (Closed/Open Hand).
- Neue Mini-Map im Template-Editor:
  - Zeigt Blattbereich + Shapes + aktuellen Viewport.
  - Klick in Mini-Map zentriert Hauptansicht auf die gewaehlte Position.
- Technisch:
  - `viewChanged` Signal in `_TemplatePreviewView`.
  - Mini-Map-Viewport wird bei Zoom/Fit/Scroll laufend nachgezogen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

## Update REV-033 (2026-02-04) - Modeling-Optionen finalisiert
- Offene Modeling-Optionen geschlossen:
  - Mini-Map-Mausrad zoomt Hauptansicht.
  - Mini-Map-Groesse waehlbar (`Mini S/M/L`).
  - Snap-HUD kann ein-/ausgeschaltet werden (`HUD`).
  - Snap-HUD Position waehlbar (`TR/TL/BR/BL`).
- UX:
  - HUD wird am sichtbaren Viewport ausgerichtet (stabil bei Pan/Zoom).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Status:
  - Aktuelle Modeling-Phase ist damit komplett umgesetzt.

## Update REV-034 (2026-02-04) - Shape-Eigenschaften + Linien-Constraints
- Neues Eigenschaftsfenster fuer Shapes:
  - Linie: `X1/Y1/X2/Y2`, `Laenge`, `Winkel`.
  - Rechteck/Text: `X/Y/Breite/Hoehe`.
  - Ellipse: `X/Y/Durchmesser X/Y`.
- Neue Aktionen:
  - `Geometrie anwenden`
  - `Linie Len/Winkel`
- Neue Sketcher-nahe Linien-Constraints:
  - `= Laenge (2 Linien)`
  - `Parallel`
  - `90 Grad`
  - `Horizontal`
  - `Vertikal`
  - `Winkel setzen`
- Alles ist in Undo/Redo integriert und aktualisiert Preview + Shape-Liste live.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

## Update REV-035 (2026-02-04) - Constraints erweitert + Tabellen-Tool
- Tabellen-Tool:
  - Neues Draw-Tool `Tabelle` im Template-Editor.
  - Pro Tabelle konfigurierbar: `Rows`, `Cols`.
  - Renderpfad in Editor + MDI implementiert (Rahmen + Gridlinien).
- Shape-Fixierung:
  - Neue Option `Fixiert` pro Shape.
  - Fixierte Shapes sind gegen Move/Resize/Geometrie-Edit geschuetzt.
- Constraint-Erweiterung:
  - `Coincident` (Linie auf Linie),
  - `Sym X` / `Sym Y`,
  - `Fix/Unfix`,
  - `Abstand X` / `Abstand Y` (mit Distanzwert).
- Persistenz:
  - XML/DB Shape-Payload unterstuetzt jetzt `table`, `rows`, `cols`, `locked`.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

## Update REV-036 (2026-02-04) - Sketcher-Ausbau Stufe 2
- Constraint-Set weiter ausgebaut:
  - Neuer Button `Tangent` fuer `Line + Ellipse`.
  - Tangentiale Ausrichtung wird direkt auf Geometrie angewandt.
- Constraint-UX:
  - Selektionsabhaengige Aktivierung der Buttons verbessert
    (z. B. Tangent nur bei passender Auswahl).
- Fix/Lock-Logik:
  - Geometrie- und Constraint-Befehle respektieren `Fixiert` konsistenter.
- Status:
  - Sketcher-nahe Basisfunktionen fuer das Modeling sind jetzt deutlich erweitert
    (inkl. Tabellen-Tool + Constraint-Set + Locking).

## Update REV-037 (2026-02-04) - Persistente Constraints + eigene Icons (GPL-safe)
- Constraint-System jetzt persistent:
  - XML speichert zusaetzlich `sgk_constraints_json`.
  - Save/Create/Revision uebernehmen Constraints vollstaendig.
  - Solver arbeitet iterativ und uid-basiert auf Shapes.
- Constraint-Familie persistiert:
  - `line_equal_len`, `line_parallel`, `line_perp`, `line_horizontal`,
    `line_vertical`, `line_angle`, `line_coincident`,
    `sym_x`, `sym_y`, `dist_x`, `dist_y`, `tangent_line_ellipse`.
- Shape-Referenzen:
  - Alle Shapes haben stabile `uid`-Keys; Delete/Undo/Redo prune/restore Constraints konsistent.
- Tabellen-Tool:
  - `table` mit `rows/cols/locked` in Editor, Persistenz und MDI-Rendering durchgaengig.
- Icons:
  - Neuer eigener Icon-Satz `Resources/icons/sgk_tpl_*.svg` fuer Tools/Constraints.
  - Bewusst eigene Erstellung (keine direkte Sketcher-Icon-Übernahme), damit GPL/Lizenz sauber bleibt.

## Update REV-038 (2026-02-04) - Hilfe + abdockbare Panels im Template-Editor
- Neues Menue `Fenster`:
  - `Feld bearbeiten`, `Shape bearbeiten`, `Geometrie / Constraints` koennen als Popup geloest werden.
  - Panels lassen sich mit Menue wieder anzeigen (auch nach manuellem X-Schliessen).
  - Sammelaktionen vorhanden: `Alle Popup-Panels anzeigen`, `Alle Panels andocken`.
- Neues Menue `Hilfe`:
  - `Template-Editor Hilfe` als eigenes Fenster mit Schnellhilfe (Navigation, Tools, Constraints, Speichern).
  - Kontextzeile zeigt aktuelle Auswahl (Shape/Feld) live an.
- Technisch:
  - Neue Popup-Dialog-Klasse `_FloatingPanelDialog`.
  - Selektion-Events aktualisieren jetzt zusaetzlich den Hilfe-Kontext.
  - Splitter-Breite zugunsten der Preview angepasst.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK.

## Update REV-039 (2026-02-04) - Fenster-Workflow erweitert (Listen + Auto-Fokus)
- Rechte Editor-Spalte weiter modularisiert:
  - `Felder` als eigenes Panel (Liste + Buttons).
  - `Zeichnung / Shapes` als eigenes Panel.
- Beide Listen sind jetzt ebenfalls ueber `Fenster` abdockbar/andockbar.
- Neues Fenster-Feature:
  - Checkbare Aktion `Passendes Panel bei Auswahl in den Vordergrund` (Default: aktiv).
  - Bei Feld-Auswahl werden (falls abgedockt) `Felder` + `Feld bearbeiten` automatisch nach vorne geholt.
  - Bei Shape-Auswahl werden (falls abgedockt) `Shapes` + `Shape bearbeiten` + `Geometrie / Constraints` nach vorne geholt.
- Technisch:
  - Reparenting/Signale bleiben stabil; bestehende Auswahl- und Help-Updates laufen weiter.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK.

## Update REV-040 (2026-02-04) - Constraint-Manager Panel
- Neues Panel `Aktive Constraints` im Template-Editor:
  - Zeigt alle gesetzten Constraints mit lesbaren Labels (Typ, Shapes, Werte).
  - Buttons:
    - `- Constraint` (markierte loeschen),
    - `Alle loeschen`,
    - `Jetzt loesen`.
- Selektion gekoppelt:
  - Constraint-Auswahl markiert automatisch die betroffenen Shapes.
  - Shape-Auswahl markiert passende Constraints.
- Undo/Redo:
  - Delete/Clear/Solve laufen ueber den bestehenden Shape-State und bleiben rueckgaengig.
- Fenster-Menue:
  - `Aktive Constraints` ist ebenfalls abdockbar/andockbar.
  - Auto-Fokus kann das Constraint-Panel bei Auswahl nach vorne holen.
- Hilfe-Kontext:
  - Beruecksichtigt jetzt auch Constraint-Auswahl.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK.

## Update REV-041 (2026-02-04) - Constraint-Blöcke 1/2/3 + n-X
- Block 1 (Inline/Edit):
  - Numerische Constraint-Werte sind editierbar:
    - Panel-Editor `Wert` + `Wert anwenden` fuer `line_angle`, `dist_x`, `dist_y`.
    - Doppelclick auf Constraint startet Direkt-Eingabe.
- Block 2 (Filter):
  - Constraint-Liste hat jetzt:
    - `nur selektierte Shapes`,
    - Typ-Filter,
    - Textsuche.
  - Shape-Auswahl und Constraint-Auswahl bleiben gekoppelt.
- Block 3 (Validierung):
  - `Validieren`-Button mit Konflikt-Meldung.
  - Konflikt-Constraints werden in der Liste rot + Tooltip markiert.
  - Validation-Statuslabel zeigt live den Zustand.
- n-X Zusatz:
  - Konflikterkennung fuer typische Widersprueche:
    - horizontal+vertikal, Winkelkonflikte, doppelte Distanzkonflikte, fehlende Referenzen.
  - Undo/Redo bleibt bei Wert-/Constraint-Aenderungen stabil.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK.

## Update REV-042 (2026-02-04) - Einzelnes Shape-Einstellungsfenster
- Rueckmeldung umgesetzt:
  - Statt zwei separater Bereiche (`Shape bearbeiten` + `Geometrie / Constraints`) gibt es jetzt ein kombiniertes Panel `Shape-Einstellungen`.
- Fenster-Workflow:
  - `Shape-Einstellungen` ist ein einzelnes abdockbares Popup-Fenster.
  - Bei Shape-/Constraint-Selektion wird dieses Fenster im Auto-Fokus-Modus nach vorne geholt.
- Technisch:
  - Interne Panel-Registrierung von `shape`/`geom` auf `shape_settings` umgestellt.
  - Signal-/Formlogik bleibt unveraendert und laeuft weiter ueber dieselben Widgets.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK.

## Update REV-043 (2026-02-04) - Quick-Constraints + Zeichenbrett-Hilfen
- Toolbar/Icons:
  - Icons wurden vergroessert (24x24).
  - Zweite Toolbar-Zeile in der Preview mit Quick-Constraint-Icons:
    - `=L`, `||`, `90`, `H`, `V`, `W`, `dX`, `dY`, `OX`, `OY`.
- Zeichenbrett-Hilfen:
  - `Grid` (ein/aus) + `Grid px` (Rasterweite).
  - `Axis` (ein/aus) mit sichtbarem Nullpunkt `0,0`.
- Constraint-Sichtbarkeit:
  - `C-View` zeigt Constraint-Badges direkt auf der Seite (inkl. Wert bei Winkel/Distanz).
- Neue Constraint-Typen:
  - `dist_origin_x` und `dist_origin_y` (Abstand zum Nullpunkt X/Y).
  - Solver/Filter/Label/Validation entsprechend erweitert.
- UX:
  - Preview-Klick auf Shapes ist multi-selektionsfreundlicher.
  - Selektierte Linien/Shapes zeigen grobe Maßanzeige in der Preview.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK.

## Update REV-044 (2026-02-04) - Knoten fuer alle Shapes + Zoom-Skalierung
- Knotenanzeige in der Preview erweitert:
  - Linien: Endpunkte.
  - Rechteck/Text/Tabelle: Ecken.
  - Ellipse/Kreis: Ecken + Seitenknoten + Mittelpunkt.
- Zoom-Verhalten:
  - Knoten werden zoomabhaengig skaliert (bei Zoom-in kleiner in Szeneneinheiten).
- Interaktion:
  - Aktive Resize-Hitboxen bleiben auf dem aktuell selektierten Shape stabil.
  - Multi-Selection-Verhalten im Preview-Klick bleibt nutzbar.
- Constraint/Toolbar:
  - Quick-Toolbar final erweitert (`W`, `OX`, `OY`).
  - Nullpunkt-Constraints `dist_origin_x`/`dist_origin_y` in Solver/Filter/Validation integriert.
- Zeichenbrett:
  - Raster/Achsen/Nullpunkt + Constraint-Overlay sind weiterhin schaltbar im Preview.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK.



## Update REV-045 (2026-02-04) - Node-Overlay stabil + Node-Constraint Persistenz
- Knoten/Hitboxen:
  - `_shape_node_hitboxes` wird bei jedem Preview-Redraw zurueckgesetzt.
  - Verhindert stale Knoten-Treffer nach Zoom/Move/Undo.
- Persistenz:
  - In `titleblock_importer` werden `a_node` und `b_node` jetzt mit normalisiert.
  - Node-basierte Constraints bleiben damit beim Speichern/Revision/Reopen erhalten.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK.



## Update REV-046 (2026-02-04) - Knoten als aktive Handles (inkl. Center-Move)
- Knoten-Interaktion erweitert:
  - Box-Shapes: `n/e/s/w/c` sind jetzt aktive Handles.
  - Linien: Mittelpunkt `c` ist als Handle aktiv.
- Verhalten beim Ziehen:
  - `c` startet Move (nicht Resize).
  - Eckknoten behalten Resize; Group-Resize bleibt auf Ecken.
  - Seitenknoten ermoeglichen einachsiges Resize.
- UX:
  - Center-Handle nutzt `SizeAll`-Cursor.
- Technisch:
  - Doppelte `_shape_node_hitboxes`-Initialisierung im Dialog entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK.



## Update REV-047 (2026-02-04) - Knoten Mouseover-Highlight + Handle-Feinschliff
- Knoten-Mouseover:
  - Neuer Hover-State pro Knoten (`_hover_node`).
  - Knoten unter dem Mauszeiger werden sichtbar hervorgehoben.
- Handle-UX:
  - Center-Handle (`c`) zeigt `SizeAll`-Cursor.
  - Side-/Center-Handles bleiben interaktiv und besser erkennbar.
- Stabilitaet:
  - Hover-Status wird bei Toolwechsel aus Select zuru?ckgesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK.



## Update REV-048 (2026-02-04) - Live-Mass-HUD beim Drag/Draw
- Neues Live-HUD in der Preview:
  - `Move`: dX/dY
  - `Resize`: W/H
  - `Resize Line`: L/A
  - `Resize Group`: W/H
  - `Draw Line` und `Draw Shape`: live Werte
- Technisch:
  - `_shape_drag_hud` + `_draw_drag_hud(...)` hinzugefuegt.
  - Relativwerte werden auf natuerliche Template-Einheiten (`px`) umgerechnet.
  - Natuerliche Groessen pro Redraw gespeichert (`_shape_natural_size`).
- UX:
  - HUD wird beim Loslassen der Maus automatisch geloescht.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK.



## Update REV-049 (2026-02-04) - Zahleneingabe beim Drag + Node-Quick-Icons
- Drag/Draw Zahleneingabe:
  - Waehren Ziehen direkt Zahlen tippen (`+ - . , x` + Ziffern).
  - `Backspace` = korrigieren, `Enter` = uebernehmen, `Esc` = Eingabe loeschen.
  - HUD zeigt zusaetzlich `Input: ...`.
- Numeric-Override wirkt auf:
  - Move: dX/dY
  - Resize Shape/Group: W/H
  - Line Resize/Draw: Laenge (Richtung bleibt)
  - Draw Shape: W/H
- Punkt-zu-Punkt Quick-Toolbar erweitert:
  - Neue Buttons: `N=`, `NdX`, `NdY`.
  - Node-Pick Workflow wird automatisch genutzt/forciert.
  - Enable-Status basiert auf selektierten Knoten.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK.



## Update REV-050 (2026-02-04) - Drag-Eingabe mit mm/px + mm-HUD
- Drag-Eingabe unterstuetzt jetzt Einheiten:
  - Beispiele: `25`, `25mm`, `80px`, `120x50mm`.
  - Einheitenlose Eingaben werden als `mm` interpretiert.
- Umrechnung mm<->native:
  - Referenz bevorzugt aus aktiver Schema-Seite (Format/Orientierung).
  - Fallback ueber Template-Name (`A0..A5`, Landscape/Quer), sonst 1:1.
- HUD:
  - Ma?e werden wenn moeglich in `mm` angezeigt (sonst `px`).
  - Zusatzhinweis im HUD: `Enter=Apply`, `Esc=Clear`, `mm/px`.
- Keyboard:
  - Eingabe akzeptiert jetzt `m/M/p/P` fuer Einheitensuffixe.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK.



## Update REV-051 (2026-02-04) - mm-Feinkalibrierung pro Template
- Template-Editor erweitert:
  - Neue Felder `mm X/Y` + Button `1:1` im oberen Toolbar-Bereich.
  - Kalibrierung wirkt sofort auf mm-Anzeige und mm-Eingabe.
- Persistenz:
  - Kalibrierwerte werden im Template-XML in `sgk_editor_settings_json` gespeichert.
  - Beim Oeffnen eines Templates werden die Werte wieder geladen.
- Save-Pipeline erweitert:
  - `save_template_original`, `save_template_revision`, `create_template` akzeptieren `editor_settings`.
  - Schema-View und Template-Manager reichen `editor_settings` beim Speichern durch.
- Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/schema_mdi_view.py` = OK.

## Hinweis fuer neue Session
- Dieses File zuerst lesen.
- Danach `REVISION_HISTORY.md` lesen und naechsten Eintrag vorbereiten.
- Danach direkt Regressions-Test gegen die 7 Punkte oben fahren.
- Falls Tree-Icons fehlen: FreeCAD/Workbench einmal neu starten und Addon neu laden.

## Update REV-052 (2026-02-04) - UX-Fixes + Polygon-Tool
- Behobene Punkte:
  - Rechtsklick auf Shape (Preview + Shape-Liste) bietet jetzt `Shape kopieren` / `Shape loeschen`.
  - Shape-Tooltips vorhanden (Typ + Groesse/Laenge).
  - Geometrie-Spinboxen (`X/Y/W/H` und Linie `Len/Winkel`) wenden Werte direkt beim Feldwechsel an.
  - Achsen/Grid-Z-Layer angepasst, damit XY/Nullpunkt stabil sichtbar bleiben.
  - Shape-Einstellungen werden beim Editorstart als verschiebbares Popup gezeigt.
- Neu:
  - Polygon-Tool im Template-Editor (`sides` 3..24) inkl. eigenem Icon.
  - Polygon wird in XML-Shape-Payload normalisiert/gespeichert.
  - Polygon wird in Schema-MDI-Template-Rendering dargestellt.
- UI:
  - Icons im Template-Editor (Tools/Constraints) und Schema-MDI-Toolbars vergroessert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `Resources/icons/sgk_tpl_tool_polygon.svg`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK

## Update REV-053 (2026-02-04) - Constraint-Overlay + Polygon-Nodes + Panel-UX
- Constraint-Overlay verbessert:
  - Node-Constraints (`nX/nY/nC`) werden jetzt ueber echte Node-Punkte visualisiert.
  - Dist-Origin Constraints zeigen Bezug zum Nullpunkt.
  - Verbindungs-Linien (gestrichelt) zwischen betroffenen Punkten eingefuegt.
- Polygon-Nodes:
  - Polygon-Ecken als zusaetzliche Nodes (`v1..vn`) sichtbar.
  - Node-Berechnung fuer Polygon-Vertices in `shape_node_rel` integriert.
- Panel-UX:
  - Floating Panel Fenster haben nun Min/Max Buttons + SizeGrip.
  - Verschieben/Skalieren der Shape-Einstellungen ist stabiler.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK

## Update REV-054 (2026-02-04) - Inline-Masseingabe am Shape
- Neu im Template-Editor:
  - Inline-Eingabefeld (`QLineEdit`) direkt im Preview-Viewport.
  - Feld wird bei Drag/Draw automatisch eingeblendet und folgt dem Cursor/Anker.
  - Bei Release oder Toolwechsel wird es ausgeblendet.
- Eingabe-Workflow:
  - Enter im Feld = direkte Anwendung der Masseingabe.
  - Parser bleibt kompatibel (`mm/px`, `120x50mm`, Einzelwerte).
  - Tastatureingabe und Inline-Feld sind synchron.
  - Esc-Leeren bleibt erhalten (bestehende Shortcut-Logik).
- UX:
  - Placeholder zeigt Live-Kontext/aktuelle Masse aus dem Drag-HUD.
  - HUD bleibt weiterhin aktiv als zweite visuelle Rueckmeldung.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK

## Update REV-055 (2026-02-04) - Inline-Mehrfeld-Modus (A/B)
- Inline-Eingabe erweitert:
  - Inline-Widget statt Einzelzeile: `Label A + Feld A + Label B + Feld B + OK`.
  - Dynamische Labels je Kontext:
    - Move: `dX/dY`
    - Resize/Draw-Shape: `W/H`
    - Line: `dX/dY`
- Bedienung:
  - Enter in Feld A/B oder OK-Button = direkt anwenden.
  - A/B werden intern zu bestehendem Parserformat (`A x B`) kombiniert (mm/px kompatibel).
  - Esc in Inline-Feldern leert Eingabe (EventFilter).
  - Tastatur-Input und Inline-Felder bleiben synchron.
- Anzeige:
  - Inline-Block folgt weiterhin Cursor/Anker.
  - Feld-Placeholder werden aus aktuellem HUD-Kontext aktualisiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py` = OK

## Update REV-056 (2026-02-04) - Git Upload Vorbereitung (master)
- Ziel erreicht:
  - Projekt fuer GitHub-Upload vorbereitet.
  - Branch auf `master` ausgerichtet.
  - Initialer Commit erstellt: `37ed822` (`Prepare project for GitHub master upload`).
- Git-Hygiene:
  - `.gitignore` hinzugefuegt (u.a. `__pycache__`, Logs, lokale Dateien).
  - `sgk_library/db_settings.py` wird ignoriert (lokale DB-Credentials nicht im Repo).
  - `sgk_library/db_settings.example.py` als Vorlage hinzugefuegt.
  - `.gitattributes` fuer EOL/Binary-Regeln hinzugefuegt.
- Status:
  - Working tree ist clean.
  - Repo ist bereit fuer Push auf `origin`.

## Update REV-057 (2026-02-04) - Neuer Dev-Branch + TODO/Korrekturen Template-Design
- Branching:
  - Neuer Entwicklungszweig erstellt: `feature/template-designer-next`.
  - Zweck: Alle folgenden Template-Designer-Ausbauten isoliert entwickeln und spaeter in `master` mergen.

- Aufgenommene TODOs/Korrekturen (priorisiert):
  1) XY-Achse:
     - Achsen in Arbeitsflaechen-Mitte.
     - Farben: X=rot, Y=blau.
  2) Template-Ursprung:
     - Linke untere Ecke des Templates exakt auf `(0,0)` legen.
  3) Nullpunkt-/Achsen-Distanz:
     - Tool fuer Punkt<->Achse/Nullpunkt Distanz.
     - Workflow mit Live-Drag oder Direkteingabe ueber Livebox.
  4) Punkt<->Punkt Distanz:
     - 2 Punkte selektieren, Distanz per Drag oder Direkteingabe.
  5) Linie<->Linie Abstand:
     - 2 Linien selektieren, Abstand per Tool + Live/Direkteingabe.
  6) Constraint-Multitool:
     - Auto-Erkennung fuer H/V/Winkel und passendes Constraint.
  7) Redundante Constraint-Tools:
     - Durch Multitool ersetzte Einzel-Tools vorerst deaktivieren (Code fuer spaetere Bereinigung stehen lassen).
  8) Leerklick-Verhalten:
     - Linksklick in leere Flaeche -> alles unselected.
  9) Icons:
     - Toolbar-Icons vergroessern/vereinheitlichen.
     - Falls Sketcher-Anlehnung genutzt wird: lizenzkonforme, abgeleitete Eigenicons verwenden.
  10) 3-Spalten-Layout:
      - Links: Shapes/Constraints/Einstellungen.
      - Mitte: Arbeitsflaeche.
      - Rechts: Felder + Zusatztools.
  11) Tooltips:
      - Alle Buttons final mit sprechenden Tooltips.
  12) Feld aus Shape erzeugen:
      - Rechtsklick auf Shape ohne Feld -> Feld generieren.
      - Dialog: Feldname + Variablenname.
      - Variablen-Duplikat pruefen: warnen, aber zulassen.
      - Shape bekommt Feld-Attribut.
  13) Lock:
      - Shapes/Constraints mit Schloss gegen versehentliches Aendern schuetzen.
  14) Constraint-Visualisierung:
      - Als Massbalken mit Endstrichen (ohne Pfeile).
      - Ursprung bevorzugt an der dem `(0,0)` naechsten Seite.
  15) Blatt + Grid:
      - Blatt nach Formatgroesse darstellen.
      - Grid sichtbar + Snap-Magnet.
      - Gridabstand per Tool konfigurierbar, sinnvoller Default.
  16) Polygon-Tool Abschluss:
      - Polygon schliesst bei Rueckkehr auf den Startpunkt.

- Hinweis fuer naechsten Umsetzungsblock:
  - Erst Struktur/UX-Basis (Punkte 1,2,8,10,11), dann Constraints (3-7,13,14), dann Feld/Grid/Polygon (12,15,16).

## Update REV-058 (2026-02-04) - Punkte 1-5 umgesetzt
- Punkt 1: XY-Achse
  - Achsenfarben jetzt klar:
    - X = rot
    - Y = blau
  - Achsen werden um den Ursprung `(0,0)` gezeichnet.

- Punkt 2: Template auf X/Y=0
  - Linke untere Ecke des Templates liegt jetzt exakt auf `(0,0)`.
  - Preview-Szene wurde so angepasst, dass der Ursprung zentral stabil bleibt.

- Punkt 3: Nullpunkt-/Achsen-Constraint mit Shape-Punkt
  - Node-Pick erweitert um Achsenknoten:
    - `o` (0,0)
    - `x` (X-Achse)
    - `y` (Y-Achse)
  - Bei `Abstand X/Y` mit Achsenknoten + Shape-Knoten wird automatisch `dist_origin_x/y` angewendet.

- Punkt 4: Abstand zwischen Shape-Punkten
  - Node-Distanz-Workflow bleibt aktiv (`node_dist_x/y`) und ist mit den neuen Achsenknoten kombinierbar.
  - Distanz-Tooltips praezisiert.

- Punkt 5: Abstand Linie-Linie
  - Neues Tool `Linie Abstand` hinzugefuegt.
  - Neues Constraint `line_dist`:
    - speichert den normalen Abstand zwischen zwei Linien
    - wird im Solver iterativ stabil gehalten
    - ist in Filter/Liste/Werteditor sichtbar.

- Geaenderte Datei:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-059 (2026-02-04) - Grid rundherum + besserer Kontrast
- Grid-Sichtbarkeit verbessert:
  - Minor- und Major-Grid eingefuehrt.
  - Jede 5. Rasterlinie ist deutlicher hervorgehoben.
  - Kontrast/Alpha und Linienbreite wurden erhoeht.

- Grid-Ausdehnung:
  - Raster wird jetzt um den Ursprung `(0,0)` in alle Richtungen gezeichnet.
  - Damit ist das Grid auch in `-X` und `-Y` sichtbar (nicht nur im Blattbereich).
  - Arbeitsflaeche wirkt dadurch als vollwertiges "rundum"-Raster.

- Geaenderte Datei:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-060 (2026-02-04) - Mouseover-Fix Grid/Achsen
- Problem:
  - Beim Mouseover ueber Grid-/XY-Linien wurden Elemente visuell instabil bzw. wirkten ausgeblendet.

- Loesung:
  - Hit-Detection im Preview von `itemAt(...)` auf robuste Stack-Suche umgestellt.
  - Neue interne Methode `_hit_indexes(scene_pt)` sucht gezielt Shape/Feld durch den Item-Stack.
  - Deko-Linien (Grid/Achse) blockieren Hover/Klick auf darunterliegende interaktive Objekte nicht mehr.

- Ergebnis:
  - Grid und XY-Linien bleiben beim Mouseover stabil sichtbar.
  - Hover/Klick-Verhalten ist konsistenter bei Ueberlagerungen.

- Geaenderte Datei:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-061 (2026-02-04) - Rest-Fix: Linienstabilitaet + Linksklick-Drag
- Weiterer Stabilitaetsfix fuer Grid/Achsen:
  - Deko-Items werden jetzt als `ROLE_DECOR` markiert.
  - Deko-Items (Grid/Achsen/Labels) akzeptieren keine Mausbuttons.
  - Hit-Test ignoriert diese Deko-Items explizit.

- Linksklick-Verschieben repariert:
  - Im Select-Modus mit aktivem NodePick blockiert ein Leerklick nicht mehr den normalen Drag-Pfad.
  - Shapes lassen sich mit Linksklick wieder direkt verschieben.

- Geaenderte Datei:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

---

# Übergabe (2026-02-10)

## Aktueller Branch / Stand
- Branch: `workspace-settings`
- Letzter Commit (gepusht): `a88c652` – Start MDI: „Zurück zu Projekten“ Navigation
- Uncommitted lokal: `InitGui.py` (ELPlaner Toolbar Eintrag, **nicht** committed)

## Was zuletzt umgesetzt wurde
- Start-MDI (Projekt-Übersicht) kann zwischen **Projektliste** und **Schema-Liste** wechseln.
- Im Schema-View gibt es jetzt einen **„Projekte“**-Button (Zurück zur Projektliste).
- Projektwechsel resetet die erzwungene Projektansicht (zurück auf Schema-View sobald wieder ein Projekt aktiv ist).
- Commit + Push für diese Änderung ist erledigt.

## Relevante Dateien
- `sgk_library/elektro/ui/elplaner_start_document.py`
  - Start-Dokument (Projekt-Kacheln + Schema-Übersicht)
  - Rücksprung-Logik („Projekte“-Button)
- `sgk_library/elektro/ui/elplaner_main_menu_toolbar.py`
  - Start-Button fokussiert Start-MDI
- `sgk_library/elektro/ui/elplaner_dock_manager.py`
  - Main-Dock (nur Start-Button) + Schema-Toolbar-Dock
- `REVISION_HISTORY.md` enthält Eintrag **REV-085**

## Offene Punkte / ToDo
- Prüfen, ob `InitGui.py` Änderung (ELPlaner Toolbar) wirklich gewünscht ist:
  - aktuell **lokal geändert**, nicht committed
  - ggf. committen oder verwerfen
- Nächste Schritte abhängig von gewünschter UX:
  - Start-MDI Navigation (z.?B. „Zurück zu Projekten“) erweitern
  - ggf. Projektliste/Schema-Liste UI verfeinern

## Hinweise für nächste Session
- Immer **commit + push** (GitHub ist „Source of Truth“).
- Keine Fix-auf-Fix Änderungen; Root Cause sauber beheben.

## Update REV-250 (2026-02-21) - Symbol-Edit aus Ribbon/Browser
- Ziel:
  - Symbole direkt aus Ribbon-Symbolbrowser bearbeiten und in DB speichern.
- Umsetzung:
  - In `template_editor_dialog.py` wurde ein Symbol-Edit-Dialog ergaenzt
    (Name, Code, Kategorie, Beschreibung, SVG).
  - Kontextmenue im Symbolbrowser erweitert:
    - `Auswaehlen`
    - `Symbol bearbeiten...`
    - `Bibliothek bearbeiten...`
  - Ribbon-Kontextmenue (Symbol-Icon + History) erweitert:
    - `Symbol waehlen...`
    - `Symbol bearbeiten...`
    - `Bibliothek bearbeiten...`
  - Nach Speichern werden Symbol-Cache/History/Selection aktualisiert.
- Hinweis:
  - Kein visueller Pin/Dockpunkt-Designer enthalten; Edit aktuell ueber SVG/Text.
- Geaenderte Datei:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-251 (2026-02-21) - Symbol Designer visuell (SVG + Pins)
- Ziel:
  - Symbol-Bearbeitung ueber echte Arbeitsflaeche mit Pins, nicht nur SVG-Text.
- Umsetzung:
  - Neuer Dialog `sgk_library/elektro/ui/symbol_designer_dialog.py`:
    - Symbol aus DB laden (`sgk_elec_symbol`) und Pins laden (`sgk_elec_symbol_pin`)
    - Pins visuell verschiebbar
    - Pin-Parameter in Tabelle editierbar (Name/Typ/X/Y/Winkel)
    - SVG laden/anwenden
    - Neues Symbol anlegen (DB insert)
    - Hintergrund Bild/PDF import fuer Nachzeichnen
  - `template_editor_dialog.py` verdrahtet:
    - `Symbol bearbeiten...` nutzt jetzt den neuen Symbol-Designer
    - Kontextmenues erweitert um `Neues Symbol...` (Browser + Ribbon)
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/symbol_designer_dialog.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
- Checks:
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
- Offen:
  - Master-Designer-Basis (Template/Symbol/Schema als Varianten) als naechster Refactor.

## Update REV-252 (2026-02-21) - Symbol-Designer Drawer + Trace-Tools
- Rechter Bereich (SVG/Pins) wurde als geschlossener, ein-/ausfahrbarer Drawer umgesetzt.
- Rechts vertikale Reiter-Buttons (`SVG`, `Pins`) zum Oeffnen/Schliessen.
- Startansicht bleibt `Fit`.
- Neue Nachzeichnungs-Tools:
  - Auswahl, Linie, Rechteck, Ellipse, Polyline, Polyline Ende, Shape loeschen.
- Trace-Geometrie wird beim Speichern in das Symbol-SVG uebernommen (`sgk_trace_overlay`).
- Geaenderte Datei:
  - `sgk_library/elektro/ui/symbol_designer_dialog.py`
- Checks:
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-253 (2026-02-21) - Symbol-Edit via Master-Designer (MID)
- Bestehende Symbole (`id>0`) werden beim `Symbol bearbeiten...` jetzt ueber den bestehenden MID/Template-Designer geoeffnet.
- Aktuelles Symbol-SVG wird als Hintergrund geladen.
- Gezeichnete Shapes aus dem Master-Designer werden beim Speichern als Overlay in `sgk_elec_symbol.svg_source` zurueckgeschrieben.
- Pins bleiben erhalten (in diesem Schritt keine Pin-Migration in den Master-Dialog).
- Neue Symbole ohne ID nutzen weiterhin den dedizierten Erst-Anlage-Dialog.
- Geaenderte Datei:
  - `sgk_library/elektro/ui/symbol_designer_dialog.py`
- Checks:
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-254 (2026-02-21) - MID mit Design-Modi (master/schema/symbol/plan)
- Ziel:
  - Ein zentraler MID-Designer mit Modussteuerung statt separater Tool-Logik.

- Umsetzung:
  - `TemplateEditorDialog` hat jetzt `designer_mode`:
    - `master`: freie Arbeitsflaeche, kein Schema-Blatt/Rahmen
    - `schema`: Blattdarstellung wie bisher
    - `symbol`: freie Arbeitsflaeche fuer Symbol-Bearbeitung
    - `plan`: wie `schema`, aber mit reduzierten Tools
  - Modusspezifische Workspace-Werte eingefuehrt (`workspace_by_mode` im Payload).
  - Blatt-Rahmen wird nur in `schema/plan` gezeichnet.
  - `Fit` nutzt in freien Modi die gesamte Szene statt Blatt.
  - Achsenursprung liegt in freien Modi in der Mitte der Arbeitsflaeche.
  - Symbol-Master-Editor ruft MID jetzt mit `designer_mode="symbol"` auf.
  - Schema-Host oeffnet MID mit `designer_mode="schema"`; bei `SGK_schema_type="plan"` automatisch als `plan`.

- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/symbol_designer_dialog.py`

- Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK

- Offen:
  - Genaue Tool-Liste fuer `plan` fachlich finalisieren (welche Tools aktiv/inaktiv).
  - Optional: expliziter UI-Flow fuer neue Plan-Schemata (setzt `SGK_schema_type=plan`).

## Update REV-255 (2026-02-21) - Start-Icon MID Developer + Tagbarer Ribbon-Developer
- Start/Projekte:
  - Rechts wurde ein neues Icon `MID Developer` hinzugefuegt.
  - Klick oeffnet den zentralen MID im `master`-Modus mit aktivem Developer-Modus.

- MID Developer:
  - Neuer Ribbon-Reiter `Arbeitsflaechen` mit Umschaltern:
    - `Master`, `Schema`, `Symbol`, `Plan`
  - Moduswechsel laedt/speichert modusspezifische Workspace-Einstellungen.

- Icon-Manager (Kontextmenu):
  - Im Developer-Modus besitzen registrierte Ribbon-Funktionsicons ein Kontextmenu.
  - Multi-Select-Tagging pro Icon auf Modi:
    - `master`, `schema`, `symbol`, `plan`
  - Zusatzaktionen:
    - `Alle markieren`
    - `Alle entfernen`
  - Aktiver Modus filtert die Ribbon-Sichtbarkeit nach Tags.
  - Tag-Overrides werden in den Editor-Settings gespeichert (`dev_icon_tags`).

- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`

- Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK

- Offen:
  - Nicht-registrierte Funktionen ausserhalb Ribbon sind noch nicht im Tag-Kontextmenu enthalten.
  - Optional: globaler Tag-Manager-Dialog fuer alle Icons.

## Update REV-256 (2026-02-21) - Globaler Icon-Manager + feste Master-Regel
- Globaler Icon-Manager im MID Developer hinzugefuegt:
  - Zeigt alle registrierten Ribbon-Funktionsicons.
  - Mehrfachauswahl von Eintraegen.
  - Kontextmenue zur Multi-Tag-Zuweisung auf `master/schema/symbol/plan`.
  - Schnellaktionen: `Alle Tags`, `Keine Tags`.

- Aufrufwege:
  - Ribbon `Arbeitsflaechen` -> `Icon Manager`
  - Menue `Einstellungen` -> `Icon Manager...`

- Master-Regel jetzt fest implementiert:
  - Im `master` immer alle Menues/Funktionen/Icons sichtbar.
  - Kein Tag-Filter im `master` aktiv.
  - Gilt als Default auch fuer neue kuenftige registrierte Icons/Funktionen.

- Geaenderte Datei:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

- Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK

## Update REV-257 (2026-02-21) - Freie Arbeitsflaeche wie Symbol-Editor (px)
- Fuer freie Modi `master` und `symbol` jetzt explizit wie gewuenscht:
  - kein Blatt-/Formatbezug
  - XY-Kreuz + Default-Grid
  - Grid in Pixel (`px`), Standard-Schritt `10px`
  - `workspace_scale_ratio = 1:1`

- Technisch:
  - `_infer_reference_page_mm()` liefert in freien Modi `None`.
  - `Maßstab/Format`-Dialog ist in freien Modi deaktiviert (Hinweisdialog).

- Geaenderte Datei:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

- Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK

## Update REV-258 (2026-02-21) - Icon Manager als Baum inkl. Menue-Tagging
- Icon Manager zeigt jetzt Baumstruktur:
  - Menueknoten (Ribbon-Reiter)
  - darunter Funktionsknoten mit Icon

- Wichtig neu:
  - Menueknoten sind tagbar (`master/schema/symbol/plan`).
  - So kann ein ganzes Ribbon je Modus ausgeblendet werden,
    ohne jedes einzelne Icon zu taggen.

- Technisch:
  - Neue Persistenz: `editor_settings.dev_menu_tags`.
  - Menue-Tag-Filter wird in die Ribbon-Sichtbarkeit integriert.
  - Master-Regel bleibt unveraendert: im `master` alles sichtbar.

- Geaenderte Datei:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

- Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK

## Update REV-259 (2026-02-21) - Reiter "Symbole" im Modus "symbol"
- Fix umgesetzt:
  - Im Arbeitsflaechen-Modus `symbol` wird der Ribbon-Reiter `Symbole` jetzt eingeblendet.
- Geaenderte Datei:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-260 (2026-02-21) - Symbolauswahl im Symbol-Modus direkt auf Arbeitsflaeche
- Fix umgesetzt:
  - btnRibbonSymbolPick ist jetzt fuer schema und symbol getaggt.
  - Damit bleibt das ausgewaehlte Symbol im Modus symbol am Pick-Button sichtbar.

- Neu im Symbol-Modus:
  - Nach Auswahl aus der Symbolbibliothek wird das Symbol-SVG direkt in die Arbeitsflaeche geladen.
  - Die Ansicht wird nach dem Laden automatisch auf FIT gesetzt.

- Technisch:
  - Temporaere SVG-Datei fuer den Symbol-Hintergrund.
  - Hintergrund-Restore beim Verlassen des Modus symbol.
  - Temp-Cleanup bei Hintergrundwechsel/Loeschen und beim Schliessen des Dialogs.

- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py

- Check:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK


## Update REV-261 (2026-02-21) - Symbol Rendering/Fit im Symbol-Modus korrigiert
- Fix umgesetzt:
  - Fit im Modus symbol richtet sich jetzt auf die Symbol-Arbeitsflaeche (nicht mehr auf die globale grosse Scene).
  - Symbol-Arbeitsflaeche nutzt ein aus dem SVG ermitteltes Seitenverhaeltnis.
  - SVG-Hintergrund wird im Symbol-Modus als Vektor (QGraphicsSvgItem) gezeichnet.

- Ergebnis:
  - Symbol erscheint deutlich groesser und sauberer.
  - FIT verhaelt sich im Symbol-Modus korrekt.

- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py

- Check:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## Update REV-262 (2026-02-21) - Symbol verschwand bei Mouse-Move
- Fix umgesetzt:
  - SVG-Background-Item im Symbol-Modus wird jetzt mit stabiler Referenz gehalten.
  - Damit bleibt das Symbol nach Redraw/Mouse-Move sichtbar.

- Technisch:
  - symbol_bg_scene_item eingefuehrt.
  - Reset bei Restore/Hintergrundwechsel/Clear/Close.

- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py

- Check:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## Update REV-263 (2026-02-21) - Pins im Symbol-Modus eingeblendet
- Neu umgesetzt:
  - Pins werden aus sgk_elec_symbol_pin geladen und auf der Symbol-Arbeitsflaeche dargestellt.
  - Darstellung: Pin-Punkt, Label, kurze Richtungsanzeige (angle_deg).
  - Positionierung ist am gerenderten SVG verankert.

- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py

- Check:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## Update REV-264 (2026-02-21) - Pins editieren + SVG-Overlay speichern
- Pins im Symbol-Modus:
  - Dragging direkt auf der Arbeitsflaeche.
  - Kontextmenue fuer Pin hinzufuegen/bearbeiten/loeschen.
  - Pin-Dialog mit Name/Typ/X/Y/Winkel.
  - Delete entfernt aktiven Pin.

- SVG-Elemente:
  - Shapes im Symbol-Modus werden als Overlay in das SVG gemerged.
  - Save-Buttons speichern SVG + Pins in die DB.

- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py

- Check:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## Update REV-265 (2026-02-21) - Linkes Panel fuer Symbol-Editing
- Neu:
  - Linke Buttons im Symbol-Modus: Pins, SVG.
  - Pinliste mit Select/Add/Edit/Delete.
  - SVG-Editor mit Vorschau (Apply) und Reload.
  - Auswahl synchronisiert aktive Pin-Markierung.

- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py

- Check:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK
## Update REV-266 (2026-02-21) - Ursprung XY0 + SVG-Liste
- Symbol-Modus:
  - SVG wird am Achsenursprung (0,0) ausgerichtet.
  - Shape-Liste zeigt SVG-Elemente (Tag + ID) aus SVG-Parse.

- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py

- Check:
  - Not run (manuell testen im Symbol-Modus).

## 2026-02-21
- Symbol-Editor: erweitertes Debug fuer SVG/ViewBox/Element-Bounds/Origin/Pins beim Laden.

## 2026-02-21
- Symbol-Modus: Pins-Overlay deaktiviert (nur SVG sichtbar).

## 2026-02-22
- Symbol-Modus: Split-Render uebernimmt <g>-Transforms beim Mini-SVG Aufbau.

## 2026-02-22
- Symbol-Modus: ViewBox-TopLeft auf Achsenursprung ausgerichtet.

## 2026-02-22
- Symbol-Modus: View-Selection ueber scene.items und Segment-Overlay.

## 2026-02-22
- Symbol-Modus: Auswahl ueber renderer.boundsOnElement + Transform.

## 2026-02-22
- Symbol-Modus: Work-SVG mit IDs, shared renderer fuer Segment-Selection.

## 2026-02-22
- Symbol-Modus: Element-Offset via boundsOnElement, Selection ueber scene items.

## 2026-02-22
- Symbol-Modus: Work-SVG mit IDs, Element-Offsets via boundsOnElement.

## 2026-02-22
- Symbol-Modus: Ebene "Symbole" wird automatisch erstellt und aktiviert.

## 2026-02-22
- Grid Scene wird nur gezeichnet, wenn Ebene "Grid Scene" sichtbar ist.

## 2026-02-22
- Grid Scene gekoppelt an Layer-Sichtbarkeit; Grid liegt hinter Symbolen. Symbole Layer steuert Sichtbarkeit.

## 2026-02-22
- Session abgeschlossen: Rollback auf Commit 36935bc (Branch symbole, remote angepasst). Stand entspricht Grid/Layer-Z-Order Update.
- Offene Arbeit: SVG-Splitting/Selection/Transform-Tools fuer Symbol-Editor erneut planen.

## Update REV-294 (2026-02-22) - Symbol-Segment Kontextaktionen
- Symbol-Modus Kontextmenue erweitert fuer selektierte SVG-Segmente:
  - `Manipulation starten (Drag)`
  - `Verschieben...`
  - `Transformieren...`
  - `Spiegeln -> Horizontal/Vertikal`
  - `Kopieren`
  - `Loeschen`
- Umsetzung in `sgk_library/elektro/ui/template_editor_dialog.py`:
  - XML-basierte Segmentbearbeitung (transform/delete/duplicate) auf Basis selektierter Element-IDs.
  - Delete/Backspace loescht selektierte Segmente direkt.
  - Drag-Manipulation startet per Kontextaktion und wendet Translation beim Loslassen an.
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
- Offen:
  - Optional Live-Vorschau waehrend Drag-Bewegung (aktuell Apply auf Release).

## Update REV-295 (2026-02-22) - Live-Manipulation mit Bearbeitungsrahmen
- Symbol-Modus: Selektierte SVG-Segmente haben jetzt einen gemeinsamen Bearbeitungsrahmen mit Griffpunkten:
  - 8 Handles (Ecken/Kanten) fuer Skalierung
  - Rotations-Handle oberhalb des Rahmens
  - Move durch Ziehen im Rahmen/auf selektiertem Segment
- Live-Verhalten:
  - Transformation wird waehrend Mausbewegung direkt auf das Work-SVG angewendet.
  - ESC waehrend Drag setzt auf den Startzustand zurueck.
- Kontextmenu:
  - `Manipulation starten (Drag)` nutzt den neuen Live-Drag-Mechanismus.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-296 (2026-02-22) - Cursor + Mouse-HUD Ursprung
- Symbol-Live-Handles:
  - Cursorformen je Handle korrigiert (Diagonal/Horizontal/Vertikal, Rotate, Move).
  - Hover-Cursor im Symbol-Select-Modus direkt auf Handle/Segment aktiv.
- Mouse-HUD / Mausposition:
  - Anzeige X/Y jetzt vom Achsenursprung `(0,0)` aus.
  - Mit Seitenreferenz: mm/px relativ zu `(0,0)`.
  - Ohne Seitenreferenz (freie Modi): px relativ zu `(0,0)`.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-297 (2026-02-22) - Grid-Scene bleibt stabil bei Mouse-Move
- Fix im Symbol-Modus:
  - Hover-Redraw ueber `shapeHovered/fieldHovered` ist dort deaktiviert.
  - Dadurch verschwinden/flackern Grid-Scene Linien bei Mausbewegung nicht mehr.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-298 (2026-02-22) - Grid stabil + Live-Intervall ruhiger
- Symbol-Modus Grid-Scene:
  - Grid-Z auf moderaten Bereich gesetzt (`-80`), weiterhin hinter Symbolen.
  - Stabilere Darstellung bei schnellen Redraws.
- Live-Manipulation:
  - Update-Intervall gedrosselt (`~35ms`), dadurch ruhigeres Ziehen.
  - Beim Loslassen wird finale Transformation immer angewendet.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-299 (2026-02-22) - Grid-Fallback + Live-Intervall x2
- Grid-Scene Draw robuster gemacht:
  - Draw-Check nutzt jetzt `_grid_scene_visible_for_draw()` mit Fallbacks
    (lokalisierter Name, kanonischer Name, Layer-ID `layer1`).
- Live-Manipulation:
  - Intervall wie gewuenscht verdoppelt: `70ms` pro Live-Apply.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-300 (2026-02-22) - MID Developer Settings persistent
- Ursache behoben:
  - MID Developer wurde bisher ohne dauerhafte Persistenz geoeffnet.
- Neu:
  - Editor-Settings (inkl. Icon-Manager Tags) werden in FreeCAD-Preferences gespeichert und beim Oeffnen geladen.
  - Pfad: `User parameter:BaseApp/Preferences/SGKLibrary/Elektro`
  - Key: `mid_developer_editor_settings_json`
- Geaenderte Datei:
  - sgk_library/elektro/ui/elplaner_start_document.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py` = OK

## Update REV-301 (2026-02-22) - Live-Intervall auf 20ms
- Live-Manipulation wieder beschleunigt:
  - `min_apply_dt` auf `20ms` gesetzt (schnelleres Live-Feedback).
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-302 (2026-02-22) - 10ms Live + FullViewport Grid-Stabilisierung
- Live-Manipulation beschleunigt:
  - `min_apply_dt = 0.010`.
- Grid-Scene Stabilisierung bei geladenen Symbolen:
  - Preview nutzt jetzt `QGraphicsView.FullViewportUpdate`.
  - Ziel: kein Verschwinden der Grid-Linien durch Partial-Update-Artefakte bei Mouse-Move.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-303 (2026-02-22) - Globales 10ms Intervall + Symbol-Grid Stabilisierung
- Live-Manipulation globalisiert:
  - `_LIVE_APPLY_MIN_DT = 0.010` als zentrale Konstante.
  - Jetzt aktiv fuer Symbol-Drag und normalen Shape-Drag (arbeitsflaechenuebergreifend).
  - Beim Loslassen wird der letzte Mauspunkt immer final eingerechnet.
- Grid-Scene im Symbolmodus:
  - Split-SVG-Items sind jetzt `NoButton` + `NoCache`.
  - Ziel: Repaint-/Invalidierungs-Artefakte vermeiden, bei denen Grid-Linien bei Mouse-Move verschwinden.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-304 (2026-02-22) - Grid Z-Order dauerhaft stabil
- Ursache:
  - Grid-Linien lagen in Teilen des Renderpfads auf unguenstigen Z-Bereichen.
- Fix:
  - Symbolmodus: Grid auf `z=-35` (sichtbar ueber Bg, unter Symbolsegmenten).
  - Sonstige Modi: Grid auf `z=15` (sichtbar ueber Seitenhintergrund, unter Shapes).
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-305 (2026-02-22) - Grid Scene als Standard-Overlay ohne Ebene
- Grid-Scene entkoppelt:
  - Nicht mehr Teil der normalen Ebenenliste.
  - Nicht mehr ueber Ebenen-Sichtbarkeit/Lock gesteuert.
- Persistente Alt-Daten:
  - Eventuelle alte `Grid Scene` Layer werden beim Normalisieren automatisch entfernt.
- Sichtbarkeit:
  - Nur noch ueber `Show Grid` / Grid-Settings gesteuert.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-306 (2026-02-22) - Grid Rendering auf drawBackground
- Technischer Wechsel:
  - Grid wird nun in `_TemplatePreviewView.drawBackground(...)` gezeichnet.
  - Keine Grid-Linien-Scene-Items mehr.
- Vorteile:
  - Keine Z-Order-Konflikte mit Symbolsegmenten.
  - Stabilere Darstellung bei Mouse-Move/Live-Manipulation.
- Nebenwirkung:
  - Der zuvor eingebaute harte Scene-Invalidate-Hack wurde entfernt.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-307 (2026-02-22) - Symbol Workspace = Master Workspace
- Clone umgesetzt:
  - Symbolmodus liest Workspace-Parameter aus Master-Modus.
  - Beim Speichern im Symbolmodus wird Master mit aktualisiert.
- View/Fit vereinheitlicht:
  - Symbol nutzt dieselbe Fit-Logik wie Master (kein page-rect-Sonderfall).
- Page-Berechnung vereinheitlicht:
  - Keine `symbol_ratio`-Sonderhoehe mehr in `_redraw_preview()`.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-308 (2026-02-22) - Rueckbau Symbol=Master Clone
- Der Test-Clone von Master auf Symbol wurde komplett zurueckgenommen.
- Symbolmodus nutzt wieder eigene Workspace-/Fit-/Page-Logik wie vor REV-307.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-309 (2026-02-22) - Mouse-Over auf XY-Achse entkoppelt
- Ursache:
  - Node-Hit-Logik lief auch ohne aktiven Node-Pick und erfasste Axis-Targets.
- Fix:
  - Node-Hit-Test nur bei `node_pick_enabled`.
  - Axis-Node-Targets nur zeichnen, wenn Node-Pick aktiv ist.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-310 (2026-02-22) - XY-Achse aus Scene-Items entfernt
- Neuer Pfad:
  - `set_foreground_axes(...)` + `drawForeground(...)` in `_TemplatePreviewView`.
- Alter Pfad entfernt:
  - Keine `scene.addLine/addText` fuer X/Y-Achse mehr im Grid-Draw.
- Wirkung:
  - Achsen reagieren nicht mehr als Objekte auf Mouse-Over.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-311 (2026-02-22) - Icon Manager persistiert pro Benutzer + Fadein Panels zuweisbar
- Persistenz neu:
  - User-Key `template_editor_icon_manager_json` speichert `dev_icon_tags` und `dev_menu_tags`.
  - Beim Oeffnen werden User-Overrides ueber Template-Defaults gemerged.
- Icon-Manager erweitert:
  - Eigene Kategorie `Fadein Panels` mit linken Panel-Toggles.
  - Symbol-spezifische Panels (`SVG`, `Pins`) sind jetzt sichtbar und mit `symbol` vorbelegt.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py` = OK

## Update REV-312 (2026-02-22) - Shapes workspace-spezifisch
- Neu:
  - `designer_modes` pro Shape.
- Wirkung:
  - In Symbol gezeichnete neue Shapes erscheinen nicht mehr in Master (und umgekehrt), sofern Tags gesetzt sind.
  - Shape-Liste/Klick/Update nutzt robustes Mapping ueber Item-UserRole.
- Hinweis:
  - Legacy-Shapes ohne `designer_modes` bleiben global sichtbar; optional migrierbar.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-313 (2026-02-22) - Shape Fadein pro Arbeitsflaeche strikt
- Fix:
  - Legacy-Shapes ohne Mode-Tag werden beim Dialogstart dem aktuellen Mode zugeordnet.
  - Untagged-Fallback ist nun master-only statt global sichtbar.
- Wirkung:
  - Beim Wechsel der Arbeitsflaeche tauchen keine Shapes anderer Arbeitsflaechen mehr in der Shape-Liste auf.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-314 (2026-02-22) - Fadein Inhalte strikt pro Arbeitsflaeche
- Implementiert:
  - `content_by_mode` fuer komplette Arbeitsflaechen-Inhalte.
  - Beim Moduswechsel Save/Restore des jeweiligen Zustands.
- Enthalten pro Modus:
  - Felder, Shapes, Constraints, Ebenen, aktive Ebene.
- Effekt:
  - Keine Vermischung mehr in Fadein-Listen zwischen Arbeitsflaechen.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-315 (2026-02-22) - Globaler Layer-Guard beim Zeichnen
- Global umgesetzt:
  - Zeichnen startet nur noch auf gueltiger aktiver Ebene.
- Neue Blockierungen mit Meldung:
  - Keine Ebene: " Keine Ebene Vorhanden, erstllen sie zuerst eine Ebene"
  - Ebene gesperrt: "Aktive ebene ist Gespert, bitte entsperren oder andere eben verwenden."
  - Ebene ausgeblendet: "Active eben ausgeblendet, Bitte dise ebene Einblenden oder andere ebene verwenden"
- Technische Wirkung:
  - Layer wird beim Start der Draw-Aktion zentral geprueft und dann fuer das neue Shape verwendet.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-316 (2026-02-22) - Pin-Overlay auf bestehende Symbol-Segmentlage ausgerichtet
- Ziel:
  - Pins exakt auf die aktuelle Segmentdarstellung legen, ohne Segmentcode zu veraendern.
- Umsetzung:
  - Pin-Overlay als Child-Gruppe der Symbolgruppe belassen (gleicher Group-Transform).
  - Zusaetzlicher Pin-Offset nur auf Pin-Seite: Differenz der lokalen Mittelpunkte
    zwischen Segment-Bounds und Pin-Bounds.
  - Offset konsistent fuer Rendern, Hit-Test, Drag und Maus->Pin-Local verwendet.
- Ergebnis:
  - Visuelle Deckung Pin <-> Segment hergestellt, Symbol-Renderpfad bleibt unberuehrt.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-317 (2026-02-22) - Line Tool: Geometrie + Live HUD Massen korrigiert
- Ziel:
  - Konsistente Laengen-/Winkelanzeige im Line-Tool (Geometrie-Feld und Live-HUD).
- Umsetzung:
  - Korrektur der Line-Laengenberechnung auf X/Y-basierte Anzeige-Einheiten.
  - `Linie Len/Winkel` nutzt wieder korrekte X/Y-Komponenten statt fehlerhafter Misch-Skalierung.
  - Live-HUD und Tooltip auf denselben Berechnungspfad gebracht.
- Wirkung:
  - Geometrie-Laenge und Live-HUD zeigen gleiche, plausible Werte.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-318 (2026-02-22) - Symbol-Ghost-Insert stabilisiert
- Ziel:
  - Ghost-Vorschau fuer Symbol-Insert in Schema/Plan sichtbar und reproduzierbar.
- Umsetzung:
  - Ghost-Enable fuer Blattmodi (`schema`, `plan`) vereinheitlicht.
  - Fallbacks fuer Ghost-Daten:
    - SVG aus Payload -> DB (`symbol_id`) -> selektiertes Symbol.
    - Layer-Fallback fuer Ghost-Zeichnung.
  - Ghost-Activation robust gemacht:
    - bei selektiertem Symbol wird Ghost auch lazy (Mouse-Move/Draw) gestartet.
    - bei Platzierung bleibt Insert aktiv fuer Mehrfachplatzierung.
- Wirkung:
  - Symbol-Insert-Flow robuster gegen leere/verspaetete Symboldaten.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

## Update REV-319 (2026-02-23) - Start/Schema TopLevel + Offene Projekte + Save/Close Guard
- Status: DONE
- Ziel:
  - Start und Schema-MID als eigenstaendige Fenster (TopLevel).
  - Sichtbares Speichern fuer Projekt/Seite.
  - Sicheres Schliessen mit Abfrage bei ungespeicherten Aenderungen.
  - Start-Tab `Offene Projekte` mit Projekt-Tabs und Containerliste.
- Umsetzung:
  - `schema_mdi_view.py`
    - TopLevel-Fensterpfad fuer Schema-Designer aktiviert.
    - Toolbar-Aktionen `Projekt speichern` und `Seite speichern` hinzugefuegt.
    - Close-Interception mit Save/Discard/Cancel fuer dirty Zustand.
  - `elplaner_start_document.py`
    - Start-UI als TopLevel-Fenster.
    - Neuer Tab `Offene Projekte` mit pro Projekt-Tab.
    - Pro Projekt: `Speichern` und `Schliessen` + eingebettete Container-Uebersicht.
  - `elplaner_project_overview.py`
    - Container-orientierte Uebersicht (Container/Typ/Erstellt/Geaendert/Status/Aktionen).
- Ergebnis:
  - Projekt-/Seiten-Speicherung ist direkt sichtbar bedienbar.
  - Fenster-Schliessen triggert Save-Flow statt stilles Verwerfen.
  - Offene Projekte sind zentral im Start-Fenster verwaltbar.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/ui/elplaner_project_overview.py`

## Update REV-320 (2026-02-23) - Mehrfach-Line Tool (global) ausgebaut
- Status: PARTIAL
- Ziel:
  - Globales Mehrfach-Line Tool im Schema-Ribbon mit Konfig-Dialog.
  - Segmentiertes Zeichnen (Linksklick = Richtungswechsel, Rechtsklick = Ende).
  - Start-/Endsymbol, Linienstil, Dicke, Farbe pro Teil-Linie.
  - Historie fuer Tool-Konfiguration.
- Umsetzung:
  - Neues `MultiLineConfigDialog` mit Anzahl/Abstand + Zeilenkonfiguration + History.
  - Tool-Integration in linke Tools + Ribbon + Schema-Ribbon-Abschnitt.
  - Doppelklick auf Tool oeffnet Konfiguration.
  - Persistenz in `editor_settings`: `multiline_tool_config`, `multiline_tool_history`.
  - Terminalsymbole nur am Start/Ende des Gesamtzugs.
  - ESC beendet/abbricht aktive Insert-/Draw-States konsistent.
  - Linien-Reihenfolge stabilisiert (kanonische Normale fuer 1..N).
  - Corner-Join auf pending-Join umgestellt (Join erst bei realem Folgesegment).
- UI-Feinschliff:
  - Dropdowns nicht vergroessert, nur Symbolgrafiken deutlich vergroessert fuer bessere Erkennbarkeit.
- Geaenderte Datei:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
- TODO offen:
  - Eckknoten/Faecher-Verhalten weiter verfeinern bis alle Winkel sauber fix verbunden sind.

## Session Update 2026-02-23
- Branch: `schema-design`
- Letzter stabiler Push: `0e75f3e` (Multiline Docking: Anchor-Modell + Self-Docking aus)
- Danach weitere lokale Iteration auf `template_editor_dialog.py`:
  - Dock-Toleranz erweitert
  - Click-/Live-Anchor Angleichung begonnen
  - Dock-Live-Submodus (`dock_live_mode`) vorbereitet
- Aktueller Stand: PARTIAL
  - Self-Docking-Fehler behoben
  - Live-Andockung nach Startklick und 5mm-Knotenversatz noch nicht final stabil

### Naechster Startpunkt
- Datei: `sgk_library/elektro/ui/template_editor_dialog.py`
- Fokus:
  1. Dock-Live-Submodus finalisieren (Vorschau/Klick identisch)
  2. Richtungslogik fuer vertikal/horizontalen Abgriff fixieren
  3. Endknotenversatz strikt aus `spacing_mm` ableiten

## Session Update 2026-02-25 19:35 (Rollback auf f74a9b8)
- Status: DONE
- Umsetzung:
  - Arbeitsstand auf lokalen Checkpoint `f74a9b8` zurueckgesetzt.
  - Spaetere lokale Iterationen verworfen.
  - Session-Handover und Revision-History synchronisiert.
- Offene Punkte:
  - Ghost-Start nach Endpunkt-Linksklick stabilisieren.
  - Kreuzungen bei Richtungswechsel > 90deg verhindern.
  - Abstaende (`spacing_mm`) unveraendert lassen.

## Session Update 2026-02-26 (Runtime-Debug Ausbau + Ghost-Analyse)
- Status: PARTIAL (Debug-Basis steht, Ghost-Live-Verifikation offen)
- Umsetzung:
  - Neuer separater Runtime-Debuger in `sgk_library/elektro/ui/debug_runtime.py`.
  - Integration in `template_editor_dialog.py` (Toggle/Open/Settings im Settings-Menue).
  - Debug-Fenster:
    - Baumansicht (gruppierte Runtime-Pfade)
    - Live-Log mit fortlaufenden Events
    - Copy/Clear/Enabled/Settings
  - Debug-Settings:
    - Baumstruktur mit Like-Filter
    - Auswahlmodi `All/None/Custom`
    - Manuelles `Refresh` (kein Auto-Refresh)
  - Runtime-Abdeckung erweitert:
    - Maus-Events (`press/move/release`, wheel, double click)
    - Kontext-Events (`open`, menu open/chosen an relevanten Handlern)
    - UI-Handler-/Trace-Pfade
    - DB-Queries via `emit_db` (maskiert)
  - Performance-Schutz:
    - Profiler nur bei aktiv angeforderten `runtime.trace*`-Pfaden
    - Render-Throttling fuer Debug-Fenster
  - Ghost-spezifisch:
    - Snapshot-Events fuer Live und Render hinzugefuegt:
      - `runtime.multiline.ghost.live.snapshot.*`
      - `runtime.multiline.ghost.render.snapshot.*`
    - Dict-Events werden in Unterpfade aufgeteilt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/debug_runtime.py` (neu)
  - `sgk_library/elektro/ui/template_editor_dialog.py`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/debug_runtime.py` = OK
- Offene Punkte:
  - Nutzer sieht weiterhin zu wenig Ghost-Log; Live-Verifikation in laufender UI-Session erforderlich.
  - Danach Root-Cause vom Flip (Horizontal->Vertikal Richtung y0) mit den neuen Runtime-Pfaden isolieren.

## Session Update 2026-02-27 (Multiline V2 Auslagerung + Iteration)
- Status: PARTIAL
- Umsetzung:
  - V2 als separates Modul aufgebaut: `sgk_library/elektro/ui/multiline_v2_tool.py`.
  - Template auf Delegation gestellt (V2-Prestart/Live/Press ueber Engine).
  - V2 in Tool-UI integriert (Left Tools, Ribbon Tools, Schema Ribbon).
  - Blattgrid-Snap fuer V2-Prestart angebunden.
  - V2-Label als Text-Shape beim Bestaetigen eingefuegt.
  - V2-Keys (SHIFT/CTRL) in Engine verschoben, um Code-Mischung zu vermeiden.
  - V2-Anchor/Matching mehrfach iteriert (inkl. Start-Anchor-Regel).
  - Runtime-Debug fuer V2-Namespaces erweitert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py` (neu)
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/debug_runtime.py`
- Check:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/multiline_v2_tool.py` = OK
- Offene Punkte:
  - CTRL-Toggle kann in V2 noch zu Verdrehung/Identitaetskonflikten fuehren.
  - Zielknoten-/Schenkellaengenregel bei Andockung in Winkel-Faellen finalisieren.
  - Weiterarbeit explizit auf naechste Session verschoben.
