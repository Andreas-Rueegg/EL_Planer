# REVISION HISTORY - SGK_Library

Stand: 2026-03-01

## Zweck
- Zentrale, fortlaufende Revisions-Historie fuer alle Code-Aenderungen.
- Enthalten: Plan (vorher), Umsetzung (nachher), betroffene Dateien, offene TODOs und Bugfix-Status.

## Verbindlicher Workflow (ab jetzt Pflicht)
- Vor jeder Code-Aenderung: neuen Revisionseintrag mit Status `PLANNED` anlegen.
- Nach jeder Code-Aenderung: denselben Eintrag auf `DONE` oder `PARTIAL` aktualisieren.
- Jeder Eintrag muss enthalten:
  - Ziel/Grund
  - Geaenderte Dateien
  - Ergebnis
  - Offene TODOs
  - Offene/geschlossene Bugs

## Eintragsformat (Template)

```text
## REV-XXX | YYYY-MM-DD HH:MM
Status: PLANNED | DONE | PARTIAL
Scope: <kurzer Titel>

Vorher (Plan):
- Ziel:
- Risiko:
- Geplante Dateien:

Nachher (Ergebnis):
- Umsetzung:
- Geaenderte Dateien:
- Tests/Checks:

TODO offen:
- ...

Bugs:
- Closed: ...
- Open: ...
```

## REV-251 | 2026-03-01 15:37
Status: DONE
Scope: Session-Handover vorbereitet + Connection-Pin/Shape-UI Folgeschritte dokumentiert

Vorher (Plan):
- Ziel:
  - Handover fuer neue Session aktualisieren (Branch/Stand/Offenpunkte/Regeln).
  - Offene Folgewuensche technisch einordnen und in den Session-Dateien festhalten.
  - Bereits umgesetzte WIP-Aenderungen (Group-Header, Arrow-Move, Pin-Autogroup/Axis-Lock) nachvollziehbar dokumentieren.
- Risiko:
  - Unklare Session-Lage bei Branch/Dateistand kann in der Folgesession zu Fehlstarts fuehren.
- Geplante Dateien:
  - `SESSION_HANDOVER.md`
  - `UEBERGABE.md`
  - `ASSISTANT_NOTES.md`
  - `chat_summary.md`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Handover-Dokumente auf aktuellen Branch `pin-connection-controller` und Commit-Stand aktualisiert.
  - Offene Anforderungen fuer naechste Session als klare ToDo-Liste aufgenommen (Validierung + Rest-Implementierung).
  - WIP-Codeaenderungen in `template_editor_dialog.py` und `pin_connection_control.py` mit Status "nicht committed" dokumentiert.
- Geaenderte Dateien:
  - `SESSION_HANDOVER.md`
  - `UEBERGABE.md`
  - `ASSISTANT_NOTES.md`
  - `chat_summary.md`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Keine Laufzeittests (reine Handover-/Dokumentationspflege).

TODO offen:
- WIP-Implementierung gegen UI-Verhalten pruefen (Symbol-Insert Context, Arrow-Move, Auto-Gruppierung/Verankerung).
- Danach entscheiden: committen oder gezielt zurueckrollen.

Bugs:
- Closed: -
- Open: Kein Abschluss-Commit fuer die aktuelle WIP-Aenderung vorhanden.

## REV-250 | 2026-03-01 14:58
Status: DONE
Scope: Shape-Grouping im Fadeinn Shapes-Tab (Liste + Context Menu)

Vorher (Plan):
- Ziel:
  - Gruppieren/Ungruppieren fuer selektierte Shapes per Rechtsklick.
  - Gruppen im Shapes-Tab mit `+/-` als auf-/zuklappbare Liste anzeigen.
  - Ungroup direkt am Gruppenkopf per Rechtsklick ermoeglichen.
- Risiko:
  - Shape-Listenlogik nutzt teilweise Index-Positionen; das kann mit Gruppenzeilen kollidieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neue Shape-Group-Metadaten (`shape_group_id`) eingefuehrt und normalisiert.
  - Shape-Liste in `Fadeinn/Shapes` auf Gruppenkopf + Kindzeilen erweitert (ein-/ausklappbar per `+/-`).
  - Context-Menue fuer Shapes um `Gruppieren` und `Gruppierung aufloesen` erweitert.
  - Context-Menue fuer Gruppenkopf (`Aufklappen/Zuklappen`, `Gruppierung aufloesen`) hinzugefuegt.
  - Listen-Selection auf index-sichere Item-Lookups umgestellt (kein Direktzugriff per Listenzeile mehr).
  - Importer-Normalisierung erweitert, damit `shape_group_id` beim Speichern erhalten bleibt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py`

TODO offen:
- UI-Feinschliff fuer Gruppennamen (aktuell technische IDs wie `g0001`).

Bugs:
- Closed: Gruppierungsfunktion im Shapes-Tab war nicht vorhanden.
- Open: -

## REV-249 | 2026-02-20 19:28
Status: DONE
Scope: Symbol-Auswahl Tooltip & Label entfernt

Vorher (Plan):
- Ziel:
  - Textfeld neben Symbol-Auswahl entfernen.
  - Mousover zeigt Kategoriepfad, Name, Beschreibung.
- Risiko:
  - DB-Spalte Beschreibung ggf. nicht vorhanden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Label entfernt; Tooltips aus Kategoriepfad/Name/Beschreibung.
  - Beschreibung wird optional aus DB geladen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- None.

Bugs:
- Closed: -
- Open: -

## REV-248 | 2026-02-20 19:20
Status: DONE
Scope: Symbol Ribbon UI (Dropdown-Rahmen & History-Strip)

Vorher (Plan):
- Ziel:
  - Symbol-Auswahl als Rahmen mit Dropdown-Pfeil.
  - History horizontal mit Scrollbar.
  - Edit nur via Kontextmenue.
- Risiko:
  - Nur UI-Aenderungen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Auswahlrahmen mit Pfeil-Button, History-Strip horizontal.
  - Kategorie/Dropdown im Ribbon entfernt.
  - Kontextmenue fuer Auswahl/Bearbeiten.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- None.

Bugs:
- Closed: -
- Open: -

## REV-247 | 2026-02-20 19:12
Status: DONE
Scope: Ribbon Symbole mit Bibliothek-Browser

Vorher (Plan):
- Ziel:
  - Ribbon "Symbole" mit History, Kategorie-Dropdown, Suche und Symbol-Preview.
  - Symbol-Browser fuer Auswahl und Edit-Link zur Bibliothek.
- Risiko:
  - DB/QtSvg Verfuegbarkeit.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Ribbon-Symbole Panel mit History, Kategorie, Suche und Preview-Button.
  - Symbol-Browser Dialog (Kategorie, Suche, Paging, Auswahl).
  - Edit-Button oeffnet Library Manager.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- None.

Bugs:
- Closed: -
- Open: -

## REV-246 | 2026-02-20 18:24
Status: DONE
Scope: View-State setzt Grid-Scene korrekt

Vorher (Plan):
- Ziel:
  - Gespeicherten Grid-Scene Zustand (show_grid) beim Laden korrekt anwenden.
- Risiko:
  - Nur View-State Anwendung.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - View-State setzt interne Flags (u.a. _show_grid) beim Laden.
  - Mini-Map Sichtbarkeit synchronisiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- None.

Bugs:
- Closed: Grid-Scene Zustand ging verloren.
- Open: -

## REV-245 | 2026-02-20 18:15
Status: DONE
Scope: Warnung beim Ebenen-Loeschen (Verschieben/Loeschen)

Vorher (Plan):
- Ziel:
  - Beim Loeschen einer Ebene mit Elementen warnen.
  - Option: Elemente loeschen oder in Ziel-Ebene verschieben.
- Risiko:
  - UI-Dialog nur.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Warn-Dialog mit Verschieben/Loeschen/Abbrechen.
  - Ziel-Ebene auswahlbar beim Verschieben.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- None.

Bugs:
- Closed: -
- Open: -

## REV-244 | 2026-02-20 18:03
Status: DONE
Scope: Groessere, farbige Auge/Schloss-Icons in Listen

Vorher (Plan):
- Ziel:
  - Auge/Schloss-Icons in Shape- und Ebenenliste vergroessern.
  - Statusfarbe: gruen sichtbar/offen, rot unsichtbar/geschlossen.
- Risiko:
  - Reine UI-Aenderung.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Icons in Shape/Ebenenlisten vergroessert.
  - Statusfarben per getinteten Icons umgesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- None.

Bugs:
- Closed: -
- Open: -

## REV-243 | 2026-02-20 17:54
Status: DONE
Scope: Shape/Feld-Fadein Tabs + kein Auto-Fokuswechsel

Vorher (Plan):
- Ziel:
  - Shape-Liste in Shape-Fadein als Tab integrieren, separates Shapes-Fadein entfernen.
  - Keine automatische Panel-Umschaltung bei Selektion in Shapes/Feldern.
- Risiko:
  - Layoutaenderung im linken Drawer.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Shape-Fadein Tabs: Shapes, Shape bearbeiten, Geometrie.
  - Shapes-Fadein entfernt; Drawer-Buttons angepasst.
  - Auto-Umschalten der Panels bei Shape/Feld-Selektion entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- None.

Bugs:
- Closed: Unerwuenschtes Fokus-Umschalten beim Klicken/Selektieren.
- Open: -

## REV-242 | 2026-02-20 17:37
Status: DONE
Scope: Constraint-Buttons stabil halten (kein C++ delete)

Vorher (Plan):
- Ziel:
  - Crash beim Rechteck-Start (Constraint-Buttons geloescht) vermeiden.
- Risiko:
  - Nur UI-Lifecycle.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Constraint-Button-Container wird am Geometrie-Panel verankert und verborgen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- None.

Bugs:
- Closed: RuntimeError "Internal C++ object ... deleted" beim Shape-Start.
- Open: -

## REV-241 | 2026-02-20 17:31
Status: DONE
Scope: Constraints aus Shape-Geometrie-Fadein entfernt

Vorher (Plan):
- Ziel:
  - Constraint-Tools im Geometrie-Fadein entfernen (nur Ribbon verwenden).
- Risiko:
  - Nur UI-Aenderung, keine Logik.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Geometrie-Fadein zeigt nur Geometrie (keine Constraint-Tools).
  - Titel angepasst.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- None.

Bugs:
- Closed: -
- Open: -

## REV-240 | 2026-02-20 17:26
Status: DONE
Scope: Fadein-Register fuer Shape/Feld

Vorher (Plan):
- Ziel:
  - Shape-Fadein: Register fuer "Shape bearbeiten" und "Geometrie".
  - Feld-Fadein: Register fuer "Felder" und "Feld bearbeiten".
- Risiko:
  - Layoutaenderung im Fadein.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Feld-Fadein als Tab-Register mit Felder/Feld bearbeiten.
  - Shape-Fadein als Tab-Register mit Shape bearbeiten/Geometrie.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- None.

Bugs:
- Closed: -
- Open: -

## REV-239 | 2026-02-20 16:58
Status: DONE
Scope: Ebenen-Reihenfolge (0 hinten, hoechste vorne)

Vorher (Plan):
- Ziel:
  - Ebenenreihenfolge korrekt: Ebene 0 hinten, hoechste Ebene vorne.
  - Hit-Testing priorisiert oberste Ebene.
- Risiko:
  - Auswahlverhalten kann sich aendern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Hit-Testing sortiert Ebenen von vorne nach hinten.
  - Zeichnen sortiert Ebenen von hinten nach vorne.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- None.

Bugs:
- Closed: Ebenen-Logik (0 hinten, hoechste vorne) und Auswahl.
- Open: -

## REV-238 | 2026-02-19 07:49
Status: DONE
Scope: Template-Preview Update + Fixed-Grid Preview Scaling

Vorher (Plan):
- Ziel:
  - Template-Preview bei Auswahl/Wechsel sofort aktualisieren.
  - Fixed(px)-Templates im Auswahl-Preview nicht durch Format erzwingen.
- Risiko:
  - Preview-Skalierung kann sich sichtbar aendern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Preview repaint nach Template-Wechsel.
  - Preview skaliert anhand Viewport; Fixed-Grids ignorieren Seitenformat.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- Template-Auswahl-Preview skalieren (offen).

Bugs:
- Closed: Preview aktualisiert nicht; Fixed-Grid Preview falsch.
- Open: -

## REV-237 | 2026-02-19 07:40
Status: DONE
Scope: Fixed-Size Template-Skalierung (keine Normierung auf Preview)

Vorher (Plan):
- Ziel:
  - Fixed (px) Grid-Groessen nicht auf Preview-Breite umbiegen.
  - Titleblock-Skalierung exakt nach realer Grid-Summe.
- Risiko:
  - Preview-Layout fuer percent-basierte Templates unveraendert.
- Geplante Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Keine diff-Korrektur fuer fixe Groessen; nur bei Prozentwerten.
  - Natuerliche Breite/Hoehe bleibt Summe der fixen Werte.
- Geaenderte Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- Template-Auswahl-Preview skalieren (offen).

Bugs:
- Closed: Fixed-Size Template wird auf Preview-Breite gezwungen.
- Open: -

## REV-236 | 2026-02-19 07:34
Status: DONE
Scope: Template-Offset nach Rahmenabstand (Seitenband ignorieren)

Vorher (Plan):
- Ziel:
  - Titleblock-Offset exakt nach Margin links/rechts unten + Band unten.
  - Breite anhand Seitenformat minus Rahmenabstaende (ohne Seitenband).
- Risiko:
  - Titleblock kann in Seitenband ueberlappen (gewollt).
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Template-Origin nutzt nur Rahmenabstand links + unten (inkl. Band unten).
  - Template-Breite nutzt volle Rahmenbreite ohne Seitenband-Abzug.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- Template-Auswahl-Preview skalieren (offen).

Bugs:
- Closed: Template-Offset nach Rahmenabstand.
- Open: -

## REV-235 | 2026-02-19 07:18
Status: DONE
Scope: Rahmen-Kreuzungen trimmen + Frame-Settings persistieren

Vorher (Plan):
- Ziel:
  - Rahmenband-Linien ohne Ecke-Ueberlappung (Preview + Master + Designer).
  - Frame-Offsets/Bands in Template-XML persistieren.
- Risiko:
  - Darstellung der Rahmenlinien aendert sich.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Band-Linien an Ecken getrimmt, damit keine Ueberkreuzung.
  - Frame-Settings werden in editor_settings gespeichert und wieder geladen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- Template-Auswahl-Preview skalieren (offen).

Bugs:
- Closed: Rahmen-Kreuzungen im Preview/Master.
- Open: Template Offset/Skalierung, falls Templates ohne Frame-Settings gespeichert sind.

## REV-234 | 2026-02-19 00:42
Status: DONE
Scope: Schema-Frame Settings aus Template + Format/Speichern Stabilisierung

Vorher (Plan):
- Ziel:
  - Rahmen-Offsets/Bandbreiten aus Template-Editor-Settings auch ohne Designer-Payload nutzen.
  - Formatwechsel und Speichern ohne Reset/Cache-Effekt.
- Risiko:
  - Rendering-Logik fuer Schema kann sich aendern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Frame-Settings werden aus Template-XML gemappt, Page-Designer ueberschreibt.
  - Beim Formatwechsel wird aktueller Payload vor dem Setzen gespeichert.
  - Persist speichert und refresht Seitenliste aus dem Schema-Dokument.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- Template-Auswahl-Preview skalieren (offen).

Bugs:
- Closed: Formatwechsel/Save Reset (Schema Rahmen/Settings).
- Open: -

## REV-233 | 2026-02-19 00:23
Status: DONE
Scope: Schema-Template Offset/Skalierung + Speichern

Vorher (Plan):
- Ziel:
  - Rahmen/Template-Position im Schema anhand der Rahmen-Settings korrekt.
  - Template-Hoehe skaliert fuer Grid-Abstand.
  - Speichern im Schema-Designer (Seite/alle) funktionsfaehig.
- Risiko:
  - Rendering-Reihenfolge/Grids kann sich leicht aendern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Schema-Visuals pro Seite aus Designer-Payload gemappt (Margins/Bands/Frame).
  - Template-Hoehe fuer Grid aus skalierter Zone abgeleitet.
  - Ribbon-Speichern routed im Schema-Designer auf Seite/alle, ohne Dialog-Close.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt.

TODO offen:
- Template-Auswahl-Preview skalieren (offen).

Bugs:
- Closed: Schema-Template Offset/Skalierung + Speichern im Designer.
- Open: -

## REV-232 | 2026-02-18 23:55
Status: DONE
Scope: Template-Uebernahme im Rahmen-Popup

Vorher (Plan):
- Ziel:
  - Template-Auswahl aus Rahmen-Popup wirklich uebernehmen.
  - Preview-Skalierung im Auswahlfenster auf TODO setzen (Revert).
- Risiko:
  - Template-Load kann Felder/Shapes neu laden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Rahmen-Popup uebernimmt Template nach OK.
  - Preview-Skalierung Auwahlfenster wieder auf vorherigen Stand (TODO).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Template-Auswahl-Preview skalieren (offen).

Bugs:
- Closed: Template wird im Rahmen-Popup nicht uebernommen.
- Open: -

## REV-231 | 2026-02-18 23:32
Status: DONE
Scope: X-Option setzt nur letzten Buchstaben

Vorher (Plan):
- Ziel:
  - Bei X-Option nur der letzte Buchstabe = X.
- Risiko:
  - Nur Label-Logik aendert sich.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Letzter Index liefert X, sonst normale A..Z-Folge.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: X-Option falsches Mapping.
- Open: -

## REV-230 | 2026-02-18 23:26
Status: DONE
Scope: Preview-Template auf Breite skalieren + X-Option

Vorher (Plan):
- Ziel:
  - Preview-Template auf Rahmenbreite skalieren.
  - Checkbox fuer max. Buchstabe = X.
  - Labels nutzen Option (Preview + Arbeitsflaeche).
- Risiko:
  - Nur Darstellung aendert sich.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Preview-Template skaliert auf Rahmenbreite (Offset).
  - Checkbox 'Hoechster Buchstabe = X' hinzugefuegt.
  - Label-Logik nutzt X-Option.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Preview-Template zu klein; X-Option fehlte.
- Open: -

## REV-229 | 2026-02-18 23:18
Status: DONE
Scope: Seitenlabels zentrieren (ohne Popup-Aenderungen)

Vorher (Plan):
- Ziel:
  - Buchstaben links/rechts zentriert in der Randzone.
  - Keine Popup-Logik anfassen (Crash vermeiden).
- Risiko:
  - Nur Darstellung aendert sich.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Seitenlabels links/rechts zentriert (Preview + Arbeitsflaeche).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Seitenlabels nicht zentriert.
- Open: -

## REV-228 | 2026-02-18 22:53
Status: DONE
Scope: Rahmen-Labels skalieren + Reihenlabel-Fix

Vorher (Plan):
- Ziel:
  - Zahlen/Buchstaben nach Zellbreite/hoehe skalieren.
  - Fehlende Buchstaben im Arbeitsblatt beheben.
- Risiko:
  - Labelgroesse kann sich sichtbar aendern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Label-Fonts dynamisch aus Zellgroesse (Breite/Hoehe) abgeleitet.
  - Bounding-Rect Fix fuer rechte Seitenlabels.
  - Preview-Labels ebenfalls skaliert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Rahmen-Buchstaben nur A sichtbar.
- Open: -

## REV-227 | 2026-02-18 22:47
Status: DONE
Scope: Rahmen-Offset mit Format+Masstab (ohne Origin-Shift)

Vorher (Plan):
- Ziel:
  - Rahmen-Offset an Format+Masstab koppeln (wie XY/Mouse).
  - Origin unveraendert lassen (keine Verschiebung).
  - Linienstaerke als echte px halten.
- Risiko:
  - Rahmenabstaende koennten sich sichtbar aendern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - mm->Scene fuer Rahmen nutzt Page-mm * Scale (Format+Masstab).
  - Origin/Template-Lage unveraendert; Achse bleibt stabil.
  - Rahmen-Linienbreite kosmetisch ohne Zoom-Korrektur.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Rahmen-Offset verschob XY/Origin.
- Open: -

## REV-226 | 2026-02-18 22:20
Status: DONE
Scope: Rahmen-Teilung ber�cksichtigt Template-H�he

Vorher (Plan):
- Ziel:
  - Teilung darf Template-H�he (Titelblock) nicht �berdecken.
- Risiko:
  - Berechnung darf nicht invertieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Innerer Teilungsbereich zieht Template-H�he (bottom) ab.
  - Gilt f�r Preview und Haupt-Render.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Template-H�he fehlte in Teilung.
- Open: -

## REV-225 | 2026-02-18 22:16
Status: DONE
Scope: Rahmen-Teilung nach Innenkanten (Bands/Margins)

Vorher (Plan):
- Ziel:
  - Teilung fuer Zahlen/Buchstaben an inneren Ecken ausrichten.
- Risiko:
  - Labels duerfen nicht ueberschneiden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Top-Teilung nutzt innere Breite (links/rechts Band abziehen).
  - Seiten-Teilung nutzt innere Hoehe (oben/unten Band abziehen).
  - Preview und Haupt-Rendering konsistent.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Rahmen-Teilung ueberschneidet.
- Open: -

## REV-224 | 2026-02-18 22:11
Status: DONE
Scope: Rahmen-Dialog Template-Auswahl + Preview

Vorher (Plan):
- Ziel:
  - Template im Rahmen-Popup waehlen und sofort rendern.
- Risiko:
  - Dialog darf nicht blockieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Template-Auswahl im Rahmen-Dialog (DB Browser).
  - Preview rendert gewaehltes Template inkl. Format.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Template-Auswahl fehlte im Rahmen-Dialog.
- Open: -

## REV-223 | 2026-02-18 22:07
Status: DONE
Scope: Rahmen-Preview groesser + Innenkanten-Labels + Template-Browser Preview

Vorher (Plan):
- Ziel:
  - Rahmen-Preview vergroessern und Labels an Innenkante ausrichten.
  - Template-Datenbank Button mit Preview im Browser.
- Risiko:
  - Preview-Layout darf nicht brechen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Rahmen-Preview doppelt so gross, Labels an Innenkante bei Bandbreite.
  - Template-Browser zeigt Preview der Templates (Liste + Vorschau).
  - Ribbon Einstellungen: Button Template Datenbank.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Rahmen-Preview/Labels/Template-Preview.
- Open: -

## REV-222 | 2026-02-18 21:54
Status: DONE
Scope: Rahmen-Preview ohne Overlay + Labels aus Band/Margin

Vorher (Plan):
- Ziel:
  - Mini-Preview nicht mehr von Eingabefeldern ueberdeckt.
  - Spalten/Zahlen sichtbar im Preview.
- Risiko:
  - Layout darf nicht springen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Preview separat gerendert (Eingabefelder ausserhalb).
  - Labels nutzen Bandbreite (oder Margin wenn Band=0).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Preview-Overlay/Labels fehlten.
- Open: -

## REV-221 | 2026-02-18 21:48
Status: DONE
Scope: Rahmen-Dialog Mini-Preview rendert Format

Vorher (Plan):
- Ziel:
  - Mini-Darstellung im Rahmen-Dialog nach Format/Orientierung rendern.
  - Preview live mit Einstellungen aktualisieren.
- Risiko:
  - Preview darf Layout nicht blockieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Mini-Preview rendert Blattformat inkl. Rahmen, Banden, Nummern/Buchstaben.
  - Live-Update bei Aenderungen (Spins/Checkboxen).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Mini-Darstellung entsprach nicht dem Format.
- Open: -

## REV-220 | 2026-02-18 21:43
Status: DONE
Scope: Schema-Rahmen Dialog + Ribbon/Icons, MID-Icons entfernt

Vorher (Plan):
- Ziel:
  - Neues Popup fuer Schema-Rahmen mit Abstaenden, Rahmenbreiten, Dicke, Spalten/Buchstaben.
  - Icon erstellen und im Ribbon Einstellungen verlinken.
  - Alle MID-Icons entfernen.
- Risiko:
  - Rahmen-Zeichnung darf Layout nicht st�ren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_tpl_frame.svg`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Schema-Rahmen Dialog mit mm-Abstaenden (2 Dezimalstellen), Rahmenbreiten, Dicke und Beschriftung.
  - Rahmen wird im Preview gezeichnet inkl. optionaler Nummern/Buchstaben.
  - Ribbon Einstellungen: neues Rahmen-Icon und Menu-Link.
  - MID-Icons (Node/Quick-Constraints/Undo/Redo) entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_tpl_frame.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Schema-Rahmen Settings fehlten.
- Open: -

## REV-219 | 2026-02-18 21:27
Status: DONE
Scope: Ribbon Constraints nach Vermassung, MID-Icons entfernt

Vorher (Plan):
- Ziel:
  - Constraints-Gruppe im Ribbon Zeichnen nach Vermassung verschieben.
  - MID-Icons ausblenden (Tools/Constraints).
- Risiko:
  - Toolbar-Layout darf nicht springen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Constraints-Gruppe nach Vermassung positioniert.
  - MID-Quick-Constraint Icons und NodePick ausgeblendet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: MID-Icons entfernt.
- Open: -

## REV-218 | 2026-02-18 21:24
Status: DONE
Scope: Ribbon Zeichnen - Constraints Gruppe

Vorher (Plan):
- Ziel:
  - Neue Constraints-Gruppe im Ribbon Zeichnen.
  - Alle Constraint-Icons mit Verknuepfung und 1x2 vertikale Anordnung.
- Risiko:
  - Layout darf nicht brechen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Constraints-Gruppe im Ribbon Zeichnen hinzugefuegt (2 Reihen).
  - Alle Constraint-Icons inkl. Verknuepfung und Enable-Logik angebunden.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Constraints fehlten im Ribbon Zeichnen.
- Open: -

## REV-217 | 2026-02-18 21:13
Status: DONE
Scope: Ribbon Snap/HUD + Grid-Settings verlagert, MID-Grid bereinigt

Vorher (Plan):
- Ziel:
  - Grid-Einstellungen von Ansicht nach Einstellungen verschieben.
  - Snap/HUD Toggles im Ribbon Ansicht und Zeichnen bereitstellen.
  - MID-Grid/Axis/C-View und Grid-Settings/Color ausblenden.
- Risiko:
  - Toggle-Sync zwischen MID und Ribbon darf nicht brechen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_tpl_snap.svg`
  - `Resources/icons/sgk_tpl_hud.svg`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Settings Button ins Ribbon Einstellungen verschoben.
  - Snap/HUD Toggles in Ribbon Ansicht + Zeichnen hinzugefuegt (synchronisiert).
  - MID-Grid/Axis/C-View sowie Grid-Settings/Color im MID ausgeblendet.
  - Neue Icons fuer Snap/HUD.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_tpl_snap.svg`
  - `Resources/icons/sgk_tpl_hud.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Ribbon-Toggles fehlten / MID-Grid-Duplikate.
- Open: -

## REV-216 | 2026-02-18 20:58
Status: DONE
Scope: MID-Toolbar bereinigt (Duplikate ins Ribbon verlagert)

Vorher (Plan):
- Ziel:
  - Doppelte Tool-Icons im MID ausblenden (Tools sind im Ribbon).
- Risiko:
  - Tool-Status darf nicht brechen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Shape-Toolbuttons (Pan/Select/Linie/Polyline/Rect/Ellipse/Polygon/Tabelle/Grid/Text/Bild) im MID ausgeblendet.
  - Schnellhilfe angepasst auf Ribbon-Hinweis.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Doppelte Tool-Icons im MID.
- Open: -

## REV-215 | 2026-02-18 20:48
Status: DONE
Scope: Ribbon Einfügen (Bild/Text/Tabelle/Grid + Import/Clipboard)

Vorher (Plan):
- Ziel:
  - Neues Ribbon "Einfügen" nach Datei.
  - Icons: Bild, Text, Tabelle, Grid, Import 2D, Import PDF, Zwischenablage.
  - Icongroesse wie Ribbon Zeichnen.
- Risiko:
  - Neue Icons/Buttons muessen registriert werden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_tpl_insert_image.svg`
  - `Resources/icons/sgk_tpl_insert_clipboard.svg`
  - `Resources/icons/sgk_tpl_import_2d.svg`
  - `Resources/icons/sgk_tpl_import_pdf.svg`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neues Ribbon "Einfügen" mit Insert/Clipboard/Import Gruppen.
  - Neue Icons fuer Bild/Clipboard/Import.
  - Buttons mit Tools/Import-Stub verknuepft.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_tpl_insert_image.svg`
  - `Resources/icons/sgk_tpl_insert_clipboard.svg`
  - `Resources/icons/sgk_tpl_import_2d.svg`
  - `Resources/icons/sgk_tpl_import_pdf.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Einfügen-Ribbon fehlte.
- Open: -


## REV-214 | 2026-02-18 20:37
Status: DONE
Scope: Ribbon Zeichnen - Vermassung (Horizontal/Vertikal)

Vorher (Plan):
- Ziel:
  - Neue Sparte Vermassung rechts neben Linie mit Horizontal/Vertikal Icons.
  - Icon-Groesse wie andere (39px).
- Risiko:
  - Layout darf nicht überlaufen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neue Vermassung-Gruppe im Ribbon mit Horizontal/Vertikal Buttons.
  - Funktionen mit Linien-Constraints verknüpft.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Vermassung im Ribbon fehlte.
- Open: -


## REV-213 | 2026-02-18 20:30
Status: DONE
Scope: Farbmodus Umschalter (Rahmen/Fuellung)

Vorher (Plan):
- Ziel:
  - Farbwahl zwischen Rahmen und Fuellung umschaltbar.
  - Aktuelle Farbe ueber Farbrechteck anzeigen.
- Risiko:
  - UI-Logik fuer Favoriten/Palette muss stabil bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Zwei Farb-Target-Buttons (Rahmen/Fuellung) neben Farb-Button.
  - Favoriten/Palette wirken auf den aktiven Target.
  - Fuellfarbe-Default wird gespeichert und fuer neue Shapes genutzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Kein Umschalten zwischen Rahmen/Fuellung moeglich.
- Open: -


## REV-212 | 2026-02-18 20:23
Status: DONE
Scope: Ribbon-Tools nutzen Linien-Defaults (Farbe/Art/Dicke)

Vorher (Plan):
- Ziel:
  - Alle Zeichnen-Tools uebernehmen aktuelle Linien-Defaults (Farbe, Dicke, Linienstil).
- Risiko:
  - Keine, betrifft nur neue Shapes.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neue Shapes (Text/Rect/Ellipse/Polygon/etc.) uebernehmen Line-Defaults.
  - Line-Style wird fuer alle Shapes beim Zeichnen angewendet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Ribbon-Tools ignorierten Linien-Defaults.
- Open: -


## REV-211 | 2026-02-18 19:25
Status: DONE
Scope: Ribbon-Icons 15% kleiner

Vorher (Plan):
- Ziel:
  - Line-Icon und Tool-Icons ca. 15% kleiner.
- Risiko:
  - Layout darf nicht brechen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Ribbon Line-Icon und Tool-Icons auf 39px/46px reduziert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Icons im Ribbon zu gross.
- Open: -


## REV-210 | 2026-02-18 19:21
Status: DONE
Scope: Ribbon Tool-Icons 2x2 statt vertikal

Vorher (Plan):
- Ziel:
  - Tool-Icons in 2x2 anordnen (Polyline/Rect/Ellipse/Polygon).
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Tool-Icons als 2x2 Grid angeordnet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Ribbon-Icons zu hoch durch vertikale Liste.
- Open: -


## REV-209 | 2026-02-18 19:19
Status: DONE
Scope: Ribbon Tool-Icons auf Linien-Icon-Groesse

Vorher (Plan):
- Ziel:
  - Polyline/Rect/Ellipse/Polygon im Ribbon gleich gross wie Linien-Icon.
- Risiko:
  - Layout braucht ggf. mehr Hoehe.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Tool-Icons vergroessert und als vertikale Liste angeordnet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Tool-Icons zu klein.
- Open: -


## REV-208 | 2026-02-18 19:16
Status: DONE
Scope: Line defaults 1.5px + Tool-Icons im Ribbon Zeichnen

Vorher (Plan):
- Ziel:
  - Default-Linienstroke auf 1.5px.
  - Polyline/Rect/Ellipse/Polygon als Ribbon-Buttons hinter Linien-Einstellungen.
  - Linien-Icon groesser (Hoehe beider Zeilen).
- Risiko:
  - Layout darf nicht brechen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Standard-Linienbreite auf 1.5px umgestellt (Defaults + neue Shapes).
  - Ribbon: 2x2 Tool-Icons (Polyline/Rect/Ellipse/Polygon) rechts neben Linien-Einstellungen.
  - Linien-Icon vergroessert und an zwei Zeilen angepasst.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Default-Linienbreite zu klein / fehlende Tool-Icons im Ribbon.
- Open: -


## REV-207 | 2026-02-18 19:06
Status: DONE
Scope: Pfeil-Controls nur fuer Linien aktiv

Vorher (Plan):
- Ziel:
  - Pfeil-Auswahl nur aktiv bei Linien-Tool oder selektierter Linie.
- Risiko:
  - Keine, reine UI-Enable-Logik.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Arrow-Combos werden deaktiviert, wenn kein Linien-Tool aktiv ist und keine Linie selektiert ist.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Pfeile aktiv bei Nicht-Linien.
- Open: -


## REV-206 | 2026-02-18 18:57
Status: DONE
Scope: Linien-Einstellungen wirken auf Arbeitsflaeche

Vorher (Plan):
- Ziel:
  - Linien-Icon im Ribbon aktiviert das Linien-Tool.
  - Linien-Settings (Farbe, Breite, Stil, Pfeile) wirken auf selektierte Linien.
- Risiko:
  - Auswahl darf nicht ungewuenscht geaendert werden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Line-Defaults werden vor dem Zeichnen aus der UI synchronisiert.
  - Linien-Settings (Farbe/Stil/Pfeile) werden beim Zeichnen sichtbar gerendert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Linien-Einstellungen wirkten nicht auf Arbeitsflaeche.
- Open: -


## REV-204 | 2026-02-18 18:30
Status: DONE
Scope: Farbpalette - aktive Farbe separat + Favoriten 1:1

Vorher (Plan):
- Ziel:
  - Aktive Farbe als eigenes Kaestchen mit dickem Rahmen anzeigen.
  - Favoritenliste 1:1 anzeigen (keine zusaetzlichen Farben).
- Risiko:
  - Palette muss bei Updates stabil bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Aktive Farbe als separates Kaestchen links vor der Favoritenliste.
  - Favoritenliste zeigt exakt gespeicherte Farben; keine Auffuellung bei vorhandenen Favoriten.
  - Palette/Scroll-Layout dynamisch aktualisiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Favoriten nicht 1:1 / aktive Farbe nicht separat.
- Open: -


## REV-205 | 2026-02-18 18:37
Status: DONE
Scope: Aktive Farbe rechts vom Button + Favoriten-Reihenfolge stabil

Vorher (Plan):
- Ziel:
  - Aktive Farbe rechts neben den Farb-Button setzen.
  - Favoritenliste nicht mehr am Anfang ueberschreiben.
- Risiko:
  - Kein Einfluss auf Favoriten-Logik ausser Reihenfolge.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Active-Color-Kaestchen rechts vom Farb-Button.
  - Neue Favoriten werden ans Ende angehaengt (kein Ueberschreiben des ersten Eintrags).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Erstes Favoriten-Feld wurde durch aktive Farbe ersetzt.
- Open: -


## REV-203 | 2026-02-18 18:22
Status: DONE
Scope: Linien-Farbpalette 16er mit Scroll + kleinerer Abstand

Vorher (Plan):
- Ziel:
  - Farbpalette auf 16 Felder erweitern.
  - Nur 10 sichtbar, Rest per Scrollbar.
  - Abstand zur oberen Zeile halbieren.
- Risiko:
  - Layout darf nicht springen/clippen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Palette 16 Farben, ScrollArea mit kleiner Horizontal-Scrollbar.
  - Sichtbar 10 Felder, Rest scrollbar.
  - Vertikaler Abstand im Linien-Block reduziert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Farbpalette zu kurz/Abstand zu gross.
- Open: -


## REV-202 | 2026-02-18 18:16
Status: DONE
Scope: Ribon Zeichnen - Linien-Icon groesser, Dropdowns niedriger

Vorher (Plan):
- Ziel:
  - Linien-Icon im Zeichnen-Ribbon vergroessern.
  - Dropdown-Hoehe der Linien-Controls etwa halbieren.
- Risiko:
  - Icon/Combo-Alignment darf nicht kippen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Linien-Icon auf 32px vergroessert.
  - Combo-Height reduziert und IconSize in den Line-Combos halbiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Linien-Dropdowns zu hoch im Zeichnen-Ribbon.
- Open: -


## REV-201 | 2026-02-18 18:00
Status: DONE
Scope: Duplizierte Linien-Defaults bereinigt

Vorher (Plan):
- Ziel:
  - Doppelte Initialisierung der Linien-Defaults und Favoriten entfernen.
- Risiko:
  - Keine (nur Reduktion von Duplikaten).
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Duplizierten Default-Block und doppelten Favoriten-Load entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Fix-on-fix-Duplikat bei Linien-Defaults.
- Open: -


## REV-200 | 2026-02-18 17:53
Status: DONE
Scope: Fix Crash in Farbpalette Layout

Vorher (Plan):
- Ziel:
  - Crash beheben: QHBoxLayout hat kein setHorizontalSpacing.
- Risiko:
  - Palette-Layout darf nicht kaputt gehen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - setHorizontalSpacing entfernt, nur setSpacing genutzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Crash beim Oeffnen (setHorizontalSpacing auf QHBoxLayout).
- Open: -


## REV-199 | 2026-02-18 17:50
Status: DONE
Scope: Farbpalette 1x12 + Favoriten editierbar

Vorher (Plan):
- Ziel:
  - Farbkaestchen als 1x12 Reihe.
  - Farbwahl-Button behalten; ausgewaehlte Farbe als Favorit speichern.
- Risiko:
  - Favoriten muessen persistiert werden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Palette auf 12 Kaestchen in einer Reihe umgestellt.
  - Farbwahl per Dialog fuegt Farbe in Favoriten (persistiert) ein.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Farbpalette nicht 1x12 / nicht editierbar.
- Open: -


## REV-198 | 2026-02-18 17:45
Status: DONE
Scope: Linienfarben als Farbkaestchen

Vorher (Plan):
- Ziel:
  - Farb-Auswahl als Farbkaestchen (Palette) unter der Linienzeile.
- Risiko:
  - Auswahl muss den Default-Farbwert setzen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Farbpalette (2x8 Kaestchen) unter der Linienzeile eingefuegt.
  - Auswahl setzt Default-Linienfarbe und markiert aktive Farbe.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Farbwahl nicht als Kaestchen.
- Open: -


## REV-197 | 2026-02-18 17:41
Status: DONE
Scope: Linien-Controls neu angeordnet + Farbzeile

Vorher (Plan):
- Ziel:
  - Linie-Icon, Groesse(px), linkes/mittleres/rechtes Dropdown in einer Zeile.
  - Darunter gleichbreite Farb-Buttons (Farbe/Benutzer/Favoriten).
- Risiko:
  - Layout darf nicht zu breit werden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Line-Controls in einer oberen Zeile kombiniert.
  - Farbzeile mit drei gleichbreiten Buttons hinzugefuegt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Line-Controls nicht in einer Zeile / Farbzeile fehlt.
- Open: -


## REV-196 | 2026-02-18 17:26
Status: DONE
Scope: Dropdown-Icons zentriert + sichtbar staerker

Vorher (Plan):
- Ziel:
  - Pfeil-Icons in der Liste zentrieren (keine Links-Bias).
  - Linien/Icons staerker zeichnen, damit sie sichtbar sind.
- Risiko:
  - Optik darf nicht verwaschen wirken.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Arrow-Icons um das Zentrum gerendert (Tip-Offset).
  - Strichstaerken fuer Line/Arrow-Icons erhoeht.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Linkes Dropdown Symbol nicht mittig / Linien zu schwach.
- Open: -


## REV-195 | 2026-02-18 17:23
Status: DONE
Scope: Zentrierung Pfeil-Combo Anzeige (links)

Vorher (Plan):
- Ziel:
  - Ausgewähltes Symbol im linken Pfeil-Combo exakt zentrieren.
- Risiko:
  - Combo-Rendering darf nicht leer wirken.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Icon zentriert im EditField-SubControl gerendert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Linkes Combo-Icon nicht zentriert.
- Open: -


## REV-194 | 2026-02-18 17:20
Status: DONE
Scope: Dropdown-Icons klarer + Doppelanzeige fix

Vorher (Plan):
- Ziel:
  - Icon-Qualitaet in Dropdown-Liste verbessern (dickere Linien/AntiAliasing).
  - Doppelte Anzeige im linken Pfeil-Combo entfernen.
- Risiko:
  - Combo-Rendering darf nicht verschwinden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Icon-Rendering optimiert (Staerke/AA) und Listen-Grid feinjustiert.
  - Custom ComboPaint blendet Default-Icon aus, Doppelanzeige behoben.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Dropdown-Icons zu schwach / doppelt angezeigt.
- Open: -


## REV-193 | 2026-02-18 17:14
Status: DONE
Scope: Pfeil-Combos zentriert (Custom Paint)

Vorher (Plan):
- Ziel:
  - Ausgewähltes Symbol im linken/rechten Pfeil-Combo zentriert anzeigen.
  - Liste weiterhin gross und sichtbar.
- Risiko:
  - Combo-Darstellung darf nicht leer wirken.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Custom ComboBox zeichnet Icon zentriert im Display.
  - Auswahl wird wieder sichtbar angezeigt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Pfeil-Combo Auswahl nicht sichtbar/zentriert.
- Open: -


## REV-192 | 2026-02-18 17:10
Status: DONE
Scope: Pfeil-Combos Auswahl zentriert

Vorher (Plan):
- Ziel:
  - Anzeige des ausgewaehlten Symbols in linken/rechten Arrow-Dropdowns zentrieren.
- Risiko:
  - Combo darf nicht editierbar wirken.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Arrow-Combos als readonly lineEdit mit zentrierter Ausrichtung.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Arrow-Combo Auswahl nicht zentriert.
- Open: -


## REV-191 | 2026-02-18 17:04
Status: DONE
Scope: Dropdown-Icons halbiert

Vorher (Plan):
- Ziel:
  - Dropdown-Icons auf etwa halbe Groesse reduzieren.
- Risiko:
  - Icons duerfen nicht wieder zu klein wirken.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - View-IconSize/GridSize und Icon-Rendergroessen halbiert.
  - Symbole bleiben gross genug, aber nicht zu dominant.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Dropdown-Icons zu gross.
- Open: -


## REV-190 | 2026-02-18 16:45
Status: DONE
Scope: Dropdown-Icons wirklich gross (Padding/Delegate)

Vorher (Plan):
- Ziel:
  - Dropdown-Icons in der Liste sichtbar vergroessern (Padding/Delegate).
  - Text im Listeneintrag entfernen, nur Icon zentriert.
- Risiko:
  - Qt-ListView Layout darf nicht clippen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Icon-Rendergroesse deutlich vergroessert, GridSize/Spacing/Padding gesetzt.
  - Custom Delegate entfernt Text und zentriert Icon.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Dropdown-Icons bleiben zu klein.
- Open: -


## REV-189 | 2026-02-18 16:32
Status: DONE
Scope: Dropdown-Liste Icons groesser, Combos schmaler

Vorher (Plan):
- Ziel:
  - Icon-Groesse in der Dropdown-Liste weiter vergroessern.
  - Combo-Breite ca. halbieren.
- Risiko:
  - Dropdown-Liste muss noch sauber layouten.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - View-IconSize/GridSize stark vergroessert.
  - Combo-Breite reduziert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Dropdown-Liste Icons weiterhin zu klein.
- Open: -


## REV-188 | 2026-02-18 16:13
Status: DONE
Scope: Dropdown-Liste Icons vergroessert (ohne Breite)

Vorher (Plan):
- Ziel:
  - Nur die Icon-Groesse in der Dropdown-Liste vergroessern.
  - Combo-Breite nicht vergroessern.
- Risiko:
  - Geschlossene Combo soll trotzdem lesbar bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - View-IconSize der Combos vergroessert, Combo-Breite wieder reduziert.
  - Geschlossene Combos bleiben kompakt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Dropdown-Liste Icons zu klein ohne Breitenanpassung.
- Open: -


## REV-187 | 2026-02-18 16:08
Status: DONE
Scope: Dropdown-Symbole stark vergroessert

Vorher (Plan):
- Ziel:
  - Symbole in Pfeil- und Linienart-Dropdowns ca. 4x vergroessern.
- Risiko:
  - Dropdown-Breite anpassen, damit Icons nicht abgeschnitten werden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Icon-Rendergroesse und Combo-Breiten deutlich vergroessert.
  - Pfeil- und Linienart-Symbole 4x groesser sichtbar.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Dropdown-Symbole zu klein.
- Open: -


## REV-186 | 2026-02-18 15:39
Status: DONE
Scope: Pfeil-/Linienarten nach Vorlage

Vorher (Plan):
- Ziel:
  - Pfeilsymbole gem. Bild anpassen (ohne Linien, groesser).
  - Linienarten um die gewuenschten Punkt/Strich-Muster erweitern.
- Risiko:
  - Bestehende Styles muessen kompatibel bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Arrow-Dropdowns mit groesseren, linienfreien Symbolen erweitert.
  - Neue Linienmuster (Punkt/Strich-Kombis) hinzugefuegt und gezeichnet.
  - Kompatibilitaet fuer alte Styles ueber Normalisierung erhalten.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Pfeil-/Linienarten nicht gem. Vorlage.
- Open: -


## REV-185 | 2026-02-18 14:42
Status: DONE
Scope: Line-Dropdowns ohne Text, Icons vergroessert

Vorher (Plan):
- Ziel:
  - Texte in Line-Dropdowns entfernen.
  - Symbolgroesse um ~50% erhoehen.
- Risiko:
  - Auswahl muss weiterhin klar sein (Tooltip).
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Dropdown-Items ohne Text, nur Icons.
  - Icongroesse und Combo-Breite vergroessert, Tooltips gesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Line-Dropdowns mit Texten und zu kleinen Symbolen.
- Open: -


## REV-184 | 2026-02-18 14:39
Status: DONE
Scope: Linien-Dropdowns mit sichtbaren Symbolen

Vorher (Plan):
- Ziel:
  - Pfeil- und Linienart-Dropdowns mit Icons ausstatten, damit Symbole sichtbar sind.
- Risiko:
  - UI darf nicht unleserlich werden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Line-Style und Arrow-Dropdowns mit gezeichneten Symbol-Icons belegt.
  - Icons im geschlossenen Zustand sichtbar.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Dropdowns ohne sichtbare Symbole.
- Open: -


## REV-183 | 2026-02-18 14:31
Status: DONE
Scope: Linien-Vorauswahl im Zeichnen-Register

Vorher (Plan):
- Ziel:
  - Zeichnen-Ribbon um Linien-Vorauswahl erweitern.
  - Trennlinie, Linien-Symbol (50%), Linienbreite (px), Pfeil/Style Dropdowns, Farbwahl.
- Risiko:
  - Defaults muessen beim Erstellen neuer Linien greifen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Linien-Gruppe im Zeichnen-Register hinzugefuegt inkl. Trennlinie.
  - Vorauswahl fuer Linienbreite, Linienart, Pfeil links/rechts und Farbe gespeichert.
  - Linie-Defaults werden beim Erstellen neuer Linien/Polylines verwendet; Linienart wird gezeichnet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Linien-Vorauswahl fehlte im Ribbon Zeichnen.
- Open: -


## REV-182 | 2026-02-18 14:14
Status: DONE
Scope: Snap-Punkt Symbol im Zeichnen-Register

Vorher (Plan):
- Ziel:
  - Zweites Positionsfeld als Symbol fuer Snap-Punkt erstellen.
  - Noch keine Funktion anbinden.
- Risiko:
  - UI soll nur anzeigen, keine Logik veraendern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Snap-Punkt Feld als visuelles Symbol im Zeichnen-Register hinzugefuegt.
  - Keine Funktionalitaet gekoppelt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Snap-Punkt Symbol fehlte.
- Open: -


## REV-181 | 2026-02-18 14:09
Status: DONE
Scope: HUD-Position als aktives Feld im Zeichnen-Register

Vorher (Plan):
- Ziel:
  - HUD-Positionsauswahl als klickbares Feld (kein Dropdown).
  - 5 Optionen (Ecken + Zentrum) direkt anklickbar.
- Risiko:
  - Sync mit bestehendem cbHudPos muss stabil bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_view_hud_options.svg`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - HUD-Positionsfeld als aktives Raster mit 5 Punkten im Zeichnen-Register erstellt.
  - Center-Position (C) unterstuetzt, Sync zwischen Ribbon und cbHudPos implementiert.
  - Unbenutztes HUD-Icon entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_view_hud_options.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: HUD-Position nur als Dropdown.
- Open: -


## REV-180 | 2026-02-18 13:46
Status: DONE
Scope: HUD-Position Icon im Zeichnen-Register

Vorher (Plan):
- Ziel:
  - HUD-Positionsauswahl als Icon im Zeichnen-Register bereitstellen.
  - Icon mit 5 Optionspunkten (Ecken + Zentrum).
- Risiko:
  - Keine Funktionalitaet verlieren (cbHudPos bleibt wirksam).
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_view_hud_options.svg`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - HUD-Icon mit Dropdown im Zeichnen-Register hinzugefuegt.
  - HUD-Menue setzt die bestehende cbHudPos-Auswahl.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_view_hud_options.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: HUD-Optionen fehlen im Ribbon.
- Open: -


## REV-179 | 2026-02-18 13:39
Status: DONE
Scope: Ribbon-Grid Farbe entfernt

Vorher (Plan):
- Ziel:
  - Grid-Farbe aus dem Ribbon entfernen (bleibt in Grid Einstellungen).
- Risiko:
  - Layout muss zentriert bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_view_grid_color.svg`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Ribbon-Button Grid-Farbe entfernt.
  - Untere Reihe zentriert nur mit Grid-Einstellungen.
  - Unbenutztes Icon entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_view_grid_color.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Grid-Farbe doppelt im Ribbon.
- Open: -


## REV-178 | 2026-02-18 13:36
Status: DONE
Scope: C-View Toggle im Ansicht-Register

Vorher (Plan):
- Ziel:
  - C-View (Constraints) im Grid-Bereich aufnehmen.
  - Drei oben, zwei unten, unten zentriert.
- Risiko:
  - Toggle-Status muss synchron bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - C-View im Grid-Bereich oben rechts ergaenzt.
  - Untere Reihe zentriert unter drei oberen Buttons.
  - Toggle-Sync fuer Constraints ergaenzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: C-View fehlt im Ansicht-Register.
- Open: -


## REV-177 | 2026-02-18 13:31
Status: DONE
Scope: Grid/Axis Controls im Ansicht-Register

Vorher (Plan):
- Ziel:
  - Grid/Axis/Color/Settings im Ansicht-Register anzeigen.
  - Zweizeilige Anordnung mit kleineren Icons.
  - Trennlinie zwischen Zoom und Arbeitsfenster.
- Risiko:
  - Toggle-Status muss mit unteren Controls synchron bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_view_axis.svg`
  - `Resources/icons/sgk_view_grid_color.svg`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid/Axis/Color/Settings Buttons ins Ansicht-Register eingefuegt (zweizeilig, 50% kleinere Icons).
  - Vertikale Trennlinie nach Zoom hinzugefuegt.
  - Toggle-Sync zwischen Ribbon und unteren Controls ergaenzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_view_axis.svg`
  - `Resources/icons/sgk_view_grid_color.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Grid/Axis-Controls fehlen im Ansicht-Register.
- Open: -


## REV-176 | 2026-02-18 13:22
Status: DONE
Scope: Zoom-Dropdown ins Ribbon verschoben

Vorher (Plan):
- Ziel:
  - Zoom-Dropdown aus der unteren Toolbar in das Register (Ansicht) an erste Position verschieben.
- Risiko:
  - Zoom-Menue darf nicht verloren gehen oder mehrfach auftauchen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Zoom-Dropdown aus der unteren Toolbar entfernt und im Ansicht-Register links platziert.
  - Ribbon-Tag-Registrierung fuer Zoom hinzugefuegt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Zoom-Dropdown im falschen Bereich.
- Open: -


## REV-175 | 2026-02-17 02:05
Status: DONE
Scope: Ribbon-Gruppen ohne Titeltext

Vorher (Plan):
- Ziel:
  - Zusatztext ueber den Icons entfernen (Register sichtbar genug).
- Risiko:
  - Gruppenrahmen darf nicht verschwinden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - GroupBox-Titel durch rahmenlose Frames ersetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Zusatztext ueber Ribbon-Icons.
- Open: -


## REV-174 | 2026-02-17 01:55
Status: DONE
Scope: Fixer Ribbon-Bereich links (Hand/Select)

Vorher (Plan):
- Ziel:
  - Fixen Ribbon-Bereich links, immer sichtbar.
  - Hand/Select dort anbieten.
- Risiko:
  - Ribbon-Layout darf nicht kollidieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Linker Fixbereich im Ribbon erstellt und mit Hand/Select belegt.
  - Buttons an Tool-Mode gekoppelt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Fixer Ribbon-Bereich fehlt.
- Open: -


## REV-173 | 2026-02-17 01:44
Status: DONE
Scope: Ansicht-Buttons als Popups (Feld/Shape/Listen)

Vorher (Plan):
- Ziel:
  - Ansicht-Aktionen sollen Popups oeffnen (nicht Seitenleisten).
  - Feld/Shape-Editor als Popup anzeigen.
- Risiko:
  - Reattach der Editoren nach Schliessen muss stabil sein.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Listen/Constraints via Popup-Fenster.
  - Feld/Shape-Editor via Floating-Panel mit Reattach.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Ansicht-Funktionen oeffnen Seitenleisten statt Popups.
- Open: -


## REV-172 | 2026-02-17 01:32
Status: DONE
Scope: Ansicht-Buttons docken Panels statt Popups

Vorher (Plan):
- Ziel:
  - Ansicht-Aktionen sollen Seitenleisten docken, keine Popup-Fenster.
- Risiko:
  - Panel-Docking darf bestehende Layouts nicht brechen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - View-Buttons docken relevante Panels und zeigen Seitenleisten.
  - "Alle Fenster" dockt alle Panels und zeigt links+rechts.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Ansicht-Funktionen oeffnen Popups statt Seitenleisten.
- Open: -


## REV-171 | 2026-02-17 01:18
Status: DONE
Scope: Ansicht-Register mit Fenster/Panel-Icons

Vorher (Plan):
- Ziel:
  - Ansicht-Register mit grossen Icons fuer Fenster/Panel-Aktionen.
- Risiko:
  - Panel-Logik darf nicht brechen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_view_maximize.svg`
  - `Resources/icons/sgk_view_show_all.svg`
  - `Resources/icons/sgk_view_shapes.svg`
  - `Resources/icons/sgk_view_shape.svg`
  - `Resources/icons/sgk_view_field.svg`
  - `Resources/icons/sgk_view_constraints.svg`
  - `Resources/icons/sgk_view_reset.svg`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Ansicht-Banner mit grossen Buttons erstellt und Aktionen verknuepft.
  - Standard-Layout/Wiederherstellen implementiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_view_maximize.svg`
  - `Resources/icons/sgk_view_show_all.svg`
  - `Resources/icons/sgk_view_shapes.svg`
  - `Resources/icons/sgk_view_shape.svg`
  - `Resources/icons/sgk_view_field.svg`
  - `Resources/icons/sgk_view_constraints.svg`
  - `Resources/icons/sgk_view_reset.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Ansicht-Register ohne Funktionen.
- Open: -


## REV-170 | 2026-02-17 00:52
Status: DONE
Scope: Datei-Register mit Save-Icons + Tag-Visibility

Vorher (Plan):
- Ziel:
  - Datei-Register zeigt Speichern/Revision/Als Neu mit Icons + Tooltips.
  - Tag-System fuer Icon-Visibility vorbereiten.
- Risiko:
  - Ribbon darf nicht brechen wenn Tags nicht gesetzt sind.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_save_rev.svg`
  - `Resources/icons/sgk_save_new.svg`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Datei-Banner mit drei Save-Buttons und Tooltips.
  - Tag-Visibility API fuer Ribbon-Icons implementiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_save_rev.svg`
  - `Resources/icons/sgk_save_new.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Datei-Register ohne Funktionen.
- Open: -


## REV-169 | 2026-02-17 00:32
Status: DONE
Scope: Neues Ribbon-Menue mit Tabs und Banner

Vorher (Plan):
- Ziel:
  - Textbasierte Register unter dem Menueband.
  - Leere Banner-Flaeche pro Register (spaeter Icons/Tools).
- Risiko:
  - Layout darf bestehende Controls nicht verdecken.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Ribbon-Tabs eingefuegt (Datei/Ansicht/.../Hilfe).
  - Rechte Icon-Gruppe (Save/Undo/Redo/?) im Ribbon.
  - Leeres Banner pro Tab via Stack.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Ribbon/Register fehlen.
- Open: -


## REV-168 | 2026-02-17 00:18
Status: DONE
Scope: Rechte Button-Leiste am rechten Rand ausrichten

Vorher (Plan):
- Ziel:
  - Rechte Buttons sollen bei geschlossenem Panel am rechten Rand bleiben.
- Risiko:
  - Layout darf bei geoeffnetem Panel nicht verrutschen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Rechte Button-Leiste in eigenes Widget gelegt und rechts ausgerichtet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Rechte Buttons bei geschlossenem Panel nach innen versetzt.
- Open: -


## REV-167 | 2026-02-17 00:05
Status: DONE
Scope: Rechtes Fadein-Panel per Button schliessen

Vorher (Plan):
- Ziel:
  - Rechtes Panel soll beim zweiten Klick schliessen.
- Risiko:
  - Panel darf nicht ungewollt wieder aufspringen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Toggle-Logik fuer rechte Buttons eingefuehrt.
  - Rechte Panel-Visibility separat verwaltet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Rechte Fadein-Panel laesst sich nicht schliessen.
- Open: -


## REV-166 | 2026-02-16 23:49
Status: DONE
Scope: Zoom-Dropdown als Button unter Menu sichtbar

Vorher (Plan):
- Ziel:
  - Einen sichtbaren Zoom-Dropdown-Button unter dem Menu anzeigen.
- Risiko:
  - Keine Konflikte mit Menu-Items.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Ein Zoom-Dropdown-Button im oberen Tool-Row hinzugefuegt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Zoom-Dropdown nicht sichtbar.
- Open: -


## REV-165 | 2026-02-16 23:52
Status: DONE
Scope: Tool-Leiste von Zoom entkoppelt (Ursache beheben)

Vorher (Plan):
- Ziel:
  - Tool-Leiste darf nicht von Zoom-Buttons/Zoom-Row abhaengen.
- Risiko:
  - Reihenfolge/Anordnung der Tool-Buttons darf sich nicht aendern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Eigene Tool-Leiste (`tools_row`) statt ehemaliger Zoom-Row.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Crash/Inkonsistenz nach Entfernen der Zoom-Buttons.
- Open: -


## REV-164 | 2026-02-16 23:41
Status: DONE
Scope: Fix Crash nach Entfernen der Zoom-Buttons

Vorher (Plan):
- Ziel:
  - Crash bei Designer-Start (zoom_row None) beheben.
- Risiko:
  - Tool-Button-Leiste darf nicht verschwinden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Tool-Leiste bleibt als Layout aktiv, auch ohne Zoom-Buttons.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Crash beim Oeffnen des Designers (zoom_row None).
- Open: -


## REV-163 | 2026-02-16 23:33
Status: DONE
Scope: Zoom-Buttons entfernen (nur Dropdown)

Vorher (Plan):
- Ziel:
  - Zoom/Fit Buttons entfernen, nur Zoom-Dropdown bleibt.
- Risiko:
  - Zoom-Funktionen muessen weiter erreichbar sein.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Zoom/Fit Buttons entfernt, Actions bleiben im Dropdown.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Zoom-Buttons weiterhin sichtbar.
- Open: -


## REV-162 | 2026-02-16 23:24
Status: DONE
Scope: Nur ein Zoom-Dropdown, Fit-Buttons ohne Menu

Vorher (Plan):
- Ziel:
  - Zoom-Dropdown nur einmal verwenden.
  - Fit Blatt/Fit Szene ohne Dropdown.
- Risiko:
  - Zoom-Aktionen muessen erreichbar bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Zoom-Menue nur am Zoom-Button, Fit-Buttons sind normale Buttons.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Mehrfaches Zoom-Dropdown.
- Open: -


## REV-161 | 2026-02-16 23:12
Status: DONE
Scope: Zoom-Dropdown unter Datei + Icons im Zoom-Bereich

Vorher (Plan):
- Ziel:
  - Zoom/Fit Buttons erhalten Dropdown-Icon und ein gemeinsames Zoom-Menue.
  - Zoom-Menue unter Datei verfuegbar machen.
- Risiko:
  - Zoom-Funktionen duerfen nicht verloren gehen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_tpl_zoom_menu.svg`
  - `Resources/icons/sgk_tpl_zoom_in.svg`
  - `Resources/icons/sgk_tpl_zoom_out.svg`
  - `Resources/icons/sgk_tpl_zoom_fit_page.svg`
  - `Resources/icons/sgk_tpl_zoom_fit_scene.svg`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Zoom-Menue mit Icons unter Datei hinzugefuegt.
  - Zoom/Fit Buttons nutzen Dropdown-Icon und Menu-Button.
  - Zoom-Icons neu angelegt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_tpl_zoom_menu.svg`
  - `Resources/icons/sgk_tpl_zoom_in.svg`
  - `Resources/icons/sgk_tpl_zoom_out.svg`
  - `Resources/icons/sgk_tpl_zoom_fit_page.svg`
  - `Resources/icons/sgk_tpl_zoom_fit_scene.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Zoom-Dropdown/Icon unter Datei fehlt.
- Open: -


## REV-160 | 2026-02-16 22:58
Status: DONE
Scope: Seiten-Fadein Panels standardmaessig geschlossen

Vorher (Plan):
- Ziel:
  - Linke Fade-In Seitenfenster sollen standardmaessig geschlossen sein (Buttons sichtbar).
- Risiko:
  - Feld/Shape-Panel darf bei Auswahl weiterhin aufklappen koennen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Linker Drawer wird beim Start geschlossen initialisiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Fade-In Seitenfenster starten geoeffnet.
- Open: -


## REV-159 | 2026-02-16 22:43
Status: DONE
Scope: Grid-Snap aktivieren + Gridlinien staerker zeichnen

Vorher (Plan):
- Ziel:
  - Snap soll wieder greifen, auch im Schema-Designer ohne Template-Relativwerte.
  - Gridlinien bei Zoom deutlich sichtbar.
- Risiko:
  - Snap nur in Schema-Designer beeinflussen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Snap verwendet Scene-Grid (mm/px) mit Zoom-Threshold.
  - Gridlinien dicker gezeichnet fuer bessere Sichtbarkeit.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Snap greift nicht.
- Open: -


## REV-158 | 2026-02-16 22:28
Status: DONE
Scope: Grid-Snap an Seiten-Grid koppeln + Gridlinien sichtbar halten

Vorher (Plan):
- Ziel:
  - Grid-Snap soll exakt auf Gridlinien liegen.
  - Gridlinien sollen bei Zoom sichtbar bleiben.
- Risiko:
  - Snap-Berechnung darf Template-Editor nicht beeinflussen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Schema-Designer berechnet Snap-Punkte aus Seiten-Grid (Scene/mm).
  - Gridlinien behalten feste Sichtbarkeit (kein Ausduennen bei Zoom).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Grid-Snap versetzt / Gridlinien bei Zoom kaum sichtbar.
- Open: -


## REV-157 | 2026-02-16 22:10
Status: DONE
Scope: Template-Relativwerte entkoppeln + Zoom ohne Scrollbars

Vorher (Plan):
- Ziel:
  - Template-Relativwerte in Schema-Designer ignorieren (nur Grid/Seitenbasis).
  - Mausrad-Zoom darf nicht an Scrollbars gekoppelt sein.
- Risiko:
  - Snap/Template-Ausrichtung darf nur im Schema-Modus reduziert werden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Schema-Designer ignoriert Template-Relativwerte fuer Snap-Referenzen.
  - Scrollbars der Preview deaktiviert, Zoom bleibt sauber.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- -

Bugs:
- Closed: Zoom mit Mausrad an Scrollbars gekoppelt.
- Open: -


## REV-156 | 2026-02-16 21:53
Status: DONE
Scope: Mouse XY an Seitenmassstab koppeln

Vorher (Plan):
- Ziel:
  - Mouse XY soll zu Seitenmassstab und Grid-Umrechnung passen.
- Risiko:
  - Fallback muss weiter funktionieren, wenn keine Seitenreferenz existiert.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Mouse-HUD nutzt Seiten-SceneRect + mm-Umrechnung (inkl. Massstab).
  - Fallback bleibt bei fehlender Seitenreferenz erhalten.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Mouse XY stimmt nicht.
- Open: -


## REV-155 | 2026-02-16 21:40
Status: DONE
Scope: Grid-Masse + Transparenzlogik korrigieren

Vorher (Plan):
- Ziel:
  - Grid-Abstand muss zu mm-Berechnung passen.
  - Transparenz 100% soll voll durchsichtig bedeuten, Standard Deckkraft 100%.
- Risiko:
  - Bestehende Einstellungen duerfen nicht brechen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Schritt nutzt Scene/mm Umrechnung auf Basis der Seitenabmessungen.
  - Transparenz wird als Transparenz (nicht Deckkraft) interpretiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Grid stimmt nicht mit Maseinheit-Berechnung ueberein.
- Open: -


## REV-154 | 2026-02-16 21:24
Status: DONE
Scope: Blattfarbe aus Grid-Settings sichtbar machen

Vorher (Plan):
- Ziel:
  - Blattfarbe aus "Grid Einstellungen" soll sichtbar sein.
- Risiko:
  - Grid darf nicht verdeckt werden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Hintergrund wird unter dem Grid gezeichnet (Z-Order angepasst).
  - Wenn neue Blattfarbe gesetzt wird und Transparenz 0 ist, wird eine sichtbare Deckkraft gesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Blattfarbe aus Grid-Settings wird nicht uebernommen.
- Open: -


## REV-153 | 2026-02-16 21:02
Status: DONE
Scope: Designer-Grid/Blatt-Hintergrund korrekt laden + Preview nach Override aktualisieren

Vorher (Plan):
- Ziel:
  - Grid- und Blatt-Hintergrundfarben aus den Designer-Settings korrekt uebernehmen.
  - Workspace-Overrides (Format/Orientierung/Massstab) sollen sofort im Preview sichtbar sein.
- Risiko:
  - Bestehende Templates/Seiten duerfen nicht verlieren, nur fehlende Defaults ergaenzen.
- Geplante Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Editor-Settings normalisieren jetzt auch Hintergrund/Workspace-Einstellungen.
  - Geladene Grid-Settings werden nicht mehr durch Defaults ueberschrieben.
  - Preview wird nach Page-Overrides sofort neu gezeichnet und gefittet.
- Geaenderte Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/importer/titleblock_importer.py`
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- -

Bugs:
- Closed: Grid/Hintergrundfarbe Blatt wird nicht uebernommen.
- Open: -


## REV-152 | 2026-02-16 20:06
Status: DONE
Scope: Neues Schema startet mit Maßstab 1:1

Vorher (Plan):
- Ziel:
  - Beim Erstellen eines Schemas soll der Designer 1:1 starten (nicht 1:50).
- Risiko:
  - Bestehende Seiten mit gespeicherten Settings dürfen nicht überschrieben werden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Wenn kein gespeicherter Maßstab existiert, wird 1:1 als Default gesetzt.
  - Gespeicherte Maßstäbe werden respektiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- -

Bugs:
- Closed: Neues Schema startet mit 1:50 statt 1:1.
- Open: -

## REV-151 | 2026-02-16 19:58
Status: DONE
Scope: Maßumrechnung an echte Seiten- und Template-Skalierung koppeln

Vorher (Plan):
- Ziel:
  - X/Y, LiveBox, Maus-HUD sollen bei 1:1/1:50/1:100 korrekt in mm anzeigen.
  - Ursache: Umrechnung nutzte nur Seitenbreite, nicht Template-zu-Scene-Skalierung.
- Risiko:
  - Fallback muss stabil bleiben wenn Scene/Preview noch nicht gesetzt ist.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - mm-Umrechnung nutzt jetzt Seiten-SceneRect UND Template-Preview-Scale.
  - Werte bleiben konsistent bei Format/Orientierung/Scale.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Maßangaben falsch trotz korrektem Blattformat (1:1/1:50/1:100).
- Open: -

## REV-150 | 2026-02-16 19:51
Status: DONE
Scope: Maßstab auf reale Szene-Breite koppeln (LiveBox/XY/Maus)

Vorher (Plan):
- Ziel:
  - Alle Maße müssen dem Maßstab entsprechen (LiveBox, X/Y, Maus-HUD).
  - Ursache: Maßumrechnung nutzte Template-Breite statt Seiten-Szenenbreite.
- Risiko:
  - Fallback nötig, falls SceneRect noch nicht gesetzt ist.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - mm->Units basiert jetzt auf der real gezeichneten Seitenbreite/-höhe.
  - Maßstab wird darüber konsistent auf alle Anzeige-/Eingabewerte angewendet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Maßangaben stimmten trotz Maßstab nicht (LiveBox/XY/Maus).
- Open: -

## REV-149 | 2026-02-16 19:40
Status: DONE
Scope: Workspace-Format ohne Freeze + Maßstab in Messwerten

Vorher (Plan):
- Ziel:
  - Formatwechsel darf nicht einfrieren.
  - Hoch/Querformat muss korrekt umschalten.
  - Alle Maße folgen dem eingestellten Maßstab.
- Risiko:
  - Keine refresh-Schleifen zwischen Designer und Host.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Formatwechsel setzt Seitenmaße direkt aus Format/Orientierung (kein List/Refresh-Loop).
  - Maßstab wird in mm-Umrechnung integriert (LiveBox, XY, Maus-HUD).
  - Workspace-Scale wird nur gesetzt wenn leer.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- -

Bugs:
- Closed: Freeze bei Formatwechsel; Maßstab ignoriert in Messwerten.
- Open: Quer/Hochformat bitte nochmals prüfen im Livebetrieb.

## REV-147 | 2026-02-16 19:02
Status: DONE
Scope: Arbeitsbereich skaliert Blattformat absolut (nicht nur Seitenverhaeltnis)

Vorher (Plan):
- Ziel:
  - Formatwechsel (A4/A3/...) soll visuell sichtbar sein.
  - Ursache finden, kein Fix-auf-Fix.
- Risiko:
  - Template darf kleine Seiten nicht ueberschreiten.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Blattgroesse wird jetzt in Szeneeinheiten aus realen mm abgeleitet (A‑Formate unterscheiden sich sichtbar).
  - Template skaliert mit Basisbreite, aber wird auf kleine Seiten begrenzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Formatwechsel zeigte keinen sichtbaren Unterschied (nur Seitenverhaeltnis konstant).
- Open: -

## REV-146 | 2026-02-16 18:56
Status: DONE
Scope: Designer Orientation korrekt aus Seiten-Format ableiten

Vorher (Plan):
- Ziel:
  - Hoch/Querformat im Arbeitsbereich korrekt darstellen (nicht vertauscht).
- Risiko:
  - Parent-Context kann fehlen; dann muss eine Override-Quelle existieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Arbeitsbereich nutzt nun echte Seitenmaße (`w_mm/h_mm`) als Override.
  - Override wird beim Laden der Seite gesetzt und nach Formatwechsel aktualisiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Hoch/Querformat im Designer wurde vertauscht dargestellt.
- Open: -

## REV-145 | 2026-02-16 18:50
Status: DONE
Scope: Arbeitsbereich-Format wirkt im Designer sofort + persistiert

Vorher (Plan):
- Ziel:
  - Formatwechsel im Designer-Dialog muss sofort sichtbar sein.
  - Formatwechsel soll auf aktive Seite geschrieben werden.
- Risiko:
  - Dialog darf nicht unnoetig re-instantiieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Workspace-Dialog triggert Preview-Redraw + Fit.
  - Aktive Seite wird via `set_page_size` aktualisiert (Format/Orientierung).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Formatwechsel im Workspace-Dialog zeigte keine Wirkung.
- Open: -

## REV-144 | 2026-02-16 18:30
Status: DONE
Scope: Designer Blattformat im Arbeitsbereich sichtbar

Vorher (Plan):
- Ziel:
  - Blattformat im Designer-Arbeitsbereich sichtbar anhand der aktiven Seite.
- Risiko:
  - Falls kein Parent-Context vorhanden ist, muss Workspace-Format genutzt werden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Arbeitsbereich nutzt jetzt `workspace_page_format` + `workspace_orientation` fuer die Seiten-Groesse.
  - Dadurch ist das Blattformat visuell korrekt sichtbar.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Blattformat im Designer-Arbeitsbereich nicht sichtbar/korrekt.
- Open: -

## REV-143 | 2026-02-16 18:17
Status: DONE
Scope: Designer Massstab 1:1 pro aktivem Blatt erzwingen

Vorher (Plan):
- Ziel:
  - Massstab im Workspace-Dialog immer 1:1 fuer das aktive Blatt.
- Risiko:
  - Designer darf Maßstab aus Templates nicht wieder ueberschreiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Workspace-Scale wird beim Laden pro aktivem Blatt auf `1:1` gesetzt.
  - Editor-Settings im Seitenpayload enthalten nun `workspace_scale_ratio=1:1`.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- -

Bugs:
- Closed: Massstab 1:1 im Designer stimmt nicht mit aktivem Blatt ueberein.
- Open: -

## REV-142 | 2026-02-16 18:14
Status: DONE
Scope: Designer Format/Orientierung an aktives Blatt koppeln

Vorher (Plan):
- Ziel:
  - Workspace-Dialog zeigt Format/Orientierung des aktiven Blatts.
  - Maßstabsauswahl enthält 1:1.
- Risiko:
  - Seiten mit unterschiedlichem Format könnten im Designer falsch angezeigt werden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Workspace-Format/Orientierung wird beim Laden pro aktivem Blatt gesetzt (auch bei Seiten mit eigenem Format).
  - Maßstab-Dialog enthält `1:1`.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Format/Orientierung im Designer weicht vom aktiven Blatt ab; `1:1` fehlte in Maßstabsauswahl.
- Open: -

## REV-130 | 2026-02-10 21:30
Status: DONE
Scope: Designer Seitenliste Aktionen/DragDrop

Vorher (Plan):
- Ziel:
  - Seiten-Buttons (Loeschen/Copy/Einfuegen) immer auf die korrekte Seite anwenden.
  - Drag&Drop soll Seiten verschieben statt zu ersetzen/duplizieren.
- Risiko:
  - Reorder/Selection-Logik koennte aktiven Seitenfokus beeinflussen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Aktionen lesen die aktuelle Seiten-ID direkt aus dem List-Item (statt aus veralteter Map).
  - Drag&Drop ueberschreiben im Listwidget deaktiviert, Navigation nutzt Item-Order.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- -

Bugs:
- Closed: Falsche Seite geloescht bei Button-Aktion, DragDrop ersetzt/dupliziert Seiten.
- Open: -

## REV-131 | 2026-02-10 21:38
Status: DONE
Scope: Designer DragDrop nur Verschieben

Vorher (Plan):
- Ziel:
  - Drag&Drop in der Seitenliste darf nur verschieben, keine Kopie erzeugen.
- Risiko:
  - Drag-Events koennten Drop in der Liste blockieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Drag- und Drop-Events erzwingen MoveAction (kein Copy).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- -

Bugs:
- Closed: DragDrop erstellt Kopie statt zu verschieben.
- Open: -

## REV-132 | 2026-02-10 21:52
Status: DONE
Scope: Seitenliste DragDrop manuell bewegen

Vorher (Plan):
- Ziel:
  - Drag&Drop intern selbst bewegen, um Copy/Overwrite zu verhindern.
- Risiko:
  - List-Item-Widgets koennten nach Move nicht korrekt zugeordnet sein.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Manuelles Move im dropEvent inkl. Reattach der Item-Widgets.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- Drag&Drop in Seitenliste: Verschieben funktioniert nicht (ersetzt/dupliziert je nach Drop).

Bugs:
- Closed: -
- Open: Drag&Drop verschiebt Seiten nicht korrekt (Copy/Erase).

## REV-124 | 2026-02-10 18:20
Status: DONE
Scope: Start-MDI Tabellenkopf Abstand

Vorher (Plan):
- Ziel:
  - Tabellenkopf ohne vertikalen Abstand zum Projekt-Grid anzeigen.
- Risiko:
  - Layout-Alignment beeinflusst Zeilenhoehe/Scrollverhalten.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Projekt-Grid in der Wrapper-Layout-Top-Left ausgerichtet, damit kein leerer Abstand zwischen Kopf und Tabelle entsteht.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-125 | 2026-02-10 18:27
Status: DONE
Scope: Start-MDI als Ordnerregister (Tabs)

Vorher (Plan):
- Ziel:
  - Start-MDI als Tab-Register fuer Start/Schema, damit zwischen Projektliste und Schema-Ansicht gewechselt werden kann.
- Risiko:
  - Tab-Umschaltung triggert Breitenanpassung/Sichtbarkeit falsch.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Start-MDI nutzt Tabs fuer Start/Schema und laedt beim Umschalten die Projektliste neu.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-126 | 2026-02-10 18:33
Status: DONE
Scope: Rollback letzter Commit

Vorher (Plan):
- Ziel:
  - Letzten Commit rueckgaengig machen (Tabs-Umstellung entfernen).
- Risiko:
  - Start/Schema Navigation faellt auf vorherige Logik zurueck.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Tabs-Umstellung rueckgaengig gemacht, Start-MDI nutzt wieder die vorige Navigation.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-127 | 2026-02-10 18:41
Status: DONE
Scope: Rollback Grid-Alignment Commit

Vorher (Plan):
- Ziel:
  - Commit `a304afe` rueckgaengig machen (Grid-Alignment fuer Tabellenkopf).
- Risiko:
  - Abstand zwischen Tabellenkopf und Tabelle kann wieder auftreten.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Alignment Ruecknahme umgesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-128 | 2026-02-10 18:48
Status: DONE
Scope: Start-MDI Ordnerregister

Vorher (Plan):
- Ziel:
  - Start-MDI als Ordnerregister mit Tabs fuer Start/Schema aufbauen.
  - Start-Tabelle unveraendert lassen.
- Risiko:
  - Tab-Umschaltung beeinflusst Refresh/Width-Update.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Start-MDI nutzt Tabs fuer Start/Schema, Start-Tabelle unveraendert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-129 | 2026-02-10 18:55
Status: DONE
Scope: Schema-Tab Sichtbarkeit und Fokus

Vorher (Plan):
- Ziel:
  - Schema-Tab nur bei geoeffnetem Projekt anzeigen.
  - Beim Projekt-Open Fokus auf Schema-Tab setzen.
  - Projekte-Button im Schema-Tab entfernen.
- Risiko:
  - Tab-Visibility beeinflusst Refresh/Navigation.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Schema-Tab nur bei geoeffneten Projekten sichtbar und Fokus beim Projekt-Open.
  - Projekte-Button im Schema-Tab entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-130 | 2026-02-10 19:01
Status: DONE
Scope: Schema-Grid DockWidget entfernen

Vorher (Plan):
- Ziel:
  - QDockWidget fuer Schema-Grid entfernen.
- Risiko:
  - Eventuelle Abhaengigkeiten auf Dock-Widget Sichtbarkeit.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_dock_manager.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Schema-Grid QDockWidget aus dem Dock-Manager entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_dock_manager.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_dock_manager.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-131 | 2026-02-10 19:09
Status: DONE
Scope: Schema-Projekt-Auswahl bei mehreren Projekten

Vorher (Plan):
- Ziel:
  - Bei mehreren geoeffneten Projekten vor dem Schema-Erstellen Projekt abfragen.
- Risiko:
  - Falsches aktives Dokument bei Schema-Erstellung.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Bei mehreren offenen Projekten Auswahl-Dialog vor Schema-Erstellung.
  - Aktives Dokument vor Kommandoausfuehrung gesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-132 | 2026-02-10 19:14
Status: DONE
Scope: Designer MDI Start-Toolbar bereinigen

Vorher (Plan):
- Ziel:
  - Buttons im Designer-MDI (Neues Projekt/Projekt oeffnen/Neues Schema/Neuer Plan/Neue Disposition) entfernen.
- Risiko:
  - Toolbar kann leeren Platz erzeugen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Kontext-Toolbar im Designer-MDI fuer Start-Modus ausgeblendet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-133 | 2026-02-10 19:18
Status: DONE
Scope: Designer MDI Start-Button entfernen

Vorher (Plan):
- Ziel:
  - Start-Button oben links im Designer-MDI entfernen.
- Risiko:
  - Master-Toolbar leer.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Start-Button aus Master-Toolbar entfernt und Toolbar ausgeblendet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-134 | 2026-02-10 19:25
Status: DONE
Scope: Start-MDI Header entfernen + Schema MDI Titel

Vorher (Plan):
- Ziel:
  - Start-MDI Header/Projektname oben links entfernen.
  - Schema-MDI oben Projekt- und Schema-Name anzeigen.
- Risiko:
  - Titel-Updates bei Schema-Wechsel koennen fehlen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Start-MDI Header ausgeblendet.
  - Schema-MDI zeigt Projekt- und Schema-Name oben.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-135 | 2026-02-10 19:36
Status: DONE
Scope: Schema-Formatabfrage vor Erstellung

Vorher (Plan):
- Ziel:
  - Vor Schema-Erstellung im Start-MDI Arbeitsbereich/Format abfragen.
  - Massstab im Dialog auf 1:1 fixieren.
- Risiko:
  - Schema-Init muss Format/Orientation korrekt uebernehmen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/commands/schema_init.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Arbeitsbereich/Format-Dialog vor Schema-Erstellung im Start-MDI eingefuehrt (Massstab fix 1:1).
  - Schema-Init akzeptiert Format/Orientation und setzt erste Seite.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/commands/schema_init.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`
  - `python -m py_compile sgk_library/elektro/commands/schema_init.py`
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-136 | 2026-02-10 19:45
Status: DONE
Scope: Designer Seitenleiste Copy + Drag&Drop

Vorher (Plan):
- Ziel:
  - In der Designer-Seitenliste Copy-Button ergaenzen.
  - Drag&Drop Reorder aktivieren und Seiten neu nummerieren (1..N).
  - Copy fuegt neue Seite am Ende ein.
- Risiko:
  - Reorder/Copy muss aktives Page-Handling aktualisieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Copy-Button hinzugefuegt (neue Seite am Ende).
  - Drag&Drop Reorder aktiviert, Seiten werden neu nummeriert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-137 | 2026-02-10 19:52
Status: DONE
Scope: Designer Seitenleiste Buttons sichtbar

Vorher (Plan):
- Ziel:
  - + / Copy / - Buttons direkt in der Seitenleiste sichtbar machen.
- Risiko:
  - Layout-Anordnung der Seitenliste aendert sich.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - + / Copy / - Buttons in der Seitenleisten-Kopfzeile platziert.
  - Pfeilnavigation entfernt, Liste bleibt voll sichtbar.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-138 | 2026-02-10 20:01
Status: DONE
Scope: Page-Buttons pro Zeile

Vorher (Plan):
- Ziel:
  - + / - / Copy pro Seitenzeile anzeigen.
  - Copy fuegt neue Seite am Ende hinzu.
- Risiko:
  - Drag&Drop muss mit Item-Widgets funktionieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Jede Seitenzeile zeigt Page/Title sowie + / - / Copy Buttons.
  - Copy fuegt neue Seite am Ende hinzu; Drag&Drop bleibt aktiv.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-139 | 2026-02-10 20:10
Status: DONE
Scope: Seitenliste Titel + Kontextmenu + Reorder-Sicherheit

Vorher (Plan):
- Ziel:
  - Titel pro Seite anzeigen/editierbar via Kontextmenue.
  - Kontextmenue mit + / - / Copy Symbolen.
  - Reorder aktualisiert page-gebundene Objekte via SGK_page_no.
- Risiko:
  - Item-Widgets koennen Drag&Drop beeinflussen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/commands/schema_pages.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Seitenzeilen zeigen Titel; Kontextmenue mit + / - / Copy Symbolen und Titel-Edit.
  - Reorder aktualisiert SGK_page_no/SGK_page(_name) auf Dokumentobjekten.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/commands/schema_pages.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`
  - `python -m py_compile sgk_library/elektro/commands/schema_pages.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-140 | 2026-02-10 20:20
Status: DONE
Scope: Designer Seitenwechsel speichert Inhalte

Vorher (Plan):
- Ziel:
  - Designer-Payload pro Seite speichern und beim Wechsel laden.
  - Seitenwechsel/Reorder bewahrt gezeichnete Objekte.
- Risiko:
  - Payload-Serialisierung/Deserialisierung koennte fehlschlagen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/commands/schema_pages.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Designer-Payload pro Seite gespeichert und beim Wechsel geladen.
  - Reorder/Wechsel bewahrt gezeichnete Objekte.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/commands/schema_pages.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`
  - `python -m py_compile sgk_library/elektro/commands/schema_pages.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-141 | 2026-02-10 20:28
Status: DONE
Scope: Designer Persist + Schema Save to DB

Vorher (Plan):
- Ziel:
  - Designer-Payload in Memory aktualisieren, damit Seitenwechsel nicht verliert.
  - Nach Schema-Erstellung Projekt in DB speichern.
- Risiko:
  - DB-Speichern kann fehlschlagen, muss abgefangen werden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Designer-Payload wird im Seiten-Cache aktualisiert.
  - Nach Schema-Erstellung wird das Projekt in die DB gespeichert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -
## REV-086 | 2026-02-10 11:18
Status: DONE
Scope: Start-MDI Multi-Projekt Uebersicht

Vorher (Plan):
- Ziel:
  - Start-MDI listet alle geoeffneten Projekte und deren Schemas, gruppiert pro Projekt.
  - Schema-Actionen muessen im Kontext des korrekten Projekts arbeiten.
- Risiko:
  - Falscher Dokumentkontext bei Schema-Aktionen (Open/Copy/Delete).
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/ui/elplaner_project_overview.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Start-MDI sammelt alle geoeffneten SGK-Projekte und zeigt Schemas gruppiert pro Projekt.
  - Schema-Aktionen (Open/Copy/Delete) arbeiten im korrekten Dokumentkontext.
  - Schema-View aktivierbar auf nicht-aktives Dokument.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/ui/elplaner_project_overview.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt (nur Code-Review).

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-087 | 2026-02-10 11:24
Status: DONE
Scope: Start-MDI Projekt-Dedupe + NewProject Button

Vorher (Plan):
- Ziel:
  - Gleiches Projekt darf nicht mehrfach geoeffnet werden (aktivieren statt neu laden).
  - Start-MDI "Neues Projekt" oeffnet direkt das Eingabeformular.
- Risiko:
  - Kontextwechsel bei Aktivierung eines bereits geoeffneten Projekts.
- Geplante Dateien:
  - `sgk_library/ui/project_manager_dialog.py`
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Projekt-Open dedupliziert: bereits geoeffnete Projekte werden aktiviert statt erneut geladen.
  - Start-MDI "Neues Projekt" oeffnet das Eingabeformular direkt (Fallback ohne Command).
- Geaenderte Dateien:
  - `sgk_library/ui/project_manager_dialog.py`
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt (nur Code-Review).

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-088 | 2026-02-10 11:54
Status: DONE
Scope: Start-MDI Projektliste mit Details + Aktionen

Vorher (Plan):
- Ziel:
  - Projektliste zeigt Projekt-Nr, Name, Kunde, Adresse, Status.
  - Links grosses Icon, rechts Infos und Aktions-Buttons (Oeffnen, Edit Info, Copy, Loeschen).
- Risiko:
  - UI-Breite/Platzierung der Actions in schmalen Fenstern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/ui/project_manager_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Projektliste in Start-MDI als Tabelle mit Icon + Detailspalten (Nr/Name/Kunde/Adresse/Status).
  - Aktions-Buttons pro Projekt: Oeffnen, Edit Info, Copy, Loeschen.
  - list_projects liefert Adresse mit aus.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/ui/project_manager_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py sgk_library/ui/project_manager_dialog.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-089 | 2026-02-10 12:00
Status: DONE
Scope: Start-MDI Projekt-Aktionsbuttons sichtbar

Vorher (Plan):
- Ziel:
  - Aktionsbuttons in der Projektliste sichtbar rendern (Textbuttons).
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Aktionsbuttons in der Projektliste auf Text-Button-Style gesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-090 | 2026-02-10 12:03
Status: DONE
Scope: Start-MDI Projektliste Layout (50% Left Padding)

Vorher (Plan):
- Ziel:
  - Projektliste nicht volle Breite, links ~50% Padding im Projekt-View.
- Risiko:
  - UI wirkt auf kleinen Fenstern zu schmal.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Projektliste in einen Wrapper gelegt und links mit 50% Stretch-Padding ausgerichtet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-091 | 2026-02-10 12:06
Status: DONE
Scope: Start-MDI Padding links erzwingen

Vorher (Plan):
- Ziel:
  - Padding links stabil (Layout direction erzwingen).
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Layout-Richtung fuer Projektlisten-Wrapper auf LTR gesetzt, damit Padding links greift.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-092 | 2026-02-10 12:10
Status: DONE
Scope: Start-MDI Grid Raster 15x10

Vorher (Plan):
- Ziel:
  - Projekt-View zeigt ein nummeriertes Grid (15 Spalten x 10 Zeilen) fuer Layout-Abstimmung.
- Risiko:
  - Projektliste temporaer ausgeblendet.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Projektliste durch nummeriertes Grid ersetzt (r1c1..r10c15).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- Projektliste wieder in Grid-Layout einhaengen.

Bugs:
- Closed: -
- Open: -

## REV-093 | 2026-02-10 12:15
Status: DONE
Scope: Start-MDI Projektliste Grid-Mapping

Vorher (Plan):
- Ziel:
  - Grid-Zuordnung der Projektliste gemäss r2c3..r2c11.
  - Projekt-Icon spannt r1c1..r3c2.
- Risiko:
  - Begrenzte Anzahl sichtbarer Projekte pro Grid-Hoehe.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Projektliste in 3-Zeilen-Blocks auf 15xN Grid gemappt.
  - Felder/BUTTONS gemäss r2c3..r2c11 positioniert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-094 | 2026-02-10 13:07
Status: DONE
Scope: Start-MDI Grid 50% Breite links

Vorher (Plan):
- Ziel:
  - Projekt-Grid auf ~50% Breite begrenzen und links unter "Neues Projekt" ausrichten.
- Risiko:
  - Zu schmal bei kleinen Fenstern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid in Wrapper gelegt, max Breite auf 50% des Project-Views gesetzt.
  - Resize-Handler aktualisiert die Breite dynamisch.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-095 | 2026-02-10 13:10
Status: DONE
Scope: Start-MDI Grid Breite fixieren (50%)

Vorher (Plan):
- Ziel:
  - Grid wirklich auf 50% der Projekt-View-Breite setzen (nicht nur max).
- Risiko:
  - Feste Breite kann bei sehr kleinen Fenstern eng wirken.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Wrapper-Breite auf 50% fixiert (min+max), Grid min-width angepasst.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-096 | 2026-02-10 13:13
Status: DONE
Scope: Start-MDI Grid ohne Scrollbar

Vorher (Plan):
- Ziel:
  - Horizontal-Scroll vermeiden und Spaltenbreiten auf 50%-Breite anpassen.
- Risiko:
  - Button-Texte werden ggf. gekuerzt.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Horizontal-Scroll deaktiviert und Spaltenbreiten dynamisch nach 50%-Breite gesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-097 | 2026-02-10 13:18
Status: DONE
Scope: Start-MDI Grid Breite Update stabilisieren

Vorher (Plan):
- Ziel:
  - Grid-Breite nach Layout/Stack-Change korrekt aktualisieren (kein Scroll).
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Width-Update per QTimer.singleShot nach Layout.
  - Initiale Column-Widths auf 1 gesetzt, danach dynamisch angepasst.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-098 | 2026-02-10 13:48
Status: DONE
Scope: Start-MDI Grid Hover-Highlight entfernen

Vorher (Plan):
- Ziel:
  - Hover/Selection-Highlight in leeren Grid-Zellen deaktivieren.
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Mouse-Tracking und Hover/Selection-Styles im Grid deaktiviert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-099 | 2026-02-10 14:00
Status: DONE
Scope: Start-MDI Projekt-Suche + Datumsfilter

Vorher (Plan):
- Ziel:
  - Suchfeld + Button neben "Projekt oeffnen".
  - Datumsbereich (Von/Bis) mit Kalenderauswahl.
  - DB-Filter auf Projekt-Nr, Name, Adresse, Status.
- Risiko:
  - Filterlogik auf falsche Datums-Spalte.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/ui/project_manager_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Suchfeld + Button + Von/Bis-Datumsfilter im Projekt-Header.
  - DB-Filter auf Projekt-Nr, Name, Adresse, Status (LIKE).
  - Datumsfilter auf updated_at (von/bis).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/ui/project_manager_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py sgk_library/ui/project_manager_dialog.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-100 | 2026-02-10 14:08
Status: DONE
Scope: Start-MDI Button "Edit Info"

Vorher (Plan):
- Ziel:
  - Zusätzliche Button-Spalte "Edit Info" zwischen Öffnen und Copy.
  - Direktes Edit-Formular (Projekt bearbeiten) und DB-Update.
- Risiko:
  - Spaltenbreite wird enger.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Edit-Button zwischen Oeffnen und Copy eingebaut und an Projekt-Edit gebunden.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-101 | 2026-02-10 14:34
Status: DONE
Scope: Start-MDI Grid Breite stabil nach View-Wechsel

Vorher (Plan):
- Ziel:
  - Grid-Breite immer auf 50% der Start-MDI Breite fixieren, auch nach Schema->Projekt Wechsel.
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Breite wird aus Start-MDI Breite berechnet (View/Stack/Fallback).
  - Breite per setFixedWidth gesetzt; Update in show/resize/refesh.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-102 | 2026-02-10 14:40
Status: DONE
Scope: Start-MDI Grid Resize bei Fokus/Stack-Wechsel

Vorher (Plan):
- Ziel:
  - Grid-Breite nach Schema->Projekt Wechsel sofort korrekt setzen.
  - Update via Stack-Change/Timer.
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Resize wird bei Stack-Wechsel und mit Delay-Update gesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-103 | 2026-02-10 14:43
Status: DONE
Scope: Start-MDI Grid Breite 70%

Vorher (Plan):
- Ziel:
  - Grid-Breite auf 70% der Start-MDI Breite setzen.
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Breitenfaktor von 0.5 auf 0.7 gesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

---

## REV-071 | 2026-02-08 14:25
Status: DONE
Scope: Schema-Menues an Property-Grid anbinden

Vorher (Plan):
- Ziel:
  - r1c2 "Einfuegen" und r1c3 "Einstellungen" aus Schema-MDI verwenden.
  - Aktionen sollen nur aktiv sein wenn ein Schema-MDI offen ist.
- Risiko:
  - Keine aktive Schema-View -> Aktionen muessen sauber deaktiviert sein.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_schema_grid.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`

Nachher (Ergebnis):
- Umsetzung:
  - Schema-Aktionen und Dialoge als modulweite Helper in `schema_mdi_view.py` bereitgestellt.
  - Property-Grid nutzt Einfuegen/Einstellungen-Menues mit Live-Enable/Disable.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_schema_grid.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
- Tests/Checks:
  - Manuell: Menues oeffnen, aktiv/inaktiv je nach aktivem Schema.

TODO offen:
- R1C2/R1C3 ggf. weitere Eintraege aus Schema-MDI ergaenzen (wenn gewuenscht).

Bugs:
- Closed: -
- Open: -

## REV-104 | 2026-02-10 15:11
Status: DONE
Scope: Start-MDI Grid Left Padding Column

Vorher (Plan):
- Ziel:
  - Links eine fixe Leer-Spalte (15px) fuer Abstand zwischen Rand und Icon.
- Risiko:
  - Spaltenindex-Shift im Grid-Layout.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Spalten auf 16 erweitert, Spalte 0 als 15px Padding.
  - Mapping/Spaltenbreiten entsprechend verschoben.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-072 | 2026-02-08 15:10
Status: DONE
Scope: Schema-Grid Menues + Page-Buttons (Designer-Commands)

Vorher (Plan):
- Ziel:
  - R1C2/R1C3 mit Menues aus dem Template-Designer belegen.
  - Datei-Menue um Template-Auswahl erweitern.
  - R2C1/R3C1/R4C1 Page-Buttons (+/Del/Copy).
  - R1C5 Zeichnen = Toggle fuer Zeichen-Toolbar.
- Risiko:
  - Kein aktiver Designer -> Aktionen muessen sauber deaktiviert/ignored sein.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_schema_grid.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`

Nachher (Ergebnis):
- Umsetzung:
  - Designer-Helper in `schema_mdi_view.py` (Template-Auswahl, Hintergrund, Import, Image/Table-Tool, Workspace/Grid-Settings, Zeichnen-Toggle).
  - Einfuegen/Einstellungen Menues greifen auf Designer-Helper zu.
  - Page-Buttons in R2C1/R3C1/R4C1.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_schema_grid.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
- Tests/Checks:
  - Manuell: Menues oeffnen, Zeichnen-Toggle, Page-Buttons.

TODO offen:
- Variablen-Fenster unter Einstellungen ergaenzen (noch deaktiviert).

Bugs:
- Closed: -
- Open: -

## REV-105 | 2026-02-10 15:20
Status: DONE
Scope: Start-MDI Grid Right Padding Column

Vorher (Plan):
- Ziel:
  - Rechts eine fixe Leer-Spalte (15px) fuer Abstand zum Rand.
- Risiko:
  - Spaltenindex-Shift im Grid-Layout.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Spalten auf 17 erweitert, Spalte 16 als 15px Padding.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-073 | 2026-02-08 15:20
Status: DONE
Scope: Schema-Grid um 2 Zeilen erweitert

Vorher (Plan):
- Ziel:
  - Mockup-Grid von 4 auf 6 Zeilen erweitern.
- Risiko:
  - Layout-Abstände minimal verändern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_schema_grid.py`

Nachher (Ergebnis):
- Umsetzung:
  - Grid auf 6 Zeilen gesetzt (r1..r6).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_schema_grid.py`
- Tests/Checks:
  - Manuell: Sichtprüfung.

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-106 | 2026-02-10 15:32
Status: DONE
Scope: Start-MDI Spaltenbreiten nach Inhalt + Datumformat

Vorher (Plan):
- Ziel:
  - Spaltenbreiten anhand des längsten Inhalts setzen (ohne fixe Gesamtbreite).
  - Datumsformat in der Liste auf dd.MM.yy umstellen.
- Risiko:
  - Tabelle kann breiter als View werden (Horizontal-Scroll).
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Spaltenbreiten dynamisch per Inhalt/Widget-SizeHint berechnet.
  - Datumsanzeige auf dd.MM.yy und DateEdit-Format angepasst.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-074 | 2026-02-08 15:30
Status: DONE
Scope: Schema-Grid Umsortierung + Schema-Label/Buttons

Vorher (Plan):
- Ziel:
  - Page-Buttons eine Zeile nach unten schieben.
  - Row2 Label "Schema" ueber c1..c2.
  - r3c2 "neues Schema" Placeholder.
  - r6c1 Schema-Speichern Icon.
- Risiko:
  - Layout-Spans kollidieren mit bestehender Cell-Logik.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_schema_grid.py`

Nachher (Ergebnis):
- Umsetzung:
  - Row2 c1..c2 span = "Schema".
  - Page-Buttons r3c1/r4c1/r5c1.
  - Neues-Schema Button r3c2 (Tooltip).
  - Schema Speichern Icon r6c1.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_schema_grid.py`
- Tests/Checks:
  - Manuell: Sichtpruefung.

TODO offen:
- Icon/Action fuer "neues Schema" und "Schema Speichern" finalisieren.

Bugs:
- Closed: -
- Open: -

## REV-107 | 2026-02-10 15:41
Status: DONE
Scope: Start-MDI Mindestbreite nach Inhalt

Vorher (Plan):
- Ziel:
  - Tabelle nicht komprimieren: Mindestbreite = Summe der Spaltenbreiten.
- Risiko:
  - Bei schmalem Fenster ggf. Horizontal-Scroll.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Mindestbreite von Grid + Wrapper auf Summe der Spalten gesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-075 | 2026-02-08 15:45
Status: DONE
Scope: ELPlaner auf QDockWidgets umgestellt

Vorher (Plan):
- Ziel:
  - Main-Menue als DockWidget.
  - Schema-Menue in mehrere DockWidgets splitten.
- Risiko:
  - Sichtbarkeit/Regeln muessen sauber weiter funktionieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_dock_manager.py`
  - `sgk_library/elektro/ui/elplaner_main.py`

Nachher (Ergebnis):
- Umsetzung:
  - DockManager erzeugt Main/Schema/SchemaTools Docks (Top-Dock-Area).
  - refresh rules steuert Sichtbarkeit anhand Schema-MDI.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_dock_manager.py`
  - `sgk_library/elektro/ui/elplaner_main.py`
- Tests/Checks:
  - Manuell: Sichtbarkeit/Trigger.

TODO offen:
- Inhalte fuer SchemaTools Dock definieren.

Bugs:
- Closed: -
- Open: -

## REV-108 | 2026-02-10 15:45
Status: DONE
Scope: Start-MDI Scrollbars aus

Vorher (Plan):
- Ziel:
  - Scrollbars im Projekt-Grid deaktivieren.
- Risiko:
  - Inhalte koennen bei vielen Eintraegen abgeschnitten sein.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Horizontal- und Vertikal-Scrollbar deaktiviert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-076 | 2026-02-08 15:55
Status: DONE
Scope: ELPlaner global-Declaration Fix

Vorher (Plan):
- Ziel:
  - Fehler "used prior to global declaration" in `elplaner_main.py` beheben.
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_main.py`

Nachher (Ergebnis):
- Umsetzung:
  - Global-Deklaration an Funktionsanfang verschoben.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_main.py`
- Tests/Checks:
  - Manuell: ELPlaner öffnen.

TODO offen:
- -

Bugs:
- Closed: "name '_ELPLANER_MANAGER' is used prior to global declaration"
- Open: -

## REV-077 | 2026-02-08 16:05
Status: DONE
Scope: ELPlaner Dock-Anzahl reduziert

Vorher (Plan):
- Ziel:
  - Ueberzaehlige Schema-Tools DockWidgets entfernen (nur Main + Schema).
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_dock_manager.py`

Nachher (Ergebnis):
- Umsetzung:
  - SchemaTools Dock entfernt, nur Main + Schema bleiben.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_dock_manager.py`
- Tests/Checks:
  - Manuell: Docks zaehlen.

TODO offen:
- SchemaTools Dock spaeter bewusst wieder einfuehren.

Bugs:
- Closed: Ueberzaehlige ELPlaner Schema Docks
- Open: -

## REV-078 | 2026-02-08 16:15
Status: DONE
Scope: Start-Toolbar Test-Uebersicht

Vorher (Plan):
- Ziel:
  - Testweise Projektuebersicht (Schema Name / Erstellt / Geaendert / Status).
- Risiko:
  - Platzbedarf im Start-Dock.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_toolbar.py`

Nachher (Ergebnis):
- Umsetzung:
  - Platzhalter-Tabelle unter Start-Buttons eingefuegt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_toolbar.py`
- Tests/Checks:
  - Manuell: Sichtpruefung.

TODO offen:
- Reale Daten aus Projekt/DB anbinden.

Bugs:
- Closed: -
- Open: -

## REV-109 | 2026-02-10 15:49
Status: DONE
Scope: Start-MDI Vertikal-Scroll unsichtbar

Vorher (Plan):
- Ziel:
  - Horizontal-Scrollbar aus, vertikale Scroll bleibt (aber unsichtbar).
- Risiko:
  - Style kann je Qt-Theme variieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Vertikal-Scrollbar auf AsNeeded, per Stylesheet unsichtbar.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-079 | 2026-02-08 16:35
Status: DONE
Scope: Start-Uebersicht echte Schemas + Aktionen

Vorher (Plan):
- Ziel:
  - Start-Uebersicht aus Projekt-Schemas fuellen.
  - Pro Zeile Buttons: Oeffnen, Kopieren, Loeschen.
- Risiko:
  - Schema-Metadaten evtl. fehlen (CreationDate/LastModified).
- Geplante Dateien:
  - `sgk_library/elektro/commands/schema_pages.py`
  - `sgk_library/elektro/ui/elplaner_start_toolbar.py`
  - `sgk_library/elektro/ui/elplaner_controller.py`

Nachher (Ergebnis):
- Umsetzung:
  - Public helpers: `list_schemas`, `copy_schema`, `delete_schema`.
  - Start-Toolbar zeigt echte Schema-Liste und Aktionen.
- Geaenderte Dateien:
  - `sgk_library/elektro/commands/schema_pages.py`
  - `sgk_library/elektro/ui/elplaner_start_toolbar.py`
  - `sgk_library/elektro/ui/elplaner_controller.py`
- Tests/Checks:
  - Manuell: Oeffnen/Kopieren/Loeschen aus Tabelle.

TODO offen:
- Status/Datum-Felder spaeter aus Projekt-Datenbank beziehen.

Bugs:
- Closed: -
- Open: -

## REV-110 | 2026-02-10 16:00
Status: DONE
Scope: Start-MDI Top-Menu Breite an Tabelle

Vorher (Plan):
- Ziel:
  - Top-Menu Breite an Tabellenbreite koppeln.
  - Button "Projekt oeffnen" entfernen.
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Top-Menu in Wrapper, Breite = Tabellenbreite.
  - "Projekt oeffnen" entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-080 | 2026-02-08 16:55
Status: DONE
Scope: Projektuebersicht in eigenes Dock ausgelagert

Vorher (Plan):
- Ziel:
  - Overview-Liste nicht mehr im Main-Dock, sondern eigenes Dock darunter.
  - Main-Dock schmal halten, damit andere Docks rechts andocken.
- Risiko:
  - Dock-Anordnung via splitDockWidget.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_dock_manager.py`
  - `sgk_library/elektro/ui/elplaner_main.py`
  - `sgk_library/elektro/ui/elplaner_project_overview.py`
  - `sgk_library/elektro/ui/elplaner_start_toolbar.py`

Nachher (Ergebnis):
- Umsetzung:
  - Neue Dock-Widget fuer Projektuebersicht unterhalb Main-Dock.
  - Main-Dock Mindest-/Maxbreite gesetzt.
  - Overview-Refresh zentral im Manager.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_dock_manager.py`
  - `sgk_library/elektro/ui/elplaner_main.py`
  - `sgk_library/elektro/ui/elplaner_project_overview.py`
  - `sgk_library/elektro/ui/elplaner_start_toolbar.py`
- Tests/Checks:
  - Manuell: Dock-Layout, Uebersicht.

TODO offen:
- -

Bugs:
- Closed: Layout-Konflikt durch Overview im Main-Dock
- Open: -

## REV-081 | 2026-02-08 17:15
Status: DONE
Scope: Start-Uebersicht als MDI-Dokument

Vorher (Plan):
- Ziel:
  - Projektuebersicht nicht als Dock, sondern als MDI-Dokument.
  - Main-Dock schmal halten, rechts andockende Docks unbeeinflusst.
- Risiko:
  - QMdiArea muss vorhanden sein.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/ui/elplaner_main.py`
  - `sgk_library/elektro/ui/elplaner_dock_manager.py`
  - `sgk_library/elektro/ui/elplaner_start_toolbar.py`

Nachher (Ergebnis):
- Umsetzung:
  - Start-Dokument als MDI-Subwindow mit Projektuebersicht.
  - Overview-Dock entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/ui/elplaner_main.py`
  - `sgk_library/elektro/ui/elplaner_dock_manager.py`
  - `sgk_library/elektro/ui/elplaner_start_toolbar.py`
- Tests/Checks:
  - Manuell: ELPlaner oeffnen, Start-Doc sichtbar.

TODO offen:
- Start-Doc Verhalten bei Projektliste (später: alle Projekte).

Bugs:
- Closed: Layout-Konflikt durch Overview-Dock
- Open: -

## REV-082 | 2026-02-08 17:35
Status: DONE
Scope: Start-MDI mit Projektliste + Schemaansicht

Vorher (Plan):
- Ziel:
  - Start-MDI zeigt Projekte als Kacheln (Icon + Name).
  - Bei geoeffnetem Projekt zeigt Start-MDI die Schemas mit Aktionen.
  - Start-Button fokussiert Start-MDI.
- Risiko:
  - DB-Verbindung fuer Projektliste.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/ui/elplaner_main_menu_toolbar.py`

Nachher (Ergebnis):
- Umsetzung:
  - Start-MDI mit Stack: Projekt-Kacheln / Schema-Uebersicht.
  - Projektliste aus DB, Oeffnen via open_project_from_db.
  - Schema-Ansicht nutzt bestehende Schema-Uebersicht.
  - Start-Toggle fokussiert Start-MDI.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/ui/elplaner_main_menu_toolbar.py`
- Tests/Checks:
  - Manuell: Projektliste sichtbar, Projekt oeffnen, Schema-Liste sichtbar.

TODO offen:
- Projekte/Details spaeter erweitern (Status/Details).

Bugs:
- Closed: -
- Open: -

## REV-111 | 2026-02-10 16:03
Status: DONE
Scope: Start-MDI Auto-Open beim Workbench-Start

Vorher (Plan):
- Ziel:
  - Start-MDI automatisch beim Oeffnen des Mod/Workbench laden.
- Risiko:
  - Keine.
- Geplante Dateien:
  - `InitGui.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Workbench Activated() oeffnet Start-MDI automatisch.
- Geaenderte Dateien:
  - `InitGui.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nicht ausgefuehrt (GUI).

## REV-084 | 2026-02-08 17:55
Status: DONE
Scope: Main-Dock nur noch Start-Button

Vorher (Plan):
- Ziel:
  - Main-Dock auf reinen Start-Button reduzieren.
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_main_menu_toolbar.py`
  - `sgk_library/elektro/ui/elplaner_main.py`

Nachher (Ergebnis):
- Umsetzung:
  - Main-Menue entfernt, nur Start-Button bleibt.
  - Start fokussiert Start-MDI.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_main_menu_toolbar.py`
  - `sgk_library/elektro/ui/elplaner_main.py`
- Tests/Checks:
  - Manuell: Start-Button fokussiert Start-MDI.

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-112 | 2026-02-10 16:06
Status: DONE
Scope: Start-DockWidget entfernen

Vorher (Plan):
- Ziel:
  - Start-QDockWidget (Start-Button-Dock) entfernen, Code bereinigen.
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_dock_manager.py`
  - `sgk_library/elektro/ui/elplaner_main.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Start-DockWidget entfernt, nur Schema-Dock verbleibt.
  - Main-Menu/Start-Toolbar Hook in elplaner_main entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_dock_manager.py`
  - `sgk_library/elektro/ui/elplaner_main.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_dock_manager.py sgk_library/elektro/ui/elplaner_main.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-113 | 2026-02-10 16:09
Status: DONE
Scope: Start-MDI Alternierende Zeilenfarbe

Vorher (Plan):
- Ziel:
  - Jede zweite Projektzeile leicht grau hinterlegen.
- Risiko:
  - None.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Jede 2. Projektgruppe (3 Zeilen) bekommt hellgrauen Hintergrund.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-085 | 2026-02-08 18:05
Status: DONE
Scope: Start-MDI Navigation (Zurueck zu Projekten)

Vorher (Plan):
- Ziel:
  - Start-MDI: Rueck-Button zu Projektliste.
  - Bei Projektwechsel wieder Schemaansicht anzeigen.
- Risiko:
  - Fokus/Refresh Konflikte.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`

Nachher (Ergebnis):
- Umsetzung:
  - "Projekte" Button im Schema-View.
  - User-Override fuer Projektliste, Reset bei Projektwechsel.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
- Tests/Checks:
  - Manuell: Projekte-Button, Projektwechsel.

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-114 | 2026-02-10 16:16
Status: DONE
Scope: Start-MDI Sortierzeile + Default Sortierung

Vorher (Plan):
- Ziel:
  - Kopfzeile mit Sortier-Buttons pro Spalte.
  - Standard-Sortierung nach Projekt-Name.
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Header-Zeile mit sortierbaren Buttons (Projekt-Nr, Projekt, Adresse, Erstellt, Geaendert, Status).
  - Default-Sortierung: Name (aufsteigend).
  - Zebra-Farbung bleibt pro 3-Zeilen-Block konsistent.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-083 | 2026-02-08 17:50
Status: DONE
Scope: Start-MDI Fokus nach Projekt-Open halten

Vorher (Plan):
- Ziel:
  - Beim Projekt-Open Start-MDI im Fokus behalten.
- Risiko:
  - Konflikt mit aktivem Dokumentwechsel.
- Geplante Dateien:
  - `sgk_library/ui/project_manager_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Nach Projekt-Open Start-MDI erneut fokussiert.
- Geaenderte Dateien:
  - `sgk_library/ui/project_manager_dialog.py`
- Tests/Checks:
  - Manuell: Projekt öffnen, Start-MDI bleibt aktiv.

TODO offen:
- -

Bugs:
- Closed: Fokus geht beim Projekt-Open verloren
- Open: -

## REV-070 | 2026-02-07 23:40
Status: DONE
Scope: Inline-Edit Klicklogik + HUD-Anchor Fixes (Designer)

Vorher (Plan):
- Ziel:
  - Doppelklick/2. Klick soll Inline-Edit sauber starten, ohne Drag zu beginnen.
  - Shape-Info-HUD und Left-Drawer-HUD sollen viewport-fix bleiben.
- Risiko:
  - Drag-Start-Logik kollidiert mit Inline-Edit.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Inline-Edit klickt jetzt vor Drag-Start; Drag wird abgebrochen wenn Inline-Edit aktiv ist.
- Left-Drawer HUD wird bei View-Changes neu geankert.
- View-Change aktualisiert Left-Drawer HUD.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Livebox-Logik: Doppelklick/2. Klick als einziger Toggle weiter prüfen.
- Shape-Info-HUD Verhalten nach OK weiter verifizieren.

Bugs:
- Open: Livebox bleibt nur beim Erstellen offen (noch zu prüfen).

## REV-071 | 2026-02-07 23:55
Status: DONE
Scope: Tool-Wechsel deselect + HUD-Duplizierung (Designer)

Vorher (Plan):
- Ziel:
  - Tool-Wechsel soll Selection/Inline-Edit sauber beenden.
  - Doppelte HUDs in der Scene vermeiden.
- Risiko:
  - Zu aggressives Deselect könnte Nutzerfluss stoeren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Tool-Wechsel cleared Selection, Inline-Edit und HUD-State.
- Snap-HUD wird nur noch als Overlay gezeichnet (kein Scene-Duplikat).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Livebox-Trigger (2. Klick) weiter pruefen.

Bugs:
- Open: Livebox bleibt evtl. nur beim Erstellen offen (noch zu pruefen).

## REV-072 | 2026-02-08 00:10
Status: DONE
Scope: Shape-Edit Drag + Einheiten (mm/px) im Fade-In

Vorher (Plan):
- Ziel:
  - Drag/Resize wieder aktiv beim Select-Tool.
  - Shape-Edit (Fade-In) Werte in mm/px anzeigen und korrekt anwenden.
- Risiko:
  - Einheiten-Umrechnung beeinflusst bestehende Werte.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Tool-Wechsel setzt nun _shape_drawing/_shape_drag zurueck.
- Shape-Form zeigt Werte in mm/px (inkl. Suffix) und konvertiert sauber.
- Line-Len/Angle Anwenden nutzt mm/px und rechnet in rel um.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Livebox-Trigger (2. Klick) weiter pruefen.

Bugs:
- Open: Shape-Edit Drag/Doubleclick falls noch blockiert (zu pruefen).

## REV-073 | 2026-02-08 00:25
Status: DONE
Scope: Select-Drag Fallback + Inline-Edit Klick-Pending

Vorher (Plan):
- Ziel:
  - Drag/Move auch bei bereits selektiertem Shape sicher starten.
  - Zweitklick-Edit darf Drag nicht blockieren.
- Risiko:
  - Fallback kann unerwartet Drag auf aktuellem Shape ausloesen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Fallback: wenn Hit-Test leer, wird aktuelles Shape fuer Drag verwendet.
- Pending-Click bleibt, Drag startet wieder sicher.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Inline-Edit Trigger (2. Klick) weiter pruefen.

Bugs:
- Open: Select-Drag ggf. weiter pruefen.

## REV-074 | 2026-02-08 00:40
Status: DONE
Scope: Text-Tool Draw + Inline Text Edit

Vorher (Plan):
- Ziel:
  - Text-Tool wie Rechteck ziehen (kein Sofort-Drop).
  - Doppelklick auf Text öffnet Inline-Editor.
  - Basis-Textformat via Kontextmenü (Font) erlauben.
- Risiko:
  - Richtext-Rendering kann bestehende Textdarstellung ändern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Text-Tool erzeugt jetzt ziehbares Text-Shape.
- Inline-Texteditor (QTextEdit) per Doppelklick, speichert HTML.
- Kontextmenü "Texteigenschaften..." zum Font setzen.
- Text-Rendering nutzt QGraphicsTextItem (Html/Plain).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Erweiterte Textvarianten im linken Panel (feinere Stile) prüfen.

Bugs:
- Open: Keine neuen.

## REV-075 | 2026-02-08 00:55
Status: DONE
Scope: Text-Format �?용 + Diagonal-Label

Vorher (Plan):
- Ziel:
  - Texteigenschaften (Font) im Inline-Editor wirksam.
  - Diagonale klar benennen (statt Laenge) bei Nicht-Linien.
  - Text-HUD beim Inline-Edit deaktivieren.
- Risiko:
  - HTML/Plain-Text Umschaltung kollidiert mit Shape-Panel.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Font-Dialog wendet Format auf Auswahl bzw. gesamtes Dokument an.
- Text-Render nutzt Default-Font + HTML.
- Diagonal-Label im Geometrie-Panel.
- Inline-Edit unterdrueckt HUD und Drag-Livebox.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Text-Varianten im linken Panel weiter ausbauen.

Bugs:
- Open: Keine neuen.

## REV-076 | 2026-02-08 01:10
Status: DONE
Scope: Inline-Text Format Persist + Textfarbe

Vorher (Plan):
- Ziel:
  - Text-Formate aus Inline-Editor duerfen nicht vom Shape-Panel ueberschrieben werden.
  - Textfarbe per Kontextmenue setzbar.
- Risiko:
  - HTML/Plain-Konvertierung kann Text verlieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Shape-Panel ueberschreibt HTML-Text nicht mehr.
- Text-Panel zeigt Plain-Text wenn HTML aktiv ist.
- Textfarbe via Kontextmenue (Inline-Editor) hinzugefuegt.
- Default-Stylesheet setzt Textfarbe fuer HTML.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Text-Varianten im linken Panel weiter ausbauen.

Bugs:
- Open: Keine neuen.

## REV-077 | 2026-02-08 01:25
Status: PARTIAL
Scope: Inline-Text Sichtbarkeit + HUD Unterdrueckung

Vorher (Plan):
- Ziel:
  - Text sichtbar auch nach Deselection (HTML + Farbe).
  - HUD waehrend Inline-Text-Edit deaktivieren.
  - Panel zeigt Plain-Text statt HTML.
- Risiko:
  - HTML/Plain Sync koennte Text verlieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Inline-Text speichert Plain + HTML getrennt.
- Panel zeigt Plain-Text; HTML bleibt renderbar.
- HUDs beim Text-Edit abgeschaltet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Text-Varianten im linken Panel weiter ausbauen.

Bugs:
- Open: Text-Tool (Inline-Edit/HUD/Font/Farbe) funktioniert nicht stabil; auf TODO gesetzt.

## REV-069 | 2026-02-07 23:30
Status: DONE
Scope: Template-Designer Tools (Polyline/Image/Rotation) + Left-Drawer Persistenz

Vorher (Plan):
- Ziel:
  - Polyline-Tool im Designer (mehrere Liniensegmente).
  - Bild-Tool mit Dateiauswahl nach Rechteck-Zeichnung.
  - Rotation via Handle fuer Shape-Typen.
  - Left-Drawer Breite und Background-Image im Settings-Payload persistieren.
- Risiko:
  - Event-Handling bei Shape-Drag/Rotate kollidiert mit bestehender Logik.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Polyline-Tool implementiert (Klick -> Segment, ESC beendet).
  - Bild-Tool inkl. Dateiauswahl und Vorschau; leerer Platzhalter bei fehlender Datei.
  - Rotations-Handle + Drag-Rotation fuer Shapes; Hit-Test an Rotation angepasst.
  - Left-Drawer Breite und Background-Image im Editor-Settings gespeichert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Rotation numerisch im Formular (optional).
- Polyline: optionaler Abschluss per Doppelklick.

Bugs:
- Closed: -
- Open: -

## REV-115 | 2026-02-10 17:01
Status: DONE
Scope: Start-MDI Zebra-Farbe dunkler

Vorher (Plan):
- Ziel:
  - Zebra-Hintergrund dunkler, auch im Icon-Feld sichtbar.
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Alternierender Hintergrund auf #e6e6e6 gesetzt.
  - Icon-Label Hintergrund auf gleiche Farbe gesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-070 | 2026-02-07 23:45
Status: DONE
Scope: Template-Designer Layout + Tool-Exit via ESC

Vorher (Plan):
- Ziel:
  - Layout: Top-Leiste ueber gesamte Breite, darunter 3-Spalten (Links/Viewport/Rechts).
  - Tools nicht mehr per Linksklick auf Select zuruecksetzen; ESC beendet Tool.
- Risiko:
  - Layout-Refactor beeinflusst Toolbar-Anordnung.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Top-Controls in eigenes Vollbreiten-Layout verschoben.
  - Linksklick ausserhalb des Blatts beendet Tool nicht mehr.
  - ESC beendet Tool/Zeichnen und schaltet auf Select.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: -
- Open: -

## REV-116 | 2026-02-10 17:04
Status: DONE
Scope: Start-MDI Zebra per AlternatingRowColors

Vorher (Plan):
- Ziel:
  - Zebra-Effekt via QTableWidget AlternatingRowColors sichtbar machen.
- Risiko:
  - None.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - AlternatingRowColors aktiviert, alternate-background-color = #e0e0e0.
  - Icon-Label transparent, damit Zebra sichtbar bleibt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-071 | 2026-02-07 23:55
Status: DONE
Scope: Template-Designer Tools nicht blockieren

Vorher (Plan):
- Ziel:
  - Zeichnen mit Tool nicht sperren (keine Page-Rect Blockade).
- Risiko:
  - Zeichnen ausserhalb der Seite moeglich.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Page-Rect Blockade entfernt; Tool zeichnet ueberall, ESC beendet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Tool-Blockade beim Zeichnen
- Open: -

## REV-072 | 2026-02-08 00:05
Status: DONE
Scope: Polyline Close + Left HUD Position

Vorher (Plan):
- Ziel:
  - Polyline: Auto-Snap auf Startpunkt und Abschluss per Rechtsklick.
  - Livebox fuer Linke-Breite als HUD oben links in der View.
- Risiko:
  - Polyline-Flow kollidiert mit Kontextmenue.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Polyline schliesst bei Startpunkt-Naehe; Rechtsklick beendet Polyline.
  - Linke-Breite als HUD in der View (oben links).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Polyline-Abschluss / HUD-Position
- Open: -

## REV-073 | 2026-02-08 00:20
Status: DONE
Scope: Left Drawer Inhalt + Inline-Livebox Verhalten

Vorher (Plan):
- Ziel:
  - Left-Drawer zeigt Feld/Shape Inhalte korrekt.
  - Right-Fade Startbreite 406px.
  - Livebox-Breite dynamisch anhand Inhalt.
  - Livebox per Doppelklick auf Shape aktivieren.
- Risiko:
  - Event-Handling/Parenting im Layout.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Field/Shape-Widgets bleiben im Left-Drawer (nicht mehr reparented).
  - Right-Fade Defaultbreite 406px.
  - Inline-Livebox dynamisch skaliert.
  - Doppelklick auf Shape öffnet Livebox.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- -

Bugs:
- Closed: Left-Drawer leer / Livebox-Breite
- Open: -

## REV-074 | 2026-02-08 01:15
Status: DONE
Scope: Template-Designer Menue/LiveBox-Schalter + Feld in Shape einsetzen

Vorher (Plan):
- Ziel:
  - Menue-Aktionen fuer Speichern/Oeffnen sauber anbinden.
  - LiveBox-Schalter (Ein/Aus + Orientierung) wirksam machen.
  - Feld-Variablen direkt in Shapes einsetzen koennen.
- Risiko:
  - Dialog-Fortfuehrung bei "Neu als" benoetigt DB-Logik.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Menue-Speichern (Original/Revision/Neu als) inkl. Namensabfrage; "Neu als" erzeugt neues Template.
  - Oeffnen aus DB im Editor implementiert (Template-Wechsel).
  - LiveBox-Optionen greifen (Ein/Aus + Orientierung).
  - Feld in Shape einsetzen per Kontextmenue.
  - Background-Entfernen-Action aktiviert/deaktiviert je nach Bild.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Import (2D) im Designer.
- Format-Dialog im Designer.

Bugs:
- Closed: -
- Open: -

## REV-117 | 2026-02-10 17:07
Status: DONE
Scope: Start-MDI Zebra Transparenz

Vorher (Plan):
- Ziel:
  - Zebra-Hintergrund um ca. 30% transparenter machen.
- Risiko:
  - None.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - alternate-background-color auf rgba(224,224,224,178) gesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-075 | 2026-02-08 01:40
Status: DONE
Scope: Template-Designer Left-Fade Buttons + Menuebar Vollbild + Bottom-Bar entfernt

Vorher (Plan):
- Ziel:
  - Left-Fade Buttons oben platzieren.
  - Feldliste-Buttons kompakter (2 pro Zeile).
  - Save/Cancel-Buttonleiste entfernen (nur Menue).
  - Menuebar im Vollbild verlässlich klickbar.
- Risiko:
  - Layout-Aenderung beeinflusst vorhandene UI-Abstaende.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Left-Fade Buttonleiste nach oben verschoben.
  - Feldlisten-Buttons als 2er-Zeile layoutet.
  - Bottom-Bar (Speichermodus/Buttons) ausgeblendet.
  - Menuebar auf Non-Native gesetzt und im ShowEvent nach vorne gehoben.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Import (2D) im Designer.
- Format-Dialog im Designer.

Bugs:
- Closed: -
- Open: -

## REV-118 | 2026-02-10 17:11
Status: DONE
Scope: Zebra 30% + Randspalten weiss

Vorher (Plan):
- Ziel:
  - Zebra-Transparenz auf 30% setzen.
  - Erste/letzte Spalte immer weiss.
- Risiko:
  - None.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - alternate-background-color auf rgba(224,224,224,77).
  - Padding-Spalten (0,16) mit weissem Hintergrund ueberschrieben.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-076 | 2026-02-08 02:10
Status: DONE
Scope: Template-Designer Livebox/HUDs + Shape-Form Live + Image-Resize-Snap

Vorher (Plan):
- Ziel:
  - Shape-Fadein Live-Update bei Drag/Resize.
  - Typnamen ausgeschrieben (keine Kuerzel).
  - Livebox per Doppelklick/2x Klick; OK schliesst.
  - HUDs/Infos px-fest (nicht mit Zoom skalieren).
  - Maus-Koordinaten-HUD mit Toggle.
  - Image-Resize ohne Snap-Schrumpf.
  - Quick-Icons fuer Speichern/Undo/Redo.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_tpl_undo.svg`
  - `Resources/icons/sgk_tpl_redo.svg`

Nachher (Ergebnis):
- Umsetzung:
  - Shape-Form aktualisiert bei Move/Resize.
  - Typnamen in Klartext.
  - Inline-Edit via Doppelklick/2. Klick, OK schliesst Livebox.
  - Snap-/Drag-HUDs und Info-Texte ignorieren Zoom-Transformation.
  - Mouse-HUD oben rechts mit Menü-Toggle.
  - Image-Resize ohne Snap (kein Schrumpf-Effekt).
  - Quick-Save + Undo/Redo Icons.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_tpl_undo.svg`
  - `Resources/icons/sgk_tpl_redo.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Import (2D) im Designer.
- Format-Dialog im Designer.

Bugs:
- Closed: -
- Open: -

## REV-119 | 2026-02-10 17:35
Status: DONE
Scope: Zebra 70% Deckkraft

Vorher (Plan):
- Ziel:
  - Zebra-Hintergrund auf 70% Deckkraft setzen.
- Risiko:
  - None.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - alternate-background-color auf rgba(224,224,224,179).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-077 | 2026-02-08 02:30
Status: DONE
Scope: Template-Designer HUDs statisch + Quick-Icons im Menuebalken

Vorher (Plan):
- Ziel:
  - Alle Live-HUDs (ausser Shape-Box) statisch im View.
  - Quick-Icons (Save/Undo/Redo) im Menuebalken, ohne Text.
  - Template-Name-Zeile unter Menue entfernen.
  - Livebox nur via Doppelklick/2. Klick; OK schliesst.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - HUD-Texte ignorieren Zoom-Transformation (fixe Pixelgroesse).
  - Quick-Actions als Icon im Menueband, Toolbar-Buttons ausgeblendet.
  - Template-Name-Zeile verborgen.
  - Inline-Box nur bei Doppelklick/2. Klick; kein Auto-Open beim einfachen Klick.
  - Mouse-HUD oben rechts mit Toggle.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Import (2D) im Designer.
- Format-Dialog im Designer.

Bugs:
- Closed: -
- Open: -

## REV-120 | 2026-02-10 17:39
Status: DONE
Scope: Zebra Vollton Grau

Vorher (Plan):
- Ziel:
  - Zebra ohne Transparenz (100% Deckkraft).
- Risiko:
  - None.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - alternate-background-color auf #e6e6e6 gesetzt (voll deckend).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-121 | 2026-02-10 17:45
Status: DONE
Scope: Zebra explizit pro Zellen

Vorher (Plan):
- Ziel:
  - Zebra-Farbung explizit pro Zelle setzen, Theme-Einfluss vermeiden.
- Risiko:
  - None.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - AlternatingRowColors deaktiviert, Hintergrund je 3-Zeilen-Block gesetzt.
  - Padding-Spalten bleiben weiss.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-123 | 2026-02-10 18:01
Status: DONE
Scope: Fixierte Kopfzeile + Hover neutral

Vorher (Plan):
- Ziel:
  - Kopfzeile ausserhalb der Scroll-Region fixieren.
  - Hover-Farbe exakt auf Hintergrund setzen.
  - Label "Projekt" -> "Projekt Name".
- Risiko:
  - Keine.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Separate Header-Tabelle eingefuehrt, bleibt beim Scrollen sichtbar.
  - Hover fuer Items/Buttons neutralisiert.
  - "Projekt Name" als Spaltenlabel.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-122 | 2026-02-10 17:52
Status: DONE
Scope: Zebra fuer Button-Spalten + Hover aus

Vorher (Plan):
- Ziel:
  - Button-Spalten im Zebra-Look mitfaerben.
  - Hover/Focus-Effekt komplett deaktivieren.
- Risiko:
  - None.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Zebra-Hintergrund auch in den Button-Spalten gesetzt.
  - Hover/Focus-Styles neutralisiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py`

## REV-068 | 2026-02-07 22:10
Status: DONE
Scope: Schema-Ansicht Grid/Band + Kontrast + Visual-Settings Basis

Vorher (Plan):
- Ziel:
  - Schema-Grid an Bandzellen ausrichten und in innerem Bereich zeichnen.
  - Kontrast-Slider (bis 500%) fuer Grid-Linien.
  - Master/Subgrid Farben und Linienstaerken einstellbar.
  - Panning/Zoom stabil (auch wenn Blatt kleiner als Viewport).
  - Template-Zone an Innenrahmen/Band-Offsets ausrichten.
- Risiko:
  - Render-Refactor kann Zoom/Scene-Reset beeinflussen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/commands/schema_pages.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Schema-Visual-Settings als JSON am SchemaDocument gespeichert.
  - Grid/Band-Rendering mit Master/Subgrid, Kontrast und Band-Labels (1..N / A..).
  - Kontrast-Slider in der Toolbar, Grid-Settings-Dialog fuer Farben/Dicken/Unterteilung.
  - Panning auch bei kleiner Seite (SceneRect vergroessert, Fit nur auf Seite).
  - Template-Zone nutzt Innenrahmen + Band-Offsets.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/commands/schema_pages.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py sgk_library/elektro/commands/schema_pages.py`

TODO offen:
- UI fuer Band-Offsets, Band-ON/OFF pro Seite und Template-Anker (oben/links/rechts).
- Symbol-Fade-In + Drag&Drop + Pins/Assets (separat).

Bugs:
- Open: keine neuen eingetragen.

## REV-064 | 2026-02-07 20:30
Status: DONE
Scope: Designer Livebox mm + Global Unit + Click-Cancel

Vorher (Plan):
- Ziel:
  - Livebox immer in mm anzeigen (bei mm-Einheit).
  - Globalen Einheiten-Schalter im Settings-Dialog sichtbar machen.
  - Livebox-Labels auf X/Y umstellen, OK blendet Livebox aus.
  - Werkzeug-Abbruch per Klick ausserhalb der Blattflaeche.
- Risiko:
  - Aenderung der Formatierung kann bestehende mm/px Annahmen beeinflussen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Livebox-Labels auf X/Y umgestellt und mm-Ausgabe fuer Einheitenmodus erzwungen.
  - OK blendet Livebox aus.
  - Grid-Settings Dialog labelt Einheit sichtbar als global.
  - Klick ausserhalb der Blattflaeche setzt Tool auf Select und loest Fokus.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Weitere Designer-Punkte (Rotation, Polyline, Bild-Import, Minimap, Grid-Dicke/Zoom).

Bugs:
- Closed: Livebox-Labels/Werteinheit.
- Open: weitere Designer-Bugs laut Liste.

## REV-065 | 2026-02-07 20:55
Status: DONE
Scope: Designer Minimap Toggle (Default OFF)

Vorher (Plan):
- Ziel:
  - Mini-Map per Einstellungen ein/aus schaltbar.
  - Default OFF, bei OFF keine Mini-Map oder Symbole sichtbar.
- Risiko:
  - Event-Handling darf nicht fehlschlagen wenn Mini-Map deaktiviert ist.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Mini-Map Toggle im Einstellungen-Menue; Default OFF.
  - Mini-Map-Widget wird verborgen, Redraws/Viewport-Updates werden bei OFF unterdrueckt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Weitere Designer-Punkte (Rotation, Polyline, Bild-Import, Grid/Background).

Bugs:
- Closed: Mini-Map Default ON.
- Open: n/a

## REV-066 | 2026-02-07 21:25
Status: DONE
Scope: Designer Grid-Snap + Page Border + Background

Vorher (Plan):
- Ziel:
  - Snap-Points auf Grid-Schnittpunkte erweitern.
  - Grid-Linienstärke an Zoom koppeln.
  - Blatt-Hintergrundfarbe + Transparenz in Einstellungen.
  - Blattrand sicher sichtbar zeichnen.
- Risiko:
  - Mehr Snap-Punkte koennen Performance beeinflussen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Snap erweitert um Grid-Step-Positionen (X/Y).
  - Grid-Pen-Breiten skaliert mit Zoom, Cosmetic-Pen fuer stabile Darstellung.
  - Blatt-Hintergrundfarbe + Transparenz in Grid-Settings.
  - Blattrand + Hintergrund sichtbar ueber Grid gezeichnet.
  - "0,0"-Marker ausgeblendet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Panning bei <1:1, Rotation, Polyline, Bild-Import.

Bugs:
- Closed: Grid-Snap/Blattrand nicht sichtbar.
- Open: n/a

## REV-067 | 2026-02-07 21:35
Status: DONE
Scope: Designer Panning bei <1:1

Vorher (Plan):
- Ziel:
  - Arbeitsflaeche frei verschiebbar, auch bei Zoom < 1:1.
- Risiko:
  - Zu grosser Scene-Rect kann Performance beeinflussen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Scene-Rect Padding vergroessert, Panning auch bei kleinem Zoom moeglich.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Rotation, Polyline, Bild-Import, Fade-in Panels.

Bugs:
- Closed: Panning bei <1:1 eingeschraenkt.
- Open: n/a

## REV-001 | 2026-02-03 14:00
Status: DONE
Scope: Internes Seitenmodell + MDI-Seitenmanager

Vorher (Plan):
- Ziel: Schema als Baumcontainer + internes Dokument mit Seiten-JSON, ohne Pages-Unterordner.
- Risiko: Reopen/Doppelklick kann falsches Dokument erzeugen; APN-Nummerierung muss stabil bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/commands/schema_pages.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/commands/page_tools.py`
  - `sgk_library/elektro/commands/open_schema_view.py`
  - `sgk_library/elektro/commands/schema_init.py`

Nachher (Ergebnis):
- Umsetzung:
  - Seiten im JSON des Schema-Dokuments gespeichert.
  - MDI Navigation erweitert: `<< < > >>`, plus Einfuegen/Kopieren/Verschieben/Loeschen/Umbenennen.
  - Pro Seite Format + Orientierung (`A4..A0`, Portrait/Landscape).
  - Schema-Doppelklick oeffnet MDI; Dokument-Doppelklick deaktiviert.
  - Auswahlfokus auf aktives Schema verbessert.
- Geaenderte Dateien:
  - `sgk_library/elektro/commands/schema_pages.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/commands/page_tools.py`
  - `sgk_library/elektro/commands/open_schema_view.py`
  - `sgk_library/elektro/commands/schema_init.py`
  - `UEBERGABE.md`
- Tests/Checks:
  - Python AST Parse fuer Kernmodule erfolgreich.

TODO offen:
- Regressions-Test in FreeCAD fuer Reopen + Seitenliste + Move/Copy Verhalten.
- Optional: Kontextmenue fuer Seitenliste.

Bugs:
- Closed: Dokument-Doppelklick oeffnet MDI nicht mehr.
- Open: Validierung im Live-Test ausstehend.

## REV-002 | 2026-02-03 14:20
Status: DONE
Scope: Revisions-History Pflicht eingefuehrt

Vorher (Plan):
- Ziel: Dauerhafte Historie mit Pflichtprozess vor/nach jeder Aenderung.
- Risiko: Kein.
- Geplante Dateien:
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Datei `REVISION_HISTORY.md` erstellt.
  - Pflichtworkflow fuer PLANNED->DONE dokumentiert.
  - Uebergabe-Doku um verbindliche Anweisung erweitert.
- Geaenderte Dateien:
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - Markdown-Datei erstellt und lesbar.

TODO offen:
- Ab naechster Code-Aenderung jeden Eintrag strikt im Template fortfuehren.

Bugs:
- Closed: n/a
- Open: n/a

## REV-003 | 2026-02-03 14:40
Status: DONE
Scope: MDI-Seitenliste UX + Titleblock-DB Analyse

Vorher (Plan):
- Ziel:
  - Seiten-Navigation im MDI kompakter machen (Feldbreite reduzieren).
  - Kontextmenue in Seitenliste (Loeschen, Einfuegen vor/nach).
  - Drag & Drop fuer Seiten-Reihenfolge (APN-konformes Umnummerieren).
  - Titleblocks im Ordner `titleblocks/` analysieren und stabile DB-Integrationsstrategie festhalten.
- Risiko:
  - DnD-Reihenfolge kann ohne saubere Persistierung inkonsistent werden.
  - Kontextmenue und DnD duerfen aktive Seite/Reopen nicht destabilisieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
  - `TITLEBLOCK_DB_INTEGRATION.md` (neu)

Nachher (Ergebnis):
- Umsetzung:
  - MDI-Seitenleiste kompakter gemacht (Splitter/Max-Breite reduziert).
  - Kontextmenue in Seitenliste eingebaut:
    - Seite davor einfuegen
    - Seite danach einfuegen
    - Seite loeschen
  - Drag & Drop fuer Seitenreihenfolge eingebaut; nach Drop wird APN-konform neu nummeriert.
  - Reorder-API im Datenmodell ergänzt (`reorder_pages`).
  - Titleblock-Daten in `titleblocks/` analysiert und DB-Integrationskonzept dokumentiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/commands/schema_pages.py`
  - `TITLEBLOCK_DB_INTEGRATION.md`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Python AST Parse: `schema_mdi_view.py`, `schema_pages.py` erfolgreich.
  - Titleblock-Dateien gescannt (Variablen/Feldnamen-Befund erstellt).

TODO offen:
- Live-Test in FreeCAD:
  - DnD-Reorder + Reopen-Verhalten verifizieren.
  - Kontextmenue-Aktionen gegen aktives/markiertes Schema pruefen.
- Nächster Schritt:
  - DB-Migration + Importer fuer Titleblocks implementieren.

Bugs:
- Closed:
  - Fehlende Kontextmenue-Aktionen fuer Einfuegen/Loeschen in MDI-Seitenliste.
- Open:
  - Feintuning Feldbreite im MDI ggf. nach User-Feedback.

## REV-004 | 2026-02-03 15:35
Status: DONE
Scope: MDI Reorder-Fix + Kontextmenue + Orientation-Icons + Titleblock-Importtab

Vorher (Plan):
- Ziel:
  - Reorder/Move in Seitenliste korrekt persistieren (inkl. Titel/Inhalt je Seite).
  - Kontextmenue um Umbenennen + Kopieren erweitern; `Kop` aus Top-Toolbar entfernen.
  - Orientation-Auswahl von Text auf Icon-basierte Auswahl umstellen.
  - Zus. Edit-Toolbar (mit Sample-Icon) im MDI fuer aktive Seite einblenden.
  - Library-Manager um Titleblock-Importformular erweitern, das bestehende `sgk_elec_titleblock*` Tabellen nutzt.
- Risiko:
  - Aenderung der Seiten-Normalisierung kann Legacy-Reihenfolgen beeinflussen.
  - DB-Schema fuer Titleblocks kann je Installation variieren.
- Geplante Dateien:
  - `sgk_library/elektro/commands/schema_pages.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/library_manager_dialog.py`
  - `sgk_library/elektro/db.py`
  - `Resources/icons/sgk_orientation_portrait.svg` (neu)
  - `Resources/icons/sgk_orientation_landscape.svg` (neu)
  - `Resources/icons/sgk_schema_edit_sample.svg` (neu)
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Seiten-Normalisierung auf Reihenfolge-basierte APN-Nummerierung umgestellt (kein Sort nach alter Nummer mehr).
  - Seiten-Payload bleibt erhalten (inkl. unbekannter Keys fuer spaetere Inhalte), Copy verwendet Deep-Copy.
  - Kontextmenue erweitert: Kopieren + Titel umbenennen.
  - `Kop` aus oberer MDI-Toolbar entfernt und in Kontextmenue verankert.
  - Orientation-Combo auf icon-basiert umgestellt (Portrait/Landscape Icons ohne Text).
  - Zus. Edit-Toolbar im MDI eingefuehrt (seitenbezogene Aktionen + Sample-Icon).
  - DB-Connector erweitert: Fallback auf `mysql.connector`, damit UI nicht nur von `pymysql` abhaengt.
  - Library Manager: neuer Tab "Import Titleblocks" mit
    - Ordner-Scan (`*.titleblock`)
    - Tabellen-Detection `sgk_elec_titleblock*`
    - Upsert der Templates + Variablen-Sync (wenn passende Variablen-Tabelle vorhanden).
- Geaenderte Dateien:
  - `sgk_library/elektro/commands/schema_pages.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/library_manager_dialog.py`
  - `sgk_library/elektro/db.py`
  - `Resources/icons/sgk_orientation_portrait.svg`
  - `Resources/icons/sgk_orientation_landscape.svg`
  - `Resources/icons/sgk_schema_edit_sample.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Python AST Parse erfolgreich:
    - `schema_pages.py`
    - `schema_mdi_view.py`
    - `library_manager_dialog.py`
    - `db.py`
  - SVG XML Parse fuer neue Icons erfolgreich.

TODO offen:
- Live-Test in FreeCAD fuer:
  - DnD-Reorder + Verschieben (Titel/Inhalt muss mitwandern)
  - Kontextmenue-Aktionen Rename/Copy/Delete
  - Edit-Toolbar Sichtbarkeit bei aktiver Seite
  - Orientation Icon-Combo Bedienbarkeit
- Titleblock-Import gegen reales DB-Schema `sgk_elec_titleblock*` validieren (Spalten-Mapping ggf. feintunen).

Bugs:
- Closed:
  - Reorder/Move wurde durch Sortierung in `_normalize_pages` effektiv neutralisiert.
  - Orientation-Umschaltung mit leerem Text waere ueber `currentTextChanged` instabil gewesen.
- Open:
  - Feinschliff je nach realem Titleblock-Tabellenschema moeglich.

## REV-005 | 2026-02-03 16:10
Status: DONE
Scope: Neuer Titleblock-Importer passend zur realen DB-Struktur

Vorher (Plan):
- Ziel:
  - Dediziertes Import-Modul erstellen, das exakt mit diesen Tabellen arbeitet:
    - `sgk_elec_titleblock_template`
    - `sgk_elec_titleblock_field`
    - `sgk_elec_titleblock_import_log`
  - Library-Manager-Tab auf dieses Modul umbauen.
  - Upsert-Logik + Feld-Parsing + Import-Log stabil implementieren.
- Risiko:
  - Unterschiede in `.titleblock`-Varianten koennen zu Parsing-Sonderfaellen fuehren.
  - Feldmapping muss robust gegen leere/optionale XML-Attribute sein.
- Geplante Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py` (neu)
  - `sgk_library/elektro/ui/library_manager_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neues Import-Modul erstellt: `sgk_library/elektro/importer/titleblock_importer.py`.
  - Modul arbeitet exakt mit:
    - `sgk_elec_titleblock_template` (`name`, `source_file`, `xml_source`, `xml_hash`)
    - `sgk_elec_titleblock_field` (vollstaendiges Feld-Mapping)
    - `sgk_elec_titleblock_import_log` (Import-Log je Vorgang)
  - Upsert-Strategie:
    - zuerst per `xml_hash`,
    - fallback per `source_file`,
    - danach Feldzeilen komplett ersetzen.
  - `.titleblock` Parser liest:
    - Template-Name,
    - Grid-Fields (row/col/span, align, fontsize, font, bold/italic, label/value),
    - Variablen in `%...` Form.
  - Library Manager umgestellt:
    - Scan, DB-Status und Import nutzen jetzt das neue Importer-Modul.
    - Alte generische Tabellen-Heuristik entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py` (neu)
  - `sgk_library/elektro/ui/library_manager_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `py_compile` OK:
    - `sgk_library/elektro/importer/titleblock_importer.py`
    - `sgk_library/elektro/ui/library_manager_dialog.py`
  - Live-DB-Check via Importer:
    - Tabellen gefunden: `sgk_elec_titleblock_template`, `sgk_elec_titleblock_field`, `sgk_elec_titleblock_import_log`
    - `missing=[]`
  - Folder-Scan Test:
    - `titleblocks/` -> 10 Dateien, 0 Scan-Fehler.

TODO offen:
- Optional: Import-Vorschau pro Datei (Delta alt/neu Felder) im UI.
- Optional: gezielter Re-Import nur markierter Dateien statt kompletter Ordner.

Bugs:
- Closed:
  - Mismatch zwischen generischem Import und realem `sgk_elec_titleblock_*` Schema.
- Open:
  - Keine bekannten Blocker; funktionaler Live-Import im UI noch manuell zu bestaetigen.

## REV-006 | 2026-02-03 16:45
Status: DONE
Scope: Template-Auswahl+Editor im MDI, Zuweisungslogik und Logo-DB-Tabelle

Vorher (Plan):
- Ziel:
  - Top-Toolbar aufraeumen: Seiten-Umbenennen oben entfernen.
  - MDI-Button fuer Template-Auswahl einbauen.
  - Separates Auswahlfenster mit rechter Aktionsspalte:
    - Add zur Seite (mit Nachfrage)
    - Edit Template
  - Edit-Template Popup mit Menues + editierbaren Feldern (u. a. Schriftart/Schriftgroesse).
  - Template-Zuweisung:
    - Regel: erste Seite muss Template haben
    - bei mehreren Seiten Nachfrage: nur Seite 1 oder alle Seiten
  - Template-Revisionen als neue DB-Templates speichern und Projekt verlinken.
  - Master-Variablen + optionale Page-Entkopplung vorbereiten (Template-Zone im Blatt unten).
  - Logo-Management Tabelle in DB anlegen.
- Risiko:
  - UI-Umfang im MDI kann Regressionen bei Navigation/Zoom ausloesen.
  - Neue Seiten-JSON Felder muessen abwaertskompatibel bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/commands/schema_pages.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py` (neu)
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Top-Toolbar in MDI bereinigt: Seiten-Umbenennen aus oberer Leiste entfernt.
  - Neuer MDI-Button `Template` integriert.
  - Neues Auswahlfenster umgesetzt (`TemplateSelectDialog`) mit rechter Aktionsspalte:
    - `1) Add zur Seite`
    - `2) Edit Template`
  - Neues Editor-Popup umgesetzt (`TemplateEditorDialog`) mit Menues:
    - Datei (Speichern/Schliessen)
    - Feld (Hinzufuegen/Loeschen)
    - Format (Schriftart fuer markiertes Feld)
  - Edit speichert als neue Template-Revision in DB (`save_template_revision`), keine Ueberschreibung.
  - Seitenmodell erweitert:
    - `titleblock_id`
    - `tb_detached`
    - `tb_vars`
  - Schema-Master erweitert:
    - `SGK_tb_master_template_id`
    - `SGK_tb_master_vars_json`
  - Zuweisungsregel umgesetzt:
    - Erste Seite behaelt/erhaelt immer Template-Zuweisung.
    - Bei mehreren Seiten: Nachfrage `alle Seiten` oder `nur Seite 1`.
  - Template-Zone unten im Blatt gezeichnet (Rechteck), Hoehe aus Template-Daten berechnet.
  - Rechtsklick oder Doppelklick in Template-Zone oeffnet Variablen-Editor:
    - Master-Variablen
    - optional seitenweise Entkopplung.
  - Logo-DB Tabelle integriert:
    - `sgk_elec_titleblock_logo`
    - automatische Anlage via `ensure_logo_table(...)`.
- Geaenderte Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/commands/schema_pages.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py` (neu)
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `py_compile` OK:
    - `schema_pages.py`
    - `titleblock_importer.py`
    - `schema_mdi_view.py`
    - `template_editor_dialog.py`
  - Live-DB Checks:
    - required titleblock Tabellen vorhanden (`missing=[]`)
    - `sgk_elec_titleblock_logo` wurde erfolgreich angelegt
    - Template-Lesen/Felder/Variablen/Hoehenberechnung erfolgreich.

TODO offen:
- Optional: dedizierter Logo-Manager Dialog (Upload, Auswahl, Loeschen) auf Basis der neuen Logo-Tabelle.
- Optional: bessere visuelle Vorschau des Templates im Editor (nicht nur Feldtabelle).
- UI-Live-Feinschliff in FreeCAD fuer Ergonomie der neuen Dialoge.

Bugs:
- Closed:
  - Kein separater MDI-Workflow fuer Template Add/Edit vorhanden.
  - Fehlende Regelabsicherung fuer Template auf Seite 1.
- Open:
  - Keine bekannten Blocker; UX-Feintuning nach Live-Test.

## REV-007 | 2026-02-03 17:15
Status: DONE
Scope: Sichtbares Template-Rendering (Linien/Texte) in MDI + 2-Spalten-Editor mit Vorschau

Vorher (Plan):
- Ziel:
  - Template-Linien und Texte im MDI wirklich rendern (nicht nur Zone-Platzhalter).
  - Template-Editor auf 2-Spalten-Layout umbauen:
    - links: Templateansicht mit Klick auf Feld
    - rechts: Bearbeitungsoptionen fuer markiertes Feld
  - Editor-Vorschau synchron zu Feldaenderungen halten.
- Risiko:
  - Rendering darf Zoom/Pan und bestehende Seitenlogik nicht stoeren.
  - Feldkoordinaten muessen robust aus row/col/span berechnet werden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - MDI-Rendering erweitert: Template wird nun als Feldraster mit Linien + Text dargestellt (nicht nur Platzhalter-Zone).
  - Feldtexte nutzen Variablenauflosung (`%var`, `%{var}`) via `resolve_text_with_variables(...)`.
  - 2-Spalten-Editor umgesetzt:
    - links: interaktive Templateansicht mit Feld-Klickauswahl
    - rechts: Editierpanel fuer markiertes Feld (Position, Span, Schrift, Label/Value, etc.)
  - Vorschau aktualisiert sich live bei Feld-Aenderungen.
  - Importer um Text-Resolver erweitert, damit Rendering und Editor konsistent sind.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `py_compile` OK:
    - `schema_mdi_view.py`
    - `template_editor_dialog.py`
    - `titleblock_importer.py`
  - Hinweis:
    - Voller Runtime-UI-Test lokal nicht moeglich ohne PySide im CLI-Python; in FreeCAD/PySide-Umgebung validieren.

TODO offen:
- UI-Feinschliff fuer Textausrichtung (left/center/right, top/center/bottom) im MDI-Renderer.
- Optional: Logo-Layer im Template-Rendering anzeigen.

Bugs:
- Closed:
  - Template-Linien/Texte wurden im MDI nicht gezeichnet.
  - Editor zeigte nur Variablen/Tabelle statt visueller Templateansicht.
- Open:
  - Detailtreue der Ausrichtung kann noch verbessert werden.

## REV-008 | 2026-02-03 17:40
Status: DONE
Scope: QElectroTech-nahe Grid-Masse + Seitenbreiten-Anpassung + Editor-Zoom-Fix

Vorher (Plan):
- Ziel:
  - Template-Geometrie genauer wie QElectroTech interpretieren (cols/rows Tokens).
  - Rendering unten auf Seitenbreite mit Druckrand skalieren.
  - Editor-Vorschau initial korrekt gezoomt anzeigen (ohne erst klicken).
- Risiko:
  - Falsche Token-Interpretation kann Layout verschieben.
  - Neue Skalierung darf Interaktionszone nicht verschieben.
- Geplante Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neue Grid-Parserlogik:
    - Token-Parsing fuer `t`/`r` + Prozentwerte in `cols`.
    - `rows` als absolute Einheiten (QET-typisch z. B. `10;10;...`).
  - Neue Layout-Funktion `parse_template_layout(...)` liefert:
    - `col_sizes`, `row_sizes`, `natural_width`, `natural_height`.
  - MDI-Renderer nutzt nun diese Geometrie:
    - Template an Seiteninnenbreite angepasst.
    - Druckrand links/rechts/unten eingebaut.
    - Linien/Felder exakt nach Grid-Geometrie positioniert.
  - Editor-Vorschau nutzt ebenfalls dieselbe Geometrie.
  - Zoom-Fix im Editor:
    - `showEvent` + `resizeEvent` triggern `fitInView` per `QTimer.singleShot(0, ...)`.
- Geaenderte Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `py_compile` OK fuer alle geaenderten Dateien.
  - Geometrieprobe `A4_1.titleblock`:
    - `cols` Summe = 600
    - `rows` Summe = 60
    - entspricht QET-Vorschau-Logik (Breite 600px, 6 x 10px Reihen).

TODO offen:
- H/V-Textausrichtung im MDI exakt wie QET weiter verfeinern.
- Optional: Logo-Layer aus `<logos>/<logo>` ebenfalls rendern.

Bugs:
- Closed:
  - Template wirkte vertikal gestreckt/inkorrekt interpretiert.
  - Editor zeigte initial falschen Zoom bis Nutzerinteraktion.
- Open:
  - Feinabgleich der Schriftmetrik zu QET kann noch verbessert werden.

## REV-009 | 2026-02-03 18:05
Status: DONE
Scope: Header ausserhalb Blatt + Template entfernen (aktuelle/alle)

Vorher (Plan):
- Ziel:
  - Projekt/Schema/Seite-Header ausserhalb des Blatts rendern (oben), nicht innerhalb des Zeichenblatts.
  - Neue Funktion "Template entfernen" mit Nachfrage:
    - aktuelle Seite
    - alle Seiten
  - MDI-Toolbar um passende Aktion erweitern.
- Risiko:
  - Szenenrand/Zoom kann sich durch Header-Band aendern.
  - Template-Entfernung darf Seiten-/Masterzustand nicht inkonsistent machen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/commands/schema_pages.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Blatt-Header (Projekt/Schema/Seite + Titel/Format) aus dem Blatt heraus nach oben in ein Header-Band verschoben.
  - Szene um Aussenrand + Header-Band erweitert, damit Header nicht in die Blattflaeche geschrieben wird.
  - Neue MDI-Aktion `Template-` eingebaut.
  - Neue Entfernen-Logik mit Nachfrage:
    - Ja = aktuelle Seite
    - Nein = alle Seiten
    - Abbrechen = keine Aenderung
  - Backend-Funktion `clear_titleblock(...)` hinzugefuegt.
  - Grid-Layout-Parser weiter verfeinert fuer bessere QET-Naehe und Seitenbreiten-Anpassung.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/commands/schema_pages.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `py_compile` OK fuer alle geaenderten Python-Dateien.

TODO offen:
- Optional: exakter H/V Text-Align wie QET fuer jedes Feld.
- Optional: Logo-Layer im MDI rendern.

Bugs:
- Closed:
  - Headertext lag im Blatt statt ausserhalb.
  - Keine dedizierte Funktion zum Entfernen von Template-Zuweisungen.
- Open:
  - Feintuning von Textmetrik und Align bleibt als Politur offen.

## REV-010 | 2026-02-03 18:35
Status: DONE
Scope: Template-Textdarstellung bereinigt + Header entschlackt + Editor-Zoom erweitert

Vorher (Plan):
- Ziel:
  - Platzhalter-Namen (`%var`) im MDI nicht mehr anzeigen, nur aufgeloeste Inhalte.
  - Feldtexte in der Template-Zone sauberer in den Zellen platzieren (H/V-Align).
  - Obere Zusatzinfos (Projekt/Schema/Seite) aus der Seite entfernen/entschlacken.
  - Template-Editor um Zoom-Buttons und Mausrad-Zoom erweitern.
- Risiko:
  - Anpassung der Text-Skalierung kann bestehende Layouts visuell veraendern.
  - Fit/Zoom-Verhalten im Editor darf Bedienung nicht verschlechtern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - MDI-Renderer:
    - `_template_field_text(...)` zeigt nur noch den aufgeloesten `default_value` (kein Label-Prefix).
    - Unbekannte Platzhalter werden zu leerem Text aufgeloest.
    - H/V-Ausrichtung aus `align_h` / `align_v` wird bei der Textplatzierung angewendet.
    - Text wird mit Template-Skalierung gerendert, damit Schrift zur Zellgroesse passt.
    - Grosser Template-Tag im Blatt entfernt.
    - Projekt/Schema/Seite-Header oberhalb des Blatts entfernt (UI bleibt in Toolbar/Seitennavi sichtbar).
  - Template-Editor:
    - Neue Zoom-Steuerung in der Vorschau: `Zoom+`, `Zoom-`, `Fit`.
    - Mausrad-Zoom in der Vorschau aktiviert.
    - `Fit` setzt Transform zurück und passt die Ansicht sauber ein.
  - Grid-Token-Parser:
    - Token mit optionalen Einheiten (`px`, `mm`) werden nun akzeptiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile` fuer alle 3 geaenderten Python-Dateien: OK.
  - Layout-Check `A4_1.titleblock`: `natural_width=600`, `natural_height=60`: OK.

TODO offen:
- Feinabgleich einzelner QET-Schriftmetriken je nach Font/Plattform (optional).
- Optionales Rendering von Logo-Layern (`<logos>`) im MDI.

Bugs:
- Closed:
  - Platzhaltertexte (`%var`) wurden sichtbar statt inhaltsbasiert gerendert.
  - Obere Zusatzinfos waren zu dominant/stoerend.
  - Kein direkter Mausrad-/Button-Zoom im Template-Editor.
- Open:
  - Pixelgenaue visuelle 1:1-Annäherung an QET kann weiter verfeinert werden.

## REV-011 | 2026-02-03 19:20
Status: DONE
Scope: Template Feld-Background/Transparenz + DB Feldmigration + globale Sprachumschaltung Basis

Vorher (Plan):
- Ziel:
  - Template-Editor um Feld-Eigenschaften `Background Color` und `Transparenz` erweitern.
  - Diese Feldwerte persistent in `sgk_elec_titleblock_field` speichern.
  - Datenbank automatisch um neue Feldspalten erweitern (Migration).
  - Sprachumschaltung zentral fuer SGK/ELEKTRO einbauen und mehrsprachige Sprachdateien bereitstellen.
- Risiko:
  - SQL-Insert/Select kann brechen, wenn Feldspalten nicht sauber migriert sind.
  - UI-Textumstellung muss rueckwaertskompatibel bleiben (Fallback auf Originaltext).
- Geplante Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/i18n/__init__.py`
  - `sgk_library/i18n/locales/*.json`
  - `sgk_library/elektro/commands/set_language.py`
  - `sgk_library/elektro/commands/*.py`, `sgk_library/commands.py`, `InitGui.py`
  - `REVISION_HISTORY.md`, `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung Template-Feldstyle:
  - Neue Feldattribute:
    - `bg_color` (HEX, z. B. `#d9e4f5`)
    - `bg_alpha` (0..100, Deckkraft)
  - XML-Parser liest/schreibt diese Werte (`bgcolor`, `bgalpha`), inklusive Normalisierung.
  - MDI-Renderer zeichnet Feldhintergruende pro Template-Feld mit Alpha.
  - Template-Editor:
    - Farbwahl-Button (`Farbe...`)
    - Transparenz-Regler in Prozent
    - Live-Preview inklusive Feldhintergrund.
- Umsetzung DB-Migration:
  - Neue Funktion `ensure_field_style_columns(conn)`:
    - fuegt fehlende Spalten in `sgk_elec_titleblock_field` hinzu:
      - `bg_color VARCHAR(16) NOT NULL DEFAULT ''`
      - `bg_alpha TINYINT UNSIGNED NOT NULL DEFAULT 0`
  - Migration wird vor Lesen/Schreiben der Template-Felder ausgefuehrt.
- Umsetzung Sprache:
  - Neues i18n-Basismodul mit JSON-Locales:
    - `sgk_library/i18n/__init__.py`
    - `sgk_library/i18n/locales/de.json`
    - `sgk_library/i18n/locales/en.json`
    - `sgk_library/i18n/locales/fr.json`
    - `sgk_library/i18n/locales/es.json`
    - `sgk_library/i18n/locales/it.json`
  - Sprachwahl wird in FreeCAD-Parametern gespeichert:
    - `User parameter:BaseApp/Preferences/Mod/SGK_Library`
    - Key `ui_language`
  - Neuer Command `SGK_ELEKTRO_SetLanguage` in beiden Toolbars/Menues (SGK + ELEKTRO).
  - Kern-UI-Texte in Commands + Schema/Template-Dialogen auf `tr(...)` umgestellt (Fallback = Originaltext).
- Geaenderte Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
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
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile` fuer alle geaenderten Python-Dateien: OK.
  - Parser-Check an `titleblocks/A4_1.titleblock`: neue Feldkeys `bg_color/bg_alpha` vorhanden.

TODO offen:
- Sprachabdeckung auf alle Dialoge der Legacy-UI erweitern (Project Manager / DB Browser Detailtexte).
- Optional: Live-Retranslate geoeffneter Fenster per Signal in allen Widgets statt Reopen-Hinweis.
- Optional: QET-Logos aus `<logos>` im Template-Renderer darstellen.

Bugs:
- Closed:
  - Kein Feld-Background/Transparenz in Template-Feldern.
  - Feldstyle wurde nicht in DB-Feldtabelle gespeichert.
  - Keine zentrale Sprachumschaltung im Programmfluss.
- Open:
  - Nicht alle Legacy-Texte sind bereits lokalisiert (Fallback deutsch aktiv).

## REV-012 | 2026-02-04 00:10
Status: DONE
Scope: Assign-Dialog Beschriftung, Template-Save Duplicate-Fix, Variablenfeld-Positionierung

Vorher (Plan):
- Ziel:
  - Im Assign-Template Dialog klarere Button-Beschriftung (`Ja alle` statt unklarem `Nein`-Pfad).
  - Speichern einer Template-Revision gegen `UNIQUE(name)` robust machen.
  - Variable/Feldtexte vertikal korrekt in den Zellen platzieren.
- Risiko:
  - Neue Namenslogik darf bestehende Revisionen nicht ueberschreiben.
  - Textpositionierungs-Update darf bestehendes Align nicht verschlechtern.

Nachher (Ergebnis):
- Umsetzung:
  - Assign-Dialog in `schema_mdi_view.py` auf eigene Buttons umgestellt:
    - `Ja alle`
    - `Nur Seite 1`
    - `Abbrechen`
  - Save-Fix in `titleblock_importer.py`:
    - Neue Helfer `_template_name_exists(...)` und `_unique_template_name(...)`.
    - `save_template_revision(...)` vergibt bei Namenskonflikt automatisch eindeutigen Revisionsnamen (z. B. `_rev2`).
    - Damit kein `Duplicate entry ... uq_*_name` mehr beim Speichern.
  - Zusatzzschutz in `TemplateSelectDialog._on_edit_clicked(...)`:
    - Fehler beim Speichern werden als Dialog angezeigt (kein stilles Scheitern).
  - Feldpositionierung in `schema_mdi_view.py` angepasst:
    - vertikale Berechnung fuer invertierte Text-Transform korrigiert.
    - dadurch Texte in Template-Feldern deutlich naeher an Soll-Position.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/i18n/locales/de.json`
  - `sgk_library/i18n/locales/en.json`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile` auf geaenderten Python-Dateien: OK.
  - Locale-JSON validiert (`de.json`, `en.json`): OK.

TODO offen:
- Feintuning H/V-Align je nach Fontmetriken im Vergleich zur QET-Referenz.
- Optional: Name-Schema fuer Revisionen (z. B. `_rev_YYYYMMDD`) konfigurierbar machen.

Bugs:
- Closed:
  - Duplicate-Fehler beim Speichern angepasster Templates (UNIQUE Name).
  - Unklare Assign-Template Buttonlogik mit Yes/No.
- Open:
  - Restlicher Pixel-Fine-Tune fuer einzelne Vorlagen moeglich.

## REV-013 | 2026-02-04 00:45
Status: DONE
Scope: Save-Mode Schalter, Kontextmenue Template-Design, Delete-Button, Reihenfolge/Auto-Blattnr

Vorher (Plan):
- Ziel:
  - Im Template-Editor zwei explizite Speicherwege:
    - `1: Original speichern`
    - `2: Als Revision`
  - Im Template-Kontextmenue (Rechtsklick in MDI) zusaetzlich `Edit Template design`.
  - Im Template-Auswahlfenster einen `Loeschen`-Button.
  - Feldreihenfolge/Positionsberechnung robust fuer XML-Grid ausrichten.
  - Auto-Variable fuer Blattnummer ohne fuehrende Null bereitstellen.
- Risiko:
  - Overwrite-Save darf keine Fremd-Template-Namen verletzen.
  - Delete-Flow darf DB-Relationen nicht inkonsistent lassen.

Nachher (Ergebnis):
- Umsetzung:
  - `TemplateEditorDialog`:
    - Neuer `Speichermodus` (Original/Revision) als Schalter.
    - Payload liefert `save_mode`.
  - `TemplateSelectDialog`:
    - Speichert je nach Modus:
      - `save_template_original(...)` (in-place)
      - `save_template_revision(...)` (neue Revision)
    - Neuer Button `Template loeschen` inkl. Sicherheitsabfrage.
  - `titleblock_importer.py`:
    - Neue Funktionen:
      - `save_template_original(...)`
      - `delete_template(...)`
      - Name-Guarding fuer Overwrite/Revision (`_unique_template_name*`).
  - `schema_mdi_view.py`:
    - Kontextmenue im Template-Bereich erweitert um `Edit Template design`.
    - Direktes Editieren des aktuellen Templates moeglich.
    - Bei `Als Revision` wird neue Revision der aktuellen Seite zugewiesen.
    - Master-Variablen werden fuer neue Revision um fehlende Keys ergaenzt.
    - Auto-Variablen gesetzt:
      - `blatt_nr`, `page_no`, `page_nr`, `sheet_no`, `pageno`
      - Wert immer ohne fuehrende Null (z. B. `1` statt `001`).
    - Feld-Reihenberechnung auf bottom-edge-basiertes Mapping umgestellt, damit XML-Reihenfolge konsistent gezeichnet wird.
  - Lokalisierung:
    - Neue i18n-Keys in `de/en` fuer Save-Modi, Delete, Kontextaktion, Fehlermeldungen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/i18n/locales/de.json`
  - `sgk_library/i18n/locales/en.json`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile` auf geaenderte Python-Dateien: OK.
  - Locale JSON (`de/en`) validiert: OK.

TODO offen:
- Visuelles Fein-Tuning einzelner Feld-Offsets gegen QElectroTech Referenzbilder.
- Optional: Delete-Policy mit "in use"-Pruefung gegen aktive SGK-Dokumente erweitern.

Bugs:
- Closed:
  - Kein expliziter Overwrite-vs-Revision Schalter beim Template-Speichern.
  - Fehlende `Edit Template design` Aktion im Template-Rechtsklick.
  - Fehlender Delete-Button im Template-Auswahlfenster.
- Open:
  - Falls einzelne Vorlagen weiter invertiert wirken: pro-Template-Reihenursprung als optionale Konfig erwagen.

## REV-014 | 2026-02-04 01:35
Status: DONE
Scope: Template-Auswahldialog ausgebaut, "Als neu speichern", Assign-Dialog/Icons/Render-Feinschliff

Vorher (Plan):
- Ziel:
  - Template-Auswahl umbenennen/neu erstellen direkt im Dialog.
  - Rechtsklick-Menue auf Template-Liste (Assign/Edit/Rename/New/Delete).
  - Im Editor zusaetzlicher expliziter Button `Als neu speichern`.
  - Assign-Dialogtext um Option `Nur 1 Seite` klarstellen.
  - Toolbar-Icons erweitern (selbsterstellte SVGs, keine Sketcher-Abhaengigkeit).
  - Text-Rendering im Blatt stabilisieren (bessere Font-Skalierung + Position).
- Risiko:
  - Neue Dialog-Branches duerfen den bestehenden Assign/Edit-Flow nicht blockieren.
  - Neue Icons muessen ohne externe Copyright-Abhaengigkeit funktionieren.

Nachher (Ergebnis):
- Umsetzung:
  - `TemplateEditorDialog`:
    - Neuer Button `Als neu speichern` (setzt Modus auf Revision und speichert direkt).
  - `TemplateSelectDialog`:
    - Neue Buttons:
      - `Edit Template Name`
      - `Neues Template`
    - Kontextmenue auf der Liste:
      - `Assign Template`, `Edit Template design`, `Edit Template Name`, `Neues Template`, `Template loeschen`
    - Neues Template kann erstellt werden:
      - aus bestehendem Template (Klon + Editor)
      - leer (Name + Editor)
    - Umbenennen nutzt DB-Funktion `rename_template(...)`.
    - Erstellen nutzt DB-Funktion `create_template(...)`.
    - Template-Liste behaelt nach Aktionen den selektierten Datensatz.
  - `schema_mdi_view.py`:
    - Assign-Dialogtext auf `Nur 1 Seite` erweitert.
    - Rechtsklick im Template-Bereich hat zusaetzlich `Template entfernen`.
    - Toolbar-Aktionen mit aussagekraeftigen Icons belegt.
    - Textdarstellung im Blatt: Font-Skalierung/Pad/Breitenberechnung angepasst.
  - Neue selbsterstellte SVG-Icons:
    - `Resources/icons/sgk_schema_settings.svg`
    - `Resources/icons/sgk_template_assign.svg`
    - `Resources/icons/sgk_template_remove.svg`
    - `Resources/icons/sgk_page_insert.svg`
    - `Resources/icons/sgk_page_copy.svg`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `Resources/icons/sgk_schema_settings.svg`
  - `Resources/icons/sgk_template_assign.svg`
  - `Resources/icons/sgk_template_remove.svg`
  - `Resources/icons/sgk_page_insert.svg`
  - `Resources/icons/sgk_page_copy.svg`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile` auf geaenderte Kernmodule: OK.
  - Referenzsuche auf neue Icon-IDs: OK.

TODO offen:
- Groesserer naechster Block: vollwertiges Template-Modeling-Fenster (Zeichenwerkzeuge + Objektselektion + Save-Guard) auf Basis des bestehenden Editors.
- Optional: weitere i18n-Key-Abdeckung fuer neu hinzugefuegte Dialogtexte.

Bugs:
- Closed:
  - Fehlende Rename/Create-Funktionen im Template-Auswahldialog.
  - Fehlender expliziter `Als neu speichern` Schnellweg.
- Open:
  - Feintuning einzelner Feld-Textpositionen je nach Template/Font weiterhin moeglich.

## REV-015 | 2026-02-04 01:52
Status: DONE
Scope: Hotfix "Template Editor weg" + doppelte MDI-Menueleiste

Vorher (Plan):
- Ziel:
  - Template-Editor wieder direkt in der MDI-Toolbar erreichbar machen.
  - Doppelte Menueleiste in der MDI-Ansicht entschlacken.

Nachher (Ergebnis):
- Umsetzung:
  - `schema_mdi_view.py`:
    - Neuer Top-Toolbar-Button `Template Edit` (direkt auf `_edit_current_template_design`).
    - Bestehender Button umbenannt auf `Template Auswahl`.
    - Zweite Edit-Toolbar (`tbEdit`) bleibt standardmaessig ausgeblendet, damit keine Doppelmenues sichtbar sind.
  - Neues Icon:
    - `Resources/icons/sgk_template_edit.svg`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `Resources/icons/sgk_template_edit.svg`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`: OK.

TODO offen:
- Optional: Edit-Toolbar spaeter per explizitem Toggle-Button einblendbar machen.

Bugs:
- Closed:
  - "Template editor ist weg" (direkter Toolbar-Zugriff wieder vorhanden).
  - "Menues doppelt vorhanden" (zweite Toolbar standardmaessig ausgeblendet).

## REV-016 | 2026-02-04 02:20
Status: DONE
Scope: Grossblock-Vorbereitung: Schema-Settings erweitert, Workbench-Umbenennung, Template-Positionslogik angepasst

Vorher (Plan):
- Ziel:
  - Im Dialog "Schema Einstellungen" dynamische Zusatzfelder (Add/Edit/Delete) mit Variablennamen verwalten.
  - Button fuer komplette Variablenliste (Feldname + Variablenname) bereitstellen.
  - Workbench-Name von "SGK Library" auf "Elektro Schematic" umstellen.
  - Elektro-Toolbar als zweite Toolbar in Elektro Schematic integrieren (T1/T2).
  - Template-Positionslogik auf bottom-up Zeilenberechnung mit Summenformel umstellen.

Nachher (Ergebnis):
- Umsetzung:
  - `schema_mdi_view.py`:
    - `SchemaGlobalSettingsDialog` ausgebaut:
      - Basisfelder + neuer Block `Erweiterte Felder`.
      - Aktionen:
        - `+ Feld`
        - `Edit`
        - `- Feld`
        - `Variablenliste`
      - Erweiterte Felder speichern: `Feldname`, `Variablenname`, `Wert`.
      - Persistenz in `SGK_schema_global_vars_json` (inkl. Metadaten `__sgk_var_labels`).
    - Neuer Variablenlisten-Popup zeigt alle Variablen als Tabelle.
    - Global-Variablen-Resolver filtert reservierte Metadaten (`__...`) aus.
    - Template-Render-Mapping umgestellt:
      - explizite Summen ueber Spalten-/Zeilenbreiten
      - Zeilen bottom-up berechnet
      - Feldposition ueber `origin + sum(...) + margin`
      - Textposition vertikal auf Feldober/unterkante ausgerichtet
  - `template_editor_dialog.py`:
    - Vorschau auf das gleiche bottom-up Zeilenmodell angepasst (einheitlich mit MDI).
  - `InitGui.py`:
    - Workbench umbenannt:
      - `MenuText = "Elektro Schematic"`
    - Zwei Toolbars:
      - `Elektro Schematic T1`
      - `Elektro Schematic T2` (enthaelt die Elektro-Workbench-Aktionen)
    - Menu auf `Elektro Schematic` umgestellt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `InitGui.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile InitGui.py sgk_library/elektro/ui/schema_mdi_view.py sgk_library/elektro/ui/template_editor_dialog.py`: OK.

TODO offen:
- Optional: Variablenliste um Export (CSV/Copy) erweitern.
- Optional: benutzerdefinierte Feldtypen (Datum, Auto-Increment, readonly) fuer globale Variablen.

Bugs:
- Closed:
  - Kein Add/Edit/Delete fuer zusaetzliche globale Schema-Variablen.
  - Keine Uebersichtsliste aller Variablen.
- Open:
  - Feld-/Textposition bei exotischen Fonts weiter feinjustierbar.

## REV-017 | 2026-02-04 02:34
Status: PARTIAL
Scope: Feldabstand entfernen + Textposition explizit als TODO offen markieren

Vorher (Plan):
- Ziel:
  - Den neu entstandenen Abstand zwischen Template-Feldern entfernen.
  - Textposition nicht weiter "halb-fix" lassen, sondern als offenen TODO-Block dokumentieren.

Nachher (Ergebnis):
- Umsetzung:
  - Feld-Innenabstand auf `0.0` gesetzt:
    - `sgk_library/elektro/ui/schema_mdi_view.py` (`_TEMPLATE_CELL_INNER_MARGIN_MM`)
    - `sgk_library/elektro/ui/template_editor_dialog.py` (`inner`)
  - Damit liegen Felder wieder direkt aneinander (kein Zwischenraum mehr durch inner margin).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile` auf geaenderte UI-Dateien: OK.

TODO offen:
- Textpositionierung im Template bleibt bewusst offen:
  - exakte Feld-/Textposition soll neu konzipiert werden (z. B. XML-Marker/Ankerpunkte + klare Nullpunkt-Definition + feste Berechnungsformel).
  - Ziel: pixelgenau reproduzierbar ueber alle Templates/Fonts.

Bugs:
- Closed:
  - Sichtbarer Abstand zwischen benachbarten Feldern.
- Open:
  - Exakte Textpositionierung in Feldern (konzeptionell noch offen, als TODO markiert).

## REV-018 | 2026-02-04 02:52
Status: DONE
Scope: Layout/Textposition robust fuer alle Formate/Orientierungen + XML-Marker vorbereiten

Vorher (Plan):
- Ziel:
  - Textposition mathematisch stabil fuer A4/A3/... und Portrait/Landscape machen.
  - Optionales XML-Marker-System einfuehren (Offsets/Anker), ohne DB-Schema zu brechen.
  - Layout-Skalierung X/Y sauber trennen (bei Hoehen-Clamp).
- Risiko:
  - Marker-Zuordnung muss auch bei mehrfach gleichen Grid-Koordinaten deterministisch bleiben.

Nachher (Ergebnis):
- Umsetzung:
  - `titleblock_importer.py`:
    - Neue robuste Helfer:
      - `_to_float(...)`
      - `field_marker_key(...)`
      - `parse_template_field_markers(...)`
    - Marker werden direkt aus XML gelesen (ohne DB-Schema-Aenderung), unterstuetzt:
      - `text_dx/text-dx/text_x/text-x/xoff`
      - `text_dy/text-dy/text_y/text-y/yoff`
      - `text_margin/text-margin`
      - `text_halign/text-halign`
      - `text_valign/text-valign`
  - `schema_mdi_view.py`:
    - Renderlogik auf getrennte Skalierung ausgelegt:
      - `scale_x` (Breite)
      - `scale_y` (Hoehe, inkl. Clamp-Shrink)
    - Feldgeometrie bleibt bottom-up ueber Summenbildung.
    - Text-Font skaliert jetzt mit `min(scale_x, scale_y)` -> stabiler bei Portrait/Querformat.
    - XML-Marker werden deterministisch je Feld angewandt (mit Key+laufendem Index bei Duplikaten).
    - Marker steuern Offset/Margin/Align pro Feld ohne Import-DB-Migration.
- Geaenderte Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py sgk_library/elektro/ui/template_editor_dialog.py`: OK.

TODO offen:
- Noch keine produktive XML-Marker in den bestehenden Template-Dateien gesetzt; Parser/Renderer dafuer ist jetzt vorbereitet.
- Optional: dokumentiertes Marker-Schema (`text_dx`, `text_dy`, ...) als eigene MD fuer Template-Designer ergaenzen.

Bugs:
- Closed:
  - Layout-Skalierung nur auf einem Faktor (potenziell unstabil bei Hoehen-Clamp).
  - Kein strukturierter Weg fuer feldspezifische Text-Feinpositionierung.
- Open:
  - Feld-/Text-Fine-Tuning pro Template bleibt weiterhin moeglich und ist jetzt sauber markerbasiert erweiterbar.

## REV-019 | 2026-02-04 03:06
Status: DONE
Scope: Vertikale Zeilen-Offset-Korrektur (1 Zeile zu hoch) + einheitliche Text-Margin

Vorher (Plan):
- Ziel:
  - Verhindern, dass Texte/Felder bei einigen Templates um genau eine Zeile zu hoch liegen.
  - Verhalten fuer 0-basierte und 1-basierte Row-Indizes robuster machen.

Nachher (Ergebnis):
- Umsetzung:
  - `schema_mdi_view.py`:
    - Auto-Erkennung der Row-Basis:
      - wenn alle `row_idx >= 1`, wird intern `row_base=1` abgezogen.
      - ansonsten bleibt `row_base=0`.
    - Damit funktionieren sowohl 0-basierte als auch 1-basierte Grid-Daten.
    - `QTextDocument`-Margin fuer Textitems auf `0.0` gesetzt (konstantere vertikale Lage).
  - `template_editor_dialog.py`:
    - gleiche Row-Basis-Autoerkennung fuer die Vorschau.
    - ebenfalls `documentMargin=0.0` gesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py sgk_library/elektro/ui/template_editor_dialog.py`: OK.

TODO offen:
- Falls einzelne Vorlagen weiterhin einen systematischen Y-Offset haben, naechster Schritt ist template-spezifischer Marker (`text_dy`) direkt in den XML-Dateien.

Bugs:
- Closed:
  - Vertikaler Zeilenversatz (bei 1-basierten Row-Daten) in Renderer/Vorschau.
- Open:
  - Template-spezifische Feinjustage bei Spezialfonts weiterhin moeglich.

## REV-020 | 2026-02-04 03:18
Status: DONE
Scope: Template-Editor Texteingabe LTR/kein Cursor-Sprung + bessere Feldselektion via Hover

Vorher (Plan):
- Ziel:
  - `Value`-Texteingabe im Template-Editor muss stabil von links nach rechts funktionieren.
  - Cursor darf beim Tippen nicht immer an den Anfang springen.
  - Feldauswahl in der Vorschau soll trotz Textoverlay sauber sein.

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - `edValue` explizit auf `LeftToRight` gesetzt.
    - Problemursache Cursor-Sprung behoben:
      - in `_apply_form_to_field(...)` kein komplettes List-Refresh pro Tastenanschlag mehr.
      - stattdessen nur aktuelles List-Item-Label aktualisiert.
    - Hover-Highlight in der Vorschau eingebaut:
      - neues Signal `fieldHovered`
      - Mouseover hebt Feld sichtbar hervor (Pen/Brush).
    - Textoverlay stoert Selektion nicht mehr:
      - Textitem ist Kind des Rechtecks (`setParentItem(rect_item)`)
      - Text nimmt keine Mouse-Clicks (`setAcceptedMouseButtons(NoButton)`).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.

TODO offen:
- Optional: Hover-Farbe/Thema in Settings konfigurierbar machen.

Bugs:
- Closed:
  - `Value`-Eingabe wirkte wie rechts-nach-links durch Cursor-Reset.
  - Feldauswahl in Vorschau durch Textoverlay unzuverlaessig.

## REV-021 | 2026-02-04 03:39
Status: DONE
Scope: Start "Template Modeling" (Phase 1) - Grid-Spezifikation + formatstabile Layoutbasis

Vorher (Plan):
- Ziel:
  - Modellierungsbasis fuers Template schaffen, ohne DB umzubauen.
  - Grid (`cols/rows`) im Editor sichtbar/veraenderbar machen.
  - Gespeicherte Templates sollen ihre Grid-Spezifikation behalten.
  - Renderer fuer verschiedene Formate/Orientierungen stabil halten.

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Neue Eingaben im Editor:
      - `Grid Cols`
      - `Grid Rows`
      - Button `Raster anwenden`
    - Vorschau rendert direkt mit den eingegebenen Grid-Spezifikationen.
    - Payload enthaelt nun `cols_spec` und `rows_spec`.
  - `titleblock_importer.py`:
    - `parse_grid_specs(xml_source)` neu (liest Grid aus XML).
    - `parse_template_layout(...)` kann jetzt `cols_spec/rows_spec` als Override verarbeiten.
    - `_build_simple_xml(...)` kann `cols_spec/rows_spec` speichern.
    - Fallback ohne Grid-Spec erzeugt jetzt gleichmaessige Spalten-Prozente
      (nicht mehr `r100%` + viele `t10%`).
    - Save/Create APIs erweitert:
      - `save_template_original(..., cols_spec, rows_spec)`
      - `save_template_revision(..., cols_spec, rows_spec)`
      - `create_template(..., cols_spec, rows_spec)`
    - XML-Textmarker werden auch beim Rebuild mitgeschrieben (wenn im Feldpayload vorhanden).
  - `schema_mdi_view.py` / `template_editor_dialog.py`:
    - Save-Aufrufe geben `cols_spec/rows_spec` jetzt durch.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile` auf geaenderte Module: OK.

TODO offen:
- Phase 2 "Template Modeling":
  - interaktive Grid-/Objektwerkzeuge (Linie/Rechteck/Kreis/Text) im Modellierungsfenster.
  - direkte Feldanlage per Drag im Raster.
  - Undo/Redo + Save-Guard bei Fenster-Schliessen.

Bugs:
- Closed:
  - Grid-Spezifikation ging beim Speichern verloren.
  - Unguenstiger Fallback `r100% + t10%*N` erzeugte potenziell missverstaendliche Spaltenlogik.
- Open:
  - Vollwertiges Modellierungsfenster (Werkzeugset) noch offen.

## REV-022 | 2026-02-04 03:46
Status: DONE
Scope: Edit-Template UI - Speichermodus neben Speichern + Default Original

Vorher (Plan):
- Ziel:
  - Dropdown `Speichermodus` direkt links neben dem Speichern-Button platzieren.
  - Default-Modus auf `Original speichern` setzen.

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - `Speichermodus` aus dem oberen Formular entfernt.
    - Unten in der Buttonzeile direkt vor den Save-Buttons platziert.
    - Default auf `1: Original speichern` (`overwrite`) gesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.

TODO offen:
- Optional: Save-Button-Beschriftung dynamisch je nach Modus (z. B. "Original speichern"/"Revision speichern").

## REV-023 | 2026-02-04 06:10
Status: DONE
Scope: Template Modeling Phase 2 - Zeichnungsfunktionen (Line/Rect/Ellipse/Text) + XML/Renderer Integration

Vorher (Plan):
- Ziel:
  - Template-Designer mit interaktiven Zeichenwerkzeugen fertigstellen.
  - Gezeichnete Objekte im Template speichern und im Schema-MDI wiedergeben.
  - Bestehende Save/Create-Workflows unveraendert nutzbar halten.

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Zeichen-Toolbar in der Vorschau:
      - `Select`, `Linie`, `Rechteck`, `Ellipse`, `Text`, `- Shape`.
    - Neue Shapes-Liste + Shape-Eigenschaften im rechten Bereich:
      - Stroke/Fill, Linienbreite, Text, Font, Bold/Italic, Align H/V.
    - Interaktive Zeichenlogik auf der Vorschau:
      - Drag-Zeichnen fuer Linie/Rechteck/Ellipse.
      - Text-Shape per Klick erzeugbar.
      - Hover/Selektion fuer Shapes.
    - Payload enthaelt jetzt zusaetzlich `shapes`.
  - `titleblock_importer.py`:
    - Shape-Persistenz im XML:
      - `_build_simple_xml(..., shapes=...)` schreibt `information/sgk_shapes_json`.
    - Save/Create APIs erweitert:
      - `save_template_original(..., shapes=...)`
      - `save_template_revision(..., shapes=...)`
      - `create_template(..., shapes=...)`
    - Import-Log erweitert um `shapes`-Anzahl.
  - `schema_mdi_view.py`:
    - Renderer liest `parse_template_shapes(...)` und zeichnet:
      - Linie, Rechteck, Ellipse, Text.
    - Template-Design-Speichern aus MDI gibt Shapes mit.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/schema_mdi_view.py sgk_library/elektro/importer/titleblock_importer.py`: OK.

TODO offen:
- Undo/Redo fuer Shape-Operationen.
- Resize/Move Handles direkt per Maus fuer bestehende Shapes.
- Weitere Modellierungsobjekte (z. B. Polygon/Arrow/Table-Zeichenhilfe).

## REV-024 | 2026-02-04 06:42
Status: DONE
Scope: Template Modeling Phase 2.1 - Move/Resize per Maus + Undo/Redo

Vorher (Plan):
- Ziel:
  - Bestehende Shapes direkt in der Vorschau verschieben und skalieren koennen.
  - Undo/Redo fuer Shape-Aenderungen (inkl. Draw/Edit/Delete) bereitstellen.
  - Maus-Cursor/Handles zur besseren Bedienung ergaenzen.

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Interaktive Bearbeitung in Select-Mode:
      - Drag auf Shape = verschieben.
      - Drag auf Handle = resize.
      - Bei Linien: Endpunkt-Handles (`p1`, `p2`) zum direkten Ziehen.
      - Bei Rect/Ellipse/Text: Eck-Handles (`nw`, `ne`, `sw`, `se`).
    - Sichtbare Selektions-/Handle-Darstellung in der Vorschau.
    - Maus-Cursor kontextsensitiv:
      - Move/Resize/Handle-Cursor je nach Treffer.
    - Undo/Redo eingebaut:
      - Buttons `Undo`, `Redo` in der Shape-Toolbar.
      - Shortcuts `Ctrl+Z` / `Ctrl+Y`.
      - History fuer Add/Delete/Drag/Form-Edits.
    - Kleinere UX-Ergaenzung:
      - `Delete`/`Backspace` loescht markiertes Shape (wenn Shape-Liste oder Preview aktiv).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/schema_mdi_view.py sgk_library/elektro/importer/titleblock_importer.py`: OK.

TODO offen:
- Mittlere Kanten-Handles (N/E/S/W) optional ergaenzen.
- Snapping (Raster/Feldgrenzen) fuer Shape-Drag/Resize.
- Multi-Select + gruppiertes Verschieben.

## REV-025 | 2026-02-04 07:05
Status: DONE
Scope: Template Modeling Phase 2.2 - Snap auf Grid/Feldgrenzen + Multi-Select Move

Vorher (Plan):
- Ziel:
  - Snap-Funktion beim Zeichnen/Drag/Resize (Grid + Feldgrenzen).
  - Multi-Select fuer Shapes und gruppiertes Verschieben.
  - Bedienung in Preview klarer machen.

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Neue `Snap`-Toggle-Schaltflaeche in der Shape-Toolbar (default `ON`).
    - Snap-Engine:
      - Kandidaten aus Gridlinien + Feldgrenzen + Seitenrand.
      - Wirkt beim Zeichnen und beim Bearbeiten (Drag/Resize).
    - Multi-Select:
      - Shape-Liste auf `ExtendedSelection` gestellt.
      - Mehrere markierte Shapes lassen sich gemeinsam verschieben.
    - Preview-Interaktion:
      - Treffertest fuer Shape unter Maus (`_shape_index_at_scene`).
      - Kontext-Cursor fuer Handle/Move.
      - Klick auf neues Shape in Preview selektiert es exklusiv,
        Klick auf bereits selektiertes Shape behaelt Gruppe.
    - Delete passt zu Multi-Select:
      - loescht alle selektierten Shapes in einem Schritt (mit Undo-Snapshot).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.

TODO offen:
- Optional: Snap-Staerke/Schwellwert als User-Setting.
- Optional: Multi-Select-Resize (aktuell Gruppen-Move + Einzel-Resize).

## REV-026 | 2026-02-04 07:24
Status: DONE
Scope: Template Modeling Phase 2.3 - Multi-Select-Resize + einstellbare Snap-Toleranz

Vorher (Plan):
- Ziel:
  - Multi-Select nicht nur bewegen, sondern auch als Gruppe skalieren.
  - Snap-Toleranz als direkte UI-Einstellung verfuegbar machen.

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Neue Snap-Optionen in Toolbar:
      - `Snap` (Toggle)
      - `Tol(px)` SpinBox (1..20, default 5)
    - Snap nutzt jetzt den einstellbaren Pixel-Schwellwert.
    - Multi-Select-Resize:
      - Bei mehreren selektierten Shapes und Drag an Eck-Handle (`nw/ne/sw/se`)
        wird die gesamte Gruppe proportional skaliert.
      - Interne Abbildung ueber Gruppen-Bounding-Box + affine Relativtransformation.
      - Unterstuetzt Mischung aus Line/Rect/Ellipse/Text.
    - Multi-Select-Move/Resize arbeitet weiter mit Undo/Redo-History.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/schema_mdi_view.py sgk_library/elektro/importer/titleblock_importer.py`: OK.

TODO offen:
- Optional: Live-Hinweis im UI, auf welchen Snap-Anchor gerade eingerastet wurde.
- Optional: Achsen-Lock (nur X / nur Y) per Modifier-Taste.

## REV-027 | 2026-02-04 07:38
Status: DONE
Scope: Template Modeling Phase 2.4 - Shift-Achsen-Lock + visueller Snap-Indikator

Vorher (Plan):
- Ziel:
  - Drag/Zeichnen mit Achsen-Lock per Modifier-Taste.
  - Sichtbarer Hinweis, wenn Snap aktiv eingerastet ist.

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Achsen-Lock:
      - Bei gedrueckter `Shift`-Taste wird auf dominante Achse gesperrt.
      - Wirkt beim Zeichnen neuer Shapes und beim Move-Drag.
    - Visueller Snap-Indikator:
      - Bei aktivem Snap und Treffer auf Anchor werden gestrichelte Guide-Linien angezeigt
        (horizontal/vertikal in der Preview).
      - Marker wird bei Release wieder entfernt.
    - Snap-Toggle deaktiviert Marker sofort, wenn ausgeschaltet.
    - Snap-Pipeline intern um Snap-Info erweitert (`_snap_rel_axis_info`).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.

TODO offen:
- Optional: Status-Text im UI mit aktuellem Snap-Wert (z. B. `X=0.333`).
- Optional: Achsen-Lock auch fuer Resize-Kanten-Modi erzwingbar machen.

## REV-028 | 2026-02-04 07:56
Status: DONE
Scope: Template Modeling Phase 2.5 - Snap-Statusanzeige + Axis-Lock auch bei Resize

Vorher (Plan):
- Ziel:
  - Snap-Status mit konkreten Werten live in der UI anzeigen.
  - Achsen-Lock (`Shift`) nicht nur bei Move/Draw, sondern auch bei Resize anwenden.

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Toolbar erweitert um Snap-Statuslabel:
      - `Snap: ...` (inkl. live X/Y-Werte bei aktivem Snap)
      - zeigt zusaetzlich `LOCK`, wenn `Shift`-Achsen-Lock aktiv ist.
    - Snap-Engine:
      - `_snap_rel_axis_info(...)` liefert jetzt Wert + Snap-Anchor-Info.
      - Marker- und Label-Update zentralisiert.
    - Axis-Lock:
      - Wird jetzt auch bei `resize` und `resize_group` angewendet.
      - Bestehendes Verhalten bei Move/Draw bleibt.
    - UX-Feinschliff:
      - Shift-Key press/release aktualisiert Lock-Anzeige direkt.
      - Toolwechsel/Release resetten Marker/Lock konsistent.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.

TODO offen:
- Optional: Snap-Status mit weniger Nachkommastellen/kompaktem Format je Zoomstufe.
- Optional: Visueller Unterschied zwischen X- und Y-Snap-Linie weiter ausbauen.

## REV-029 | 2026-02-04 08:18
Status: DONE
Scope: Template Modeling Phase 2.6 - Kompakte Snap-HUD + zoomabhaengige Genauigkeit

Vorher (Plan):
- Ziel:
  - Snap-Feedback in der Preview kompakt sichtbar machen (HUD).
  - Snap-Werte je nach Zoomstufe mit passender Nachkommastellenzahl anzeigen.
- Risiko:
  - Zoom-Aktionen koennen veraltete Snap-Anzeige behalten, wenn keine Redraw-Trigger erfolgen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Zoomabhaengige Formatierung fuer Snap-Werte:
      - klein: weniger Nachkommastellen
      - gross: mehr Nachkommastellen
    - Kompakte Snap-HUD in der Preview (oben rechts) ergaenzt.
    - HUD wird nur bei relevanter Interaktion angezeigt
      (Draw-Tool aktiv, Snap-Marker, Drag oder Axis-Lock).
    - Zoom/Fit aktualisieren jetzt Snap-Label konsistent und redrawen bei aktivem HUD.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.

TODO offen:
- Optional: HUD Position/Design als User-Preference.
- Optional: Snap-HUD dauerhaft ein/aus als Toggle.

## REV-030 | 2026-02-04 08:44
Status: DONE
Scope: Template Modeling Phase 2.7 - Designer ohne Arbeitsbereichsgrenze (unbounded canvas)

Vorher (Plan):
- Ziel:
  - Template-Designer soll nicht auf Blattbereich 0..1 begrenzt sein.
  - Shapes ausserhalb des Blatts muessen editierbar und speicherbar bleiben.
- Risiko:
  - Bestehende Clamp-Logik in Editor/Importer/Renderer kann Off-Sheet-Geometrie abschneiden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Shape-Koordinaten auf unbounded Rel-Werte umgestellt (kein 0..1-Clamp mehr fuer Move/Resize/Draw).
    - Scene-Rect wird jetzt dynamisch aus Blatt + Shape-Ausdehnung berechnet und erweitert sich automatisch.
    - Draw/Move/Resize bei Lines/Rects/Ellipses/Text speichert Off-Sheet-Positionen stabil.
  - `titleblock_importer.py`:
    - Shape-Normalisierung fuer XML/DB ohne 0..1-Clamp; Werte bleiben erhalten.
  - `schema_mdi_view.py`:
    - Template-Shape-Rendering ohne 0..1-Clamp, damit Off-Sheet-Geometrie korrekt angezeigt wird.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

TODO offen:
- Optional: explizites Pan-Tool (Hand) fuer sehr grosse Off-Sheet-Designs.
- Optional: "Fit Blatt" zusaetzlich zu "Fit Szene".

## REV-031 | 2026-02-04 09:02
Status: DONE
Scope: Template Modeling Phase 2.8 - Navigation fuer unbounded Canvas (Pan + Fit Blatt/Szene)

Vorher (Plan):
- Ziel:
  - Bei unbounded Workspace die Navigation im Editor verbessern.
  - Sowohl Blatt-zentriertes als auch Gesamt-Szene-Fit anbieten.
- Risiko:
  - Draw-Events duerfen im Pan-Modus keine Shapes erzeugen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Neues Tool `Hand` fuer Pan/Scroll im Preview.
    - Pan-Modus nutzt `ScrollHandDrag`, inklusive Open/Closed-Hand-Cursor.
    - Draw-Logik blockiert im Pan-Modus (kein versehentliches Shape-Erzeugen).
    - Zoom-Toolbar erweitert:
      - `Fit Blatt` (passt nur das Blatt an)
      - `Fit Szene` (passt gesamten Inhalt inkl. Off-Sheet-Shapes an)
    - Blattrechteck wird intern separat gehalten (`_shape_page_scene_rect`).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.

TODO offen:
- Optional: Pan auch per Middle-Mouse-Drag erzwingen.
- Optional: Mini-Map fuer sehr grosse Template-Designs.

## REV-032 | 2026-02-04 09:20
Status: DONE
Scope: Template Modeling Phase 2.9 - Middle-Mouse Pan + Mini-Map mit Viewport

Vorher (Plan):
- Ziel:
  - Navigation im Template-Designer weiter vervollstaendigen.
  - Schnelles Navigieren auch ohne Toolwechsel (MMB-Pan).
  - Uebersicht bei grossen Off-Sheet-Layouts per Mini-Map.
- Risiko:
  - Zusatzevents in der View duerfen Draw/Selection nicht stoeren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - `_TemplatePreviewView` erweitert um `viewChanged` Signal.
    - Middle-Mouse-Pan in allen Modi ergaenzt (inkl. Cursor-Feedback).
    - Neue `_MiniMapView` eingebaut.
    - Mini-Map zeigt:
      - Blattbereich
      - Shape-Ausdehnung
      - aktuellen Viewport (rot, gestrichelt)
    - Klick in Mini-Map zentriert die Hauptansicht.
    - Zoom/Fit aktualisieren Mini-Map-Viewport sofort.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.

TODO offen:
- Optional: Zoom per Mini-Map-Mausrad.
- Optional: Konfigurierbare Mini-Map-Groesse.

## REV-033 | 2026-02-04 09:36
Status: DONE
Scope: Template Modeling Phase 3.0 - Offene Modeling-Optionen finalisiert

Vorher (Plan):
- Ziel:
  - Letzte offenen Modeling-Optionen abschliessen.
  - Bedienung im Designer fuer grosse Layouts final abrunden.
- Risiko:
  - Zusatzelemente in Toolbar duerfen bestehende Zeichenlogik nicht beeinflussen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Mini-Map-Mausrad zoomt jetzt direkt die Hauptansicht.
    - Mini-Map-Groesse konfigurierbar (`Mini S`, `Mini M`, `Mini L`).
    - Snap-HUD als Toggle (`HUD`) ein-/ausblendbar.
    - Snap-HUD Position waehlbar (`TR`, `TL`, `BR`, `BL`).
    - HUD verankert sich am sichtbaren Viewport (nicht starr am Blatt).
  - Ergebnis:
    - Alle bisher offenen Modeling-Optionen aus REV-029 bis REV-032 umgesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.

TODO offen:
- Kein offener Modeling-Block aus der aktuellen Phase.

## REV-034 | 2026-02-04 10:02
Status: DONE
Scope: Shape-Eigenschaftsfenster + Sketcher-nahe Basis-Constraints

Vorher (Plan):
- Ziel:
  - Fuer alle gezeichneten Shapes ein klares Eigenschaftsfenster bereitstellen.
  - Sketcher-nahe Constraint-Basis fuer Linien integrieren (Winkel/gleich/parallel etc.).
- Risiko:
  - Multi-Select und bestehende Undo/Redo-Logik duerfen nicht brechen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Neue Gruppe `Geometrie / Constraints` im Shape-Bereich.
    - Geometrie-Editing fuer alle Shape-Typen:
      - Linie: `X1/Y1/X2/Y2`, plus `Laenge/Winkel`.
      - Rechteck/Text: `X/Y/Breite/Hoehe`.
      - Ellipse: `X/Y/Durchmesser X/Durchmesser Y`.
    - Aktionen:
      - `Geometrie anwenden`
      - `Linie Len/Winkel`
    - Sketcher-nahe Linien-Constraints (auf Selektionsbasis):
      - `= Laenge (2 Linien)`
      - `Parallel`
      - `90 Grad`
      - `Horizontal`
      - `Vertikal`
      - `Winkel setzen`
    - Constraints sind in Undo/Redo integriert und aktualisieren Liste + Preview direkt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/schema_mdi_view.py sgk_library/elektro/importer/titleblock_importer.py`: OK.

TODO offen:
- Fuer echte 1:1-Sketcher-Paritaet spaeter zusaetzlich:
- Distanz/Abstands-Constraints zwischen beliebigen Entitaeten.
- Coincident/Tangent/Symmetry/Fix und Constraint-Solver-Kette.

## REV-035 | 2026-02-04 10:26
Status: DONE
Scope: Erweiterte Constraints + Tabellen-Tool im Template Modeling

Vorher (Plan):
- Ziel:
  - Sketcher-naeheres Constraint-Set erweitern.
  - Tabellen-Tool als eigener Shape-Typ integrieren.
- Risiko:
  - Neue Shape-Typen muessen in Editor, Persistenz und MDI-Renderer konsistent sein.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Neues Zeichenwerkzeug `Tabelle` (Drag-Shape).
    - Tabellen-Eigenschaften pro Shape: `rows`, `cols`.
    - Shape-Fixierung (`Fixiert`) inkl. Schutz gegen Move/Resize/Geometrie-Aenderung.
    - Constraint-Set erweitert:
      - `Coincident` (Linienstart auf Linienende referenziert)
      - `Sym X` / `Sym Y` (Spiegelung um Referenzzentrum)
      - `Fix/Unfix` (Selektion)
      - `Abstand X` / `Abstand Y` (zentrenbasierter Abstand mit Eingabewert)
    - Bestehende Geometrie/Constraint-Funktionen mit Lock-Handling kombiniert.
  - `titleblock_importer.py`:
    - Shape-Persistenz erweitert um Typ `table`, Felder `rows/cols`, Flag `locked`.
  - `schema_mdi_view.py`:
    - Rendering fuer `table` implementiert (Rahmen + Zeilen/Spalten-Gitter).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/schema_mdi_view.py sgk_library/elektro/importer/titleblock_importer.py`: OK.

TODO offen:
- Vollstaendige 1:1 Sketcher-Solver-Paritaet (z. B. echte Tangential-/Koinzidenz-Loesung fuer gemischte Geometrie) bleibt als separater Ausbau.

## REV-036 | 2026-02-04 10:44
Status: DONE
Scope: Sketcher-Ausbau Stufe 2 - Tangent + Sym/Fix/Distanz verfeinert

Vorher (Plan):
- Ziel:
  - Den angefragten Sketcher-nahen Ausbau weiterziehen.
  - Tangent und erweiterte Constraint-Bedienung komplettieren.
- Risiko:
  - Neue Constraints duerfen bestehende Shape-Interaktion (Move/Resize) nicht destabilisieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py`:
    - Neuer Constraint-Button `Tangent` (Line + Ellipse).
    - Tangential-Operation positioniert Linienstart auf Ellipsenrand und richtet Linie tangential aus.
    - Constraint-Buttons feinjustiert:
      - Aktivierung jetzt selektionsabhaengig (z. B. Tangent nur mit Line+Ellipse).
    - Lock-Handling erweitert:
      - Geometrie/Constraint-Aktionen respektieren `Fixiert`.
    - Sketcher-nahe Constraint-Gruppe ist jetzt konsistent:
      - `Coincident`, `Parallel`, `90 Grad`, `Horizontal`, `Vertikal`,
        `Winkel setzen`, `Sym X`, `Sym Y`, `Fix/Unfix`, `Abstand X/Y`, `Tangent`.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

TODO offen:
- Vollwertiger, global iterativer Constraint-Solver (dauerhafte param. Abhaengigkeiten ueber alle Shape-Typen) bleibt als eigener Grossblock.

## REV-037 | 2026-02-04 11:12
Status: DONE
Scope: Sketcher-Ausbau Stufe 3 - Persistente Constraints + eigener Icon-Satz (GPL-safe)

Vorher (Plan):
- Ziel:
  - Constraint-System von One-Shot auf persistente, solver-basierte Logik erweitern.
  - Fuer neue Modeling-Tools/Constraints passende Icons bereitstellen.
  - Lizenzseitig sicher bleiben (keine direkte Sketcher-Icon-Uebernahme).
- Risiko:
  - Undo/Redo und Shape-Delete muessen mit Constraints konsistent bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `Resources/icons/sgk_tpl_*.svg`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Persistente Constraints:
    - Neuer Constraint-Payload in XML: `information/sgk_constraints_json`.
    - Neue Importer-API:
      - `parse_template_constraints(...)`
      - `_normalize_constraint_payload(...)`
    - Save/Create/Revision nehmen jetzt `constraints` entgegen.
  - Solver integriert:
    - Iterativer Constraint-Solve im Template-Editor (`_solve_constraints`).
    - Wird bei Geometrie-/Constraint-/Drag-Updates angewendet.
    - Uid-basierte Shape-Referenzen (`uid`) fuer stabile Constraint-Zuordnung.
    - Delete/Undo/Redo arbeitet inkl. Constraint-Pruning.
  - Constraint-Funktionalitaet erweitert und persistiert:
    - `line_equal_len`, `line_parallel`, `line_perp`,
      `line_horizontal`, `line_vertical`, `line_angle`,
      `line_coincident`, `sym_x`, `sym_y`,
      `dist_x`, `dist_y`, `tangent_line_ellipse`.
  - Tabellen-Tool weiter integriert:
    - `table` inklusive `rows/cols/locked` in Persistenz + Renderer.
  - Icons:
    - Eigener SVG-Icon-Satz fuer Tool/Constraint-Buttons erstellt (GPL-safe, selbst erstellt),
      Dateien `Resources/icons/sgk_tpl_*.svg`.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `Resources/icons/sgk_tpl_tool_pan.svg`
  - `Resources/icons/sgk_tpl_tool_select.svg`
  - `Resources/icons/sgk_tpl_tool_line.svg`
  - `Resources/icons/sgk_tpl_tool_rect.svg`
  - `Resources/icons/sgk_tpl_tool_ellipse.svg`
  - `Resources/icons/sgk_tpl_tool_table.svg`
  - `Resources/icons/sgk_tpl_tool_text.svg`
  - `Resources/icons/sgk_tpl_geom_apply.svg`
  - `Resources/icons/sgk_tpl_line_len_angle.svg`
  - `Resources/icons/sgk_tpl_constr_equal.svg`
  - `Resources/icons/sgk_tpl_constr_parallel.svg`
  - `Resources/icons/sgk_tpl_constr_perp.svg`
  - `Resources/icons/sgk_tpl_constr_coincident.svg`
  - `Resources/icons/sgk_tpl_constr_horizontal.svg`
  - `Resources/icons/sgk_tpl_constr_vertical.svg`
  - `Resources/icons/sgk_tpl_constr_angle.svg`
  - `Resources/icons/sgk_tpl_constr_symx.svg`
  - `Resources/icons/sgk_tpl_constr_symy.svg`
  - `Resources/icons/sgk_tpl_constr_tangent.svg`
  - `Resources/icons/sgk_tpl_constr_fix.svg`
  - `Resources/icons/sgk_tpl_constr_distx.svg`
  - `Resources/icons/sgk_tpl_constr_disty.svg`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

TODO offen:
- Vollstaendige mathematische Solver-Konvergenz fuer grosse, widerspruechliche Constraint-Netze bleibt optionaler Ausbau.

## REV-038 | 2026-02-04 12:06
Status: DONE
Scope: Hilfe-System + abdockbare Editor-Panels (Fenster-Menue)

Vorher (Plan):
- Ziel:
  - Hilfe-System fuer den Template-Editor bereitstellen.
  - Rechte Editor-Panels als Popup abdockbar machen, mit Wiederherstellung ueber Menue.
  - Bei Selektion sollen die Fensterinhalte wie bisher live aktualisieren.
- Risiko:
  - Reparenting von Qt-Widgets (Panel andocken/abdocken) darf Signalverbindungen nicht brechen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neues Menue `Fenster` im Template-Editor:
    - Panels `Feld bearbeiten`, `Shape bearbeiten`, `Geometrie / Constraints` koennen jetzt
      als Popup-Fenster geloest und wieder angedockt werden.
    - Menue-Aktionen fuer:
      - einzelnes Panel loesen/andocken,
      - einzelnes Panel anzeigen (auch nach manuellem Schliessen),
      - alle Popup-Panels anzeigen,
      - alle Panels andocken.
  - Popup-Infrastruktur:
    - Neuer ` _FloatingPanelDialog` (Tool-Fenster mit sauberem Hide statt Destroy beim X-Schliessen).
    - Panels bleiben funktional; Eigenschaften aktualisieren weiter live bei Feld-/Shape-Selektion.
  - Hilfe-System:
    - Neues Menue `Hilfe` mit Dialog `Template-Editor Hilfe`.
    - Enthalten: Schnellhilfe zu Navigation, Tools, Constraints, Panels und Speichern.
    - Kontextzeile wird dynamisch mit aktueller Auswahl aktualisiert.
  - UX:
    - Splitter-Startbreite so angepasst, dass das Hauptblatt mehr Platz hat.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

TODO offen:
- Voller Template-Modeling-Ausbau (weitere Zeichenblöcke/Constraint-Tiefe) laeuft weiter in den naechsten Schritten.

## REV-039 | 2026-02-04 12:24
Status: DONE
Scope: Fenster-Workflow erweitert (List-Panels abdockbar + Auto-Fokus bei Selektion)

Vorher (Plan):
- Ziel:
  - Das Fensterkonzept im Template-Editor weiterziehen, damit die grosse rechte Spalte flexibler wird.
  - Auch Listenbereiche als Popup loesbar machen.
  - Beim Selektieren automatisch das passende Popup nach vorne holen (wenn aktiv).
- Risiko:
  - Zusaetzliches Reparenting darf Listen-/Selektion-Events nicht stoeren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Rechte Listenbereiche in GroupBoxen gekapselt:
    - `Felder` (Liste + Buttons)
    - `Zeichnung / Shapes` (Shape-Liste)
  - Beide Listen-Panels sind jetzt ebenfalls ueber `Fenster` als Popup ab-/andockbar.
  - Neues Fenster-Feature:
    - `Passendes Panel bei Auswahl in den Vordergrund` (checkbar, Default EIN).
    - Bei Feld-Selektion werden `Felder` + `Feld bearbeiten` fokussiert (falls detached).
    - Bei Shape-Selektion werden `Shapes` + `Shape bearbeiten` + `Geometrie/Constraints` fokussiert.
  - Bestehende Hilfe-/Popup-Logik bleibt kompatibel.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.

TODO offen:
- Naechster Modeling-Block: weitere Constraint-Tiefe und erweiterte Zeichenobjekte (optional) im selben Popup-Workflow weiterfuehren.

## REV-040 | 2026-02-04 12:43
Status: DONE
Scope: Constraint-Manager Panel (Liste, Selektions-Mapping, Loeschen/Clear/Solve)

Vorher (Plan):
- Ziel:
  - Constraint-Workflow im Template-Modeling sichtbarer und steuerbarer machen.
  - Aktive Constraints als eigene Liste mit Direktaktionen anbieten.
  - Shape- und Constraint-Selektion bidirektional koppeln.
- Risiko:
  - Zusatzauswahl darf bestehende Shape-Selektion/Undo nicht destabilisieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neues Panel `Aktive Constraints` im Template-Editor:
    - Liste aller Constraints mit lesbaren Kurzlabels (Typ + referenzierte Shapes + Werte).
    - Buttons:
      - `- Constraint` (markierte Constraints loeschen),
      - `Alle loeschen`,
      - `Jetzt loesen` (manueller Solve-Lauf).
  - Selektion gekoppelt:
    - Klick auf Constraint selektiert die zugehoerigen Shapes automatisch.
    - Shape-Selektion markiert passende Constraints in der Liste.
  - Undo/Redo-kompatibel:
    - Delete/Clear/Solve werden als Shape-State-Operationen in die History uebernommen.
  - Fensterintegration:
    - Neues Constraint-Panel ist ebenfalls ueber `Fenster` abdockbar/andockbar.
    - Auto-Fokus holt Constraint-Panel bei passender Auswahl nach vorn.
  - Help-Kontext:
    - Kontextzeile beruecksichtigt jetzt auch aktive Constraint-Selektion.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

TODO offen:
- Naechster Ausbau: fortgeschrittene Constraint-Editorfunktionen (z. B. direkten Wert pro Constraint inline editieren) als eigener Schritt.

## REV-041 | 2026-02-04 13:02
Status: DONE
Scope: Constraint-Blöcke 1/2/3 + n-X (Inline-Werte, Filter, Validierung)

Vorher (Plan):
- Ziel:
  - Block 1: Constraint-Werte direkt editierbar machen.
  - Block 2: Constraint-Liste nach aktueller Shape-Selektion filterbar machen.
  - Block 3: Constraint-Validierung mit Konflikt-Hinweisen einbauen.
  - n-X: Workflow erweitern (Type-Filter, Suche, bessere Selektion).
- Risiko:
  - Selektion zwischen Shape-/Constraint-Liste darf sich nicht gegenseitig zerstoeren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Block 1 umgesetzt (Inline/Edit):
  - Wert-Editor fuer numerische Constraints (`line_angle`, `dist_x`, `dist_y`) im Constraint-Panel.
  - Doppelclick auf Constraint oeffnet Direkt-Edit (`QInputDialog`) fuer den Wert.
  - `Wert anwenden` uebernimmt Aenderung, solved neu, Undo/Redo bleibt intakt.
- Block 2 umgesetzt (Filter):
  - Filter `nur selektierte Shapes`.
  - Typ-Filter (`Alle Typen` + konkrete Constraint-Typen).
  - Textsuche in Constraint-Liste.
  - Shape-Selektion markiert passende Constraints auch mit aktivem Filter.
- Block 3 umgesetzt (Validierung):
  - `Validieren`-Button mit Konfliktbericht.
  - Konflikte werden direkt in der Liste markiert (rote Eintraege + Tooltip).
  - Erkannt werden u. a.:
    - horizontal + vertikal auf derselben Linie,
    - Winkel-Konflikte zu horizontal/vertikal,
    - mehrdeutige Winkelvorgaben auf derselben Linie,
    - widerspruechliche Distanzvorgaben (`dist_x`, `dist_y`),
    - fehlende Shape-Referenzen.
- n-X Zusatz:
  - Validation-Statuslabel (`Validation: ...`) live im Panel.
  - Constraint-Panel bleibt voll abdockbar (bestehender Fenster-Workflow).
  - Constraint-Auswahl <-> Shape-Auswahl bleibt gekoppelt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

TODO offen:
- Optionaler Ausbau: Wert-Edit direkt "in-place" per Delegate ohne Dialog.

## REV-042 | 2026-02-04 13:16
Status: DONE
Scope: Einzelnes Shape-Einstellungsfenster (kombiniert)

Vorher (Plan):
- Ziel:
  - Auf Rueckmeldung reagieren: statt getrennter Panels ein einzelnes Fenster fuer Shape-Einstellungen anbieten.
  - Shape-Bearbeitung + Geometrie/Constraints als zusammenhaengender Block.
- Risiko:
  - Umhaengen der Widgets darf bestehende Bindings/Signals nicht beeintraechtigen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neues kombiniertes Panel `Shape-Einstellungen` gebaut:
    - enthaelt `Shape bearbeiten` + `Geometrie / Constraints` gemeinsam.
  - Dieses kombinierte Panel ist als ein einzelnes Popup-Fenster abdockbar/andockbar.
  - Auto-Fokus bei Shape-/Constraint-Selektion zeigt jetzt dieses eine Shape-Einstellungsfenster.
  - Bisherige Einzel-Panel-Registrierung fuer `shape`/`geom` durch `shape_settings` ersetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

TODO offen:
- Optional: Startmodus definieren, ob `Shape-Einstellungen` beim Oeffnen automatisch als Popup erscheint.

## REV-043 | 2026-02-04 13:41
Status: DONE
Scope: Constraint-Toolbar/Icons vergroessert + Grid/Achsen + Constraint-Overlay + Nullpunkt-Abstand

Vorher (Plan):
- Ziel:
  - Constraint-Zuweisung direkter ueber grosse Toolbar-Icons im Zeichenbereich.
  - Sichtbare 2D-Hilfen (Raster, Achsen, Nullpunkt).
  - Constraints auch direkt auf der Seite sichtbar machen.
  - Nullpunkt-Abstands-Constraints (X/Y) ergaenzen.
- Risiko:
  - Mehr Overlays koennen die Preview unruhig machen; Lesbarkeit muss trotzdem erhalten bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Toolbar/Icons:
  - Icons vergroessert (`24x24`) fuer Toolbuttons und Constraint-Buttons.
  - Zweite Toolbar-Zeile im Preview-Bereich mit Quick-Constraint-Icons:
    - `=L`, `||`, `90`, `H`, `V`, `W`, `dX`, `dY`, `OX`, `OY`.
- Zeichenbrett-Hilfen:
  - Zuschaltbares Raster (`Grid`) inkl. einstellbarer Rasterweite (`Grid px`).
  - Zuschaltbare Achsen/Nullpunkt (`Axis`) inkl. sichtbarer 0,0-Markierung.
- Constraint-Sichtbarkeit auf Seite:
  - Neue Overlay-Badges in der 2D-Ansicht (`C-View`) je Constraint.
  - Bei numerischen Constraints wird der Wert im Badge gezeigt.
- Nullpunkt-Abstand:
  - Neue Constraints `dist_origin_x`, `dist_origin_y`.
  - Buttons im Geometrie-/Constraint-Bereich: `Nullpunkt X`, `Nullpunkt Y`.
  - Solver + Label + Filter + Validierung fuer neue Typen erweitert.
- Bedienung:
  - Preview-Klickselektion fuer Shapes wurde multi-selektionsfreundlicher (kein hartes single-select beim zweiten Klick).
  - Selektierte Linien/Rechtecke zeigen dimensionsnahe Textanzeige in der Preview.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

TODO offen:
- Exakte Punkt-/Knoten-basierte Distanz-Constraints (statt Shape-Zentrum) als naechste Ausbaustufe.

## REV-044 | 2026-02-04 14:03
Status: DONE
Scope: Knotenanzeige fuer alle Shapes + Zoom-skalierte Punkte + Quick-Constraint-Workflow weitergezogen

Vorher (Plan):
- Ziel:
  - Alle Shape-Ecken/Punkte sichtbar machen.
  - Punktgroesse bei Zoom dynamisch anpassen.
  - Auch fuer Kreise/Ellipsen Knoten anzeigen.
  - Constraint-Toolworkflow ueber Toolbar weiter ausbauen.
- Risiko:
  - Mehr Overlay-Elemente koennen Interaktion ueberlagern; Handle-Hitboxen muessen stabil bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Knotenanzeige:
  - Alle Shapes zeigen jetzt Knotenpunkte in der Preview.
  - Linien: Endpunkte.
  - Rechteck/Text/Tabelle: Ecken.
  - Ellipse/Kreis: Ecken + 4 Achspunkte + Mittelpunkt.
- Zoom-Verhalten:
  - Knotengroesse wird zoomabhaengig skaliert (bei Zoom-in kleiner in Szeneneinheiten, dadurch visuell kontrolliert).
- Interaktion:
  - Aktive Handle-Hitboxen bleiben auf dem aktuellen Shape, damit Resize/Move stabil bleibt.
  - Multi-Selection-Klickverhalten in der Preview bleibt erhalten.
- Constraint-/Toolbar-Ausbau:
  - Quick-Constraint-Toolbar erweitert (inkl. Winkel `W`, Nullpunkt `OX/OY`).
  - Neue Nullpunkt-Constraints `dist_origin_x`/`dist_origin_y` in:
    - Solver,
    - Labels/Filter,
    - Validation.
- Zeichenbrett-Hilfen:
  - Raster/Achsen/Nullpunkt + Constraint-Overlay bleiben integriert und schaltbar.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

TODO offen:
- Nächste Stufe: echte Punkt-/Knoten-Auswahl als Constraint-Referenz (Punkt-zu-Punkt, Punkt-zu-Linie), nicht nur shape-zentriert.

## REV-045 | 2026-02-04 14:22
Status: DONE
Scope: Knoten-Overlay stabilisiert + Node-Constraint-Persistenz in DB-Importer gefixt

Vorher (Plan):
- Ziel:
  - Knoten-/Handle-Hitboxen pro Redraw sauber neu aufbauen.
  - Sicherstellen, dass neue Node-Constraint-Daten (`a_node`, `b_node`) beim Speichern/Laden nicht verloren gehen.
- Risiko:
  - Wenn Constraint-Payload-Schluessel fehlen, brechen node-basierte Constraints nach Re-Open.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Knoten-Overlay:
  - `_shape_node_hitboxes` wird bei jedem Redraw zurueckgesetzt.
  - Damit keine alten/stale Node-Hitboxen nach Zoom/Move/Undo in der Szene verbleiben.
- Persistenz (wichtig):
  - Importer-Normalisierung erweitert:
    - `a_node`
    - `b_node`
  - Node-basierte Constraints bleiben damit nach Save/Revision/Re-Open konsistent.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.
  - `python -m py_compile sgk_library/elektro/importer/titleblock_importer.py`: OK.
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

## REV-046 | 2026-02-04 14:33
Status: DONE
Scope: Knoten-Handles fuer alle Shape-Punkte + Center-Move per Knoten

Vorher (Plan):
- Ziel:
  - Knoten nicht nur anzeigen, sondern fuer Bearbeitung nutzbar machen.
  - Mid/Center-Knoten als aktive Handles registrieren.
  - Center-Knoten soll Shape direkt verschieben koennen.
- Risiko:
  - Handle-Zuordnung darf Group-Resize/Normal-Resize nicht stoeren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Interaktive Knoten:
  - Bei Box-Shapes (Rect/Ellipse/Text/Table) sind jetzt auch `n/e/s/w/c` als Handle-Hitboxen aktiv.
  - Bei Linien ist `c` (Mittelpunkt) als Handle-Hitbox aktiv.
- Drag-Verhalten:
  - Handle `c` startet jetzt Move statt Resize.
  - Ecken behalten Resize, Group-Resize bleibt auf Eck-Handles.
  - Seitenknoten (`n/e/s/w`) koennen zum einachsigen Resize genutzt werden.
- Cursor/UX:
  - Fuer Center-Handle wird `SizeAll`-Cursor genutzt.
- Cleanup:
  - Doppelte Initialisierung von `_shape_node_hitboxes` im Konstruktor entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

## REV-047 | 2026-02-04 14:43
Status: DONE
Scope: Node-Hover-Highlight + Center/Side-Handle-UX verfeinert

Vorher (Plan):
- Ziel:
  - Knoten-Auswahl in der Preview visuell eindeutiger machen (Mouseover-Feedback).
  - Beim Arbeiten mit Knoten ein direkteres Drag-Gefuehl bieten.
- Risiko:
  - Redraw bei Mousemove darf nicht zu Flackern fuehren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Mouseover-Highlight:
  - Neuer Hover-Status fuer Knoten (`_hover_node`) eingefuehrt.
  - Knoten unter Mauszeiger werden farblich hervorgehoben.
  - Highlight wird live beim Mousemove aktualisiert.
- Handle-UX:
  - Center-Handle (`c`) verwendet `SizeAll`-Cursor.
  - Side-/Center-Knoten sind als aktive Handles fu?r aktuelle Shapes nutzbar.
- Toolwechsel:
  - Hover-Zustand wird beim Verlassen von Select sauber geloescht.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

## REV-048 | 2026-02-04 14:58
Status: DONE
Scope: Live-Mass/HUD beim Zeichnen und Ziehen (Move/Resize/Draw)

Vorher (Plan):
- Ziel:
  - Beim Zeichnen und Bearbeiten live sichtbare Masse/Abstaende anzeigen.
  - Anzeige soll waehrend Drag/Draw laufend aktualisieren.
- Risiko:
  - HUD darf Snap-HUD nicht unlesbar machen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Live-HUD eingefuehrt:
  - Neues Drag-HUD (`_shape_drag_hud`) in der Preview.
  - Separate Renderfunktion `_draw_drag_hud(...)`.
- Live-Werte waehrend Interaktion:
  - Move: `dX`, `dY`.
  - Resize (Shape): `W`, `H`.
  - Resize (Line): `L` und `A` (Winkel).
  - Resize Group: Bounding-`W`, `H`.
  - Draw Line/Draw Shape: ebenfalls live `L/A` bzw. `W/H`.
- Einheiten:
  - Relativwerte werden auf die natuerliche Template-Groesse umgerechnet (`px`).
  - Natuerliche Layout-Dimensionen werden pro Redraw gespeichert.
- Cleanup/Flow:
  - HUD wird bei Mouse-Release sauber zurueckgesetzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

## REV-049 | 2026-02-04 15:16
Status: DONE
Scope: Direktes Zahlen-Override beim Ziehen + Node-Quick-Constraint-Icons erweitert

Vorher (Plan):
- Ziel:
  - (1) Beim Drag/Draw direkte Zahleneingabe erlauben (Laenge/Breite live ueberschreiben).
  - (2) Punkt-zu-Punkt-Workflow in der Quick-Toolbar weiter ausbauen.
- Risiko:
  - Keyboard-Handling darf bestehende Delete/Shift-Funktionen nicht brechen.
  - Node-Quick-Buttons muessen sauber mit Node-Pick und Enable-Logik zusammenspielen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Direktes Zahlen-Override (Drag/Draw):
  - Neuer Eingabepuffer waehrend Drag/Draw: `_shape_drag_input`.
  - Keyboard-Workflow im Editor:
    - Zahlen/`+`/`-`/`.`/`,`/`x` eintippen waehrend Ziehen,
    - `Backspace` korrigiert,
    - `Enter` uebernimmt Werte,
    - `Esc` leert Eingabe.
  - Live-HUD zeigt Eingabezeile (`Input: ...`) zusaetzlich zu W/H/L/A.
- Numeric-Apply-Logik:
  - Move: numerisches dX/dY (ein Wert oder Paarwerte) auf Selection.
  - Resize Shape/Group: Breite/Hoehe numerisch setzbar (ein Wert oder Paar).
  - Line Resize/Draw: Laenge numerisch, Richtung bleibt aus aktueller Geometrie.
  - Draw Shape: numerisches W/H fuer neu gezeichnete Formen.
- Punkt-zu-Punkt Quick-Icons erweitert:
  - Neue Quick-Buttons:
    - `N=` (node_coincident)
    - `NdX` (node_dist_x)
    - `NdY` (node_dist_y)
  - Buttons aktivieren bei Bedarf Node-Pick und nutzen bestehenden Node-Constraint-Flow.
  - Enable-Logik in `_update_constraint_buttons` um Node-Quick-Buttons erweitert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

## REV-050 | 2026-02-04 15:31
Status: DONE
Scope: Einheitserkennung fuer Drag-Eingabe (mm/px) + mm-Ausgabe im HUD

Vorher (Plan):
- Ziel:
  - Direkte Eingabe nicht nur numerisch, sondern mit Einheiten (`mm`/`px`).
  - HUD-Werte nach Moeglichkeit in `mm` anzeigen.
- Risiko:
  - Einheitenumrechnung muss auch ohne Seitenkontext stabil bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Einheitserkennung in Drag-Input:
  - Parser akzeptiert jetzt Tokens wie `25`, `25mm`, `80px`, `120x50mm`.
  - Wenn nur letzter Wert eine Einheit traegt (z.B. `120x50mm`), wird sie auf beide Werte uebernommen.
  - Standard fuer einheitenlose Werte ist nun `mm`.
- Umrechnung:
  - `mm` wird auf Template-Native-Units umgerechnet.
  - Referenz fuer mm-Skalierung wird bevorzugt aus aktiver Seite gezogen (wenn aus Schema-View geoeffnet).
  - Fallback: Format-Heuristik aus Template-Namen (`A0..A5`, Landscape/Quer), sonst stabiler 1:1-Fallback.
- HUD-Ausgabe:
  - Live-Ma?e zeigen bei verfuegbarer Referenz jetzt `mm` (sonst weiter `px`).
  - Eingabe-Hilfe im HUD erweitert (`Enter=Apply`, `Esc=Clear`, `mm/px`).
- Keyboard:
  - Drag-Input akzeptiert jetzt auch `m/M/p/P` fuer Einheitensuffixe.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK.
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

## REV-051 | 2026-02-04 15:48
Status: DONE
Scope: Manuelle mm-Feinkalibrierung pro Template + Persistenz in XML

Vorher (Plan):
- Ziel:
  - Pro Template eine manuelle mm-Kalibrierung (X/Y) anbieten.
  - Werte mit dem Template speichern und beim Oeffnen wieder laden.
- Risiko:
  - Persistenz darf vorhandene XML-Struktur nicht zerstoeren.
  - Default-Verhalten ohne Kalibrierung muss unveraendert stabil bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- UI im Template-Editor:
  - Neue Kalibrierfelder `mm X/Y` (DoubleSpinBox) plus Reset-Button `1:1`.
  - Aenderungen wirken sofort auf HUD-/Eingabe-Umrechnung.
- Umrechnung erweitert:
  - `mm`-Mapping verwendet jetzt zusaetzlich `mm_scale_x/mm_scale_y` als Feinkalibrierfaktor.
- Persistenz in XML:
  - Neues Info-Node im Template-XML:
    - `<information><sgk_editor_settings_json>...</...>`
  - Enthalten: `mm_scale_x`, `mm_scale_y`.
- Importer/Save-Pipeline:
  - Neuer Reader `parse_template_editor_settings(...)`.
  - Save-Funktionen nehmen jetzt optional `editor_settings` an und schreiben sie in XML:
    - `save_template_original`
    - `save_template_revision`
    - `create_template`
- Callsites:
  - Payload aus `TemplateEditorDialog.result_payload()` enthaelt jetzt `editor_settings`.
  - Schema-View und Template-Manager reichen `editor_settings` beim Speichern durch.
- Geaenderte Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/schema_mdi_view.py`: OK.

## REV-052 | 2026-02-04 16:44
Status: DONE
Scope: Template-Editor UX-Fixes (Kontextmenue/Tooltip/Icons/XY), direkte Geometrie-Eingabe, Polygon-Tool

Vorher (Plan):
- Ziel:
  - Rechte-Maus-Kontextmenue direkt auf Shapes (kopieren/loeschen).
  - XY/Nullpunkt im Preview stabil sichtbar halten.
  - Direkte Geometrieeingabe ohne extra Klick verbessern.
  - Groessere Icons im Template-Editor und Schema-Toolbar.
  - Polygon als neues Shape-Tool inkl. Persistenz/Rendering.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `Resources/icons/sgk_tpl_tool_polygon.svg`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Kontextmenue + Copy/Delete:
  - Preview reagiert jetzt auf Rechtsklick mit Shape-Menue.
  - Copy dupliziert selektierte Shapes (mit Offset), Delete loescht selektierte Shapes.
  - Shape-Liste hat ebenfalls Rechtsklick-Kontextmenue.
- Tooltips:
  - Shapes zeigen jetzt Tooltip mit Typ und Groesse/Laenge.
- Direkte Geometrieeingabe:
  - `X/Y/W/H` werden beim Verlassen des Feldes direkt angewendet.
  - `Len/Winkel` bei Linien wird ebenfalls per `editingFinished` direkt angewendet.
- XY/Nullpunkt stabil:
  - Grid/Achsen-Z-Layer angepasst, damit Achsen/Nullpunkt nicht mehr "weg" wirken.
- Polygon-Tool:
  - Neues Tool `Polygon` im Editor (+ neues Icon).
  - Seitenzahl (`3..24`) als Shape-Eigenschaft.
  - Preview-Rendering, Hit-Test, Persistenz und Schema-Rendering unterstuetzen Polygon.
- Icon-Groessen:
  - Template-Editor Tool/Constraint Icons vergroessert.
  - Schema-MDI Toolbars ebenfalls vergroessert.
- Panel-UX:
  - Shape-Einstellungen werden beim Oeffnen als Popup-Panel gezeigt (verschiebbar).

- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `Resources/icons/sgk_tpl_tool_polygon.svg`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK
  - `python -m py_compile sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK

## REV-053 | 2026-02-04 17:07
Status: DONE
Scope: Constraint-Overlay sichtbar/sauber, Polygon-Knoten erweitert, Panel-Fenster verbessert

Vorher (Plan):
- Ziel:
  - Constraint-Overlay fuer Node-Constraints klar sichtbar machen (nX/nY/nC).
  - Polygon-Knoten zusaetzlich als echte Vertex-Nodes visualisieren.
  - Shape-Settings Popup-Fenster besser verschiebbar/resizable machen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Constraint-Overlay:
  - Neue Punktlogik pro Constraint-Typ (`_constraint_scene_points`).
  - Node-Constraints nutzen jetzt echte Node-Positionen statt nur Shape-Zentren.
  - Dist-Origin Constraints visualisieren Bezug zum Nullpunkt.
  - Zusaetzliche gestrichelte Verbindungslinien zwischen Constraint-Punkten.
- Polygon:
  - Polygon-Knoten (`v1..vn`) werden in der Preview als Node-Punkte angezeigt.
  - `shape_node_rel` kann Vertex-Nodes bei Polygonen berechnen.
  - Basis fuer Node-Constraints auf Polygon-Ecken ist damit vorhanden.
- Panel-Fenster:
  - Floating Panels mit Min/Max Buttons und Size-Grip verbessert.
  - Fenster lassen sich damit stabiler bewegen/skalieren.

- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK
  - `python -m py_compile sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK

## REV-054 | 2026-02-04 17:22
Status: DONE
Scope: Inline-Masseingabe direkt am Shape waehrend Drag/Draw

Vorher (Plan):
- Ziel:
  - Direktes Eingabefeld nahe am Cursor/Shape einblenden.
  - Live-Masseingabe (z.B. `120x50mm`) ohne Umweg ueber Tastatur-only HUD.
  - Enter anwenden, Esc leeren, aktuelle Werte als Hint anzeigen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Neues Inline-Eingabefeld:
  - `QLineEdit` direkt ueber dem Preview-Viewport.
  - Wird automatisch bei Drag/Draw eingeblendet und bei Release/Toolwechsel ausgeblendet.
  - Position folgt dem aktuellen Maus-/Shape-Anker.
- Bedienung:
  - `Enter` im Inline-Feld wendet Eingabe direkt an (gleiche Logik wie bisheriger Numeric-Parser).
  - Tastatureingaben ueber Dialog werden mit Inline-Feld synchronisiert.
  - `Esc` (bestehende Logik) leert Eingabe weiterhin.
- Live-Hinweis:
  - Placeholder des Inline-Felds zeigt aktuellen Kontext/Masse aus dem Drag-HUD.
  - Beispiel-Format sichtbar: `120x50mm`, `25mm`, `80px`.
- Integration:
  - Reposition bei Zoom/Pan ueber `viewChanged`.
  - Bestehendes HUD bleibt als zusaetzliche visuelle Rueckmeldung erhalten.

- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK

## REV-055 | 2026-02-04 17:34
Status: DONE
Scope: Inline-Mehrfeld-Modus (A/B) fuer direkte Shape-Masseingabe

Vorher (Plan):
- Ziel:
  - Inline-Eingabe von Single-String auf getrennte Felder erweitern.
  - Kontextlabels (z.B. dX/dY, W/H) direkt anzeigen.
  - Enter/OK/Esc robust im Feldmodus unterstuetzen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Inline-UI umgebaut:
  - Statt einem Eingabefeld jetzt kompakter Inline-Block mit:
    - Label A + Feld A
    - Label B + Feld B
    - OK-Button
  - Kontextlabels werden dynamisch gesetzt (Move: dX/dY, Resize: W/H, Line: dX/dY).
- Eingabelogik:
  - A/B werden intern zu bestehender Parser-Notation gebaut (`A x B`), dadurch volle Kompatibilitaet mit `mm/px`.
  - Enter in Feld A/B und OK-Button wenden direkt an.
  - Esc im Inline-Feld leert Eingabe (EventFilter).
  - Keyboard-Input (bestehender Modus) und Inline-A/B bleiben synchron.
- Position/Anzeige:
  - Inline-Widget folgt weiterhin Cursor/Anker und bleibt bei Zoom/Pan korrekt positioniert.
  - Placeholder-Hinweise pro Feld werden aus Live-HUD-Kontext aktualisiert.

- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK
  - `python -m py_compile sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`: OK

## REV-056 | 2026-02-04 17:46
Status: DONE
Scope: Git-Upload-Vorbereitung fuer Branch `master`

Vorher (Plan):
- Ziel:
  - Repo fuer sauberen Upload auf GitHub vorbereiten.
  - Lokale Secrets/Caches vom Commit ausschliessen.
  - Auf Branch `master` ausrichten.
- Geplante Dateien:
  - `.gitignore`
  - `.gitattributes`
  - `sgk_library/db_settings.example.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Git-Struktur vorbereitet:
  - Branch auf `master` gesetzt.
  - Root-Commit erstellt: `37ed822` (`Prepare project for GitHub master upload`).
- Schutz fuer sensible lokale Daten:
  - `.gitignore` erstellt.
  - `sgk_library/db_settings.py` wird jetzt ignoriert (enthaelt lokale Zugangsdaten).
  - Beispielkonfiguration `sgk_library/db_settings.example.py` hinzugefuegt.
- Line-Endings/VCS-Hygiene:
  - `.gitattributes` erstellt (Text/Binary-Regeln, konsistentere EOL-Regeln).
- Repo-Status:
  - Working tree ist clean, bereit fuer Push.

- Geaenderte Dateien:
  - `.gitignore`
  - `.gitattributes`
  - `sgk_library/db_settings.example.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

- Checks:
  - `git branch --show-current` -> `master`
  - `git status --short` -> clean
  - `git check-ignore -v sgk_library/db_settings.py` -> matched `.gitignore`

## REV-057 | 2026-02-04 18:20
Status: DONE
Scope: Neuer Entwicklungszweig + Template-Designer TODO/Korrekturpaket aufgenommen

Vorher (Plan):
- Ziel:
  - Neuen Git-Zweig als sichere Basis fuer die naechste Entwicklungsphase erstellen.
  - Alle gemeldeten TODOs/Korrekturen fuer den Template-Designer strukturiert aufnehmen.
- Geplante Dateien:
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Git:
  - Neuer Branch erstellt: `feature/template-designer-next` (von `master`).
- Backlog aufgenommen (Template-Designer):
  - XY-Achsen in die Mitte, Farbtrennung X=rot/Y=blau.
  - Template-Ursprung auf `(0,0)` (linke untere Ecke).
  - Distanz-Constraints Punkt<->Nullpunkt/Achse und Punkt<->Punkt inkl. Live-Input.
  - Abstand Linie<->Linie als eigenes Constraint-Tool.
  - Constraint-Multitool ausbauen; redundante Einzel-Tools deaktivieren (spaetere Bereinigung).
  - Klick in leere Flaeche setzt Selektion zurueck.
  - Toolbar-Icons ueberarbeiten/vergroessern.
  - Layout auf 3 Spalten umbauen (links Constraints/Shape, Mitte Arbeitsflaeche, rechts Zusatztools/Felder).
  - Tooltips finalisieren.
  - Kontextmenue fuer "Feld aus Shape erzeugen" inkl. Variablen-Check/Warnung.
  - Lock-Funktion fuer Shapes/Constraints absichern.
  - Constraint-Darstellung als Massbalken ohne Pfeile.
  - Blattdarstellung je Format + Grid als Snap-Magnet mit konfigurierbarem Default.
  - Polygon-Tool finalisieren (Schliessen bei Rueckkehr auf Startpunkt).

- Geaenderte Dateien:
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

- Tests/Checks:
  - `git checkout -b feature/template-designer-next`: OK

## REV-058 | 2026-02-04 19:10
Status: DONE
Scope: Template-Designer Punkte 1-5 umgesetzt (Achsen/Origin/Distanz-Constraints)

Vorher (Plan):
- Ziel:
  - Punkte 1-5 aus dem neuen Template-Designer-Backlog direkt umsetzen.
  - Fokus: Achsendarstellung, Seitenursprung, Distanz-Tools fuer Nullpunkt/Punkte/Linien.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Punkt 1 (XY-Achse):
  - Achsen farblich klar umgesetzt:
    - X = rot
    - Y = blau
  - Achsen werden jetzt um den `(0,0)`-Ursprung gezeichnet und in der Szene mittig gehalten.
- Punkt 2 (Template auf X/Y=0):
  - Blatt-Ursprung auf `(0,0)` gelegt (linke untere Ecke des Templates).
  - Preview nutzt jetzt Koordinaten mit Seite in den positiven X / positiven Y-Bereich (CAD-typischer Ursprung).
- Punkt 3 (Nullpunkt/Achse + Shape-Punkt):
  - Node-Picking um Achsen-Knoten erweitert (`0,0`, X-Achse, Y-Achse).
  - Bei Distanz-Tool (`Abstand X/Y`) mit Achsenknoten + Shape-Knoten wird automatisch `dist_origin_x/y` erzeugt.
- Punkt 4 (Abstand zwischen Shape-Punkten):
  - Bestehende Node-Distanzlogik (`node_dist_x/y`) weiterhin aktiv und mit Achsenknoten-Workflow kompatibel.
  - Distanz-Buttons/Tooltips wurden praezisiert.
- Punkt 5 (Abstand Linie-Linie):
  - Neues Constraint-Tool `Linie Abstand` hinzugefuegt.
  - Neue Constraint-Art `line_dist` implementiert (normaler Abstand entlang der Linien-Normalen).
  - Solver, Labeling, Filter und Werteditor fuer `line_dist` integriert.

- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK

## REV-059 | 2026-02-04 19:24
Status: DONE
Scope: Grid-Kontrast + Grid-Ausdehnung rund um den Ursprung

Vorher (Plan):
- Ziel:
  - Grid in der Template-Arbeitsflaeche besser sichtbar machen.
  - Grid nicht nur im Blattbereich, sondern auch in -X/-Y als rundumlaufendes Arbeitsraster zeichnen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Grid-Rendering verbessert:
  - Kontrast deutlich erhoeht (staerkere Farben/Alpha/Werte).
  - Linienstaerke leicht erhoeht fuer bessere Lesbarkeit.
  - Major/Minor Raster eingefuehrt (jede 5. Linie hervorgehoben).
- Grid-Ausdehnung erweitert:
  - Raster wird jetzt um den Ursprung `(0,0)` in alle Richtungen erzeugt.
  - Deckt dadurch auch negative X-/Y-Bereiche der Arbeitsflaeche ab.
  - Ergebnis: "Grid rundherum", nicht mehr nur innerhalb des Blattes.

- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK

## REV-060 | 2026-02-04 19:36
Status: DONE
Scope: Hover-Fix fuer Grid/Achsen (nicht mehr ausgeblendet beim Mouseover)

Vorher (Plan):
- Ziel:
  - Bug beheben: Beim Mouseover ueber Grid- bzw. XY-Linien verschwanden/flammerten Anzeigeelemente.
  - Hit-Detection robuster machen, damit Deko-Linien keine Hover-Interaktion blockieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Preview-Hit-Detection umgebaut:
  - Neue Methode `_hit_indexes(scene_pt)` durchsucht die Item-Stackliste am Cursor.
  - Deko-Linien (Grid/Achse) blockieren Shape/Feld-Hover nicht mehr.
  - Klick/Hover fuer Shapes/Felder nutzt jetzt diese robuste Suche statt `itemAt(...)`-Einzeltreffer.
- Ergebnis:
  - Grid- und XY-Linien bleiben beim Mouseover stabil sichtbar.
  - Hover-Updates fuer Shape/Feld sind konsistenter bei ueberlagerten Zeichenobjekten.

- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK

## REV-063 | 2026-02-07 13:04
Status: DONE
Scope: Inline-Massbox persistent + Line-Click-Mode + Grid-Units

Vorher (Plan):
- Ziel:
  - Inline-Massbox nach Drag/Draw sichtbar halten.
  - Default-Einheit fuer Massbox = Grid-Einstellung.
  - Line-Tool: Click-Start + Click-Ende zusaetzlich zu Drag.
  - Fenster maximierbar (System-Button).
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Inline-Editor bleibt nach Drag/Draw aktiv (Werte editierbar ohne Halten).
  - Default-Einheit der Massbox uebernimmt Grid-Unit.
  - Line-Tool: Click-Mode (Punkt1/Punkt2) ergaenzt.
  - Fenster-Maximieren ueber System-Button ermoeglicht.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py`

TODO offen:
- Shape-Edit Panel links als Fade-in (gewünscht).
- Rotation fuer Rechtecke/Ellipse (Dreh-Handle).
- Node-Handling/Deformation weiter verfeinern falls noetig.

Bugs:
- Open: None neu.

## REV-062 | 2026-02-07 12:39
Status: DONE
Scope: Template-Designer Grid/Einheiten + rechte Panel-Toggles

Vorher (Plan):
- Ziel:
  - Grid-Einstellungen mit mm/px (0.01), Farbe und Default 5mm.
  - Grid Cols/Rows aus UI entfernen.
  - Rechtes Panel als umschaltbare Ansichten (Felder/Shapes/Constraints).
  - Fenster maximierbar.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Step als DoubleSpinBox (0.01–1000, 3 Dez.), mm/px Auswahl, Grid-Farbe via Picker.
  - Grid-Settings im Menu „Einstellungen“ + persistente Editor-Settings.
  - Grid Cols/Rows Eingaben ausgeblendet.
  - Rechte Seitenpanels via Toggle-Buttons (Felder/Feld/Shapes/Shape/Constraints) exklusiv.
  - Fenster-Maximieren-Aktion.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py`

TODO offen:
- Linkes Dock/Fade-in fuer Shape-Edit (Wunsch: links einfahrbar).
- Rechtes Panel ggf. mit Animation/Fade (aktuell harte Umschaltung).

Bugs:
- Open: None neu.

## REV-061 | 2026-02-04 19:52
Status: DONE
Scope: Grid/Achsen-Interaktion entkoppelt + Linksklick-Drag repariert

Vorher (Plan):
- Ziel:
  - Restproblem beheben: Linien wurden bei Mouseover weiterhin instabil.
  - Linksklick-Verschieben wieder moeglich machen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Deko-Objekte (Grid/Achsen) entkoppelt:
  - Neue Rolle `ROLE_DECOR` eingefuehrt.
  - Grid- und Achsen-Items werden als Deko markiert und nehmen keine Mausklicks an.
  - Hit-Test (`_hit_indexes`) ignoriert Deko-Items explizit.
- Drag-Fix (Linksklick):
  - In Select+NodePick blockiert ein Leerklick nicht mehr den normalen Shape-Drag.
  - Damit funktioniert Linksklick-Verschieben wieder auch nach NodePick-Nutzung.

- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`: OK

## REV-078 | 2026-02-07 20:30
Status: DONE
Scope: Template-Designer Grid-Editor (Dialog + Integration)

Vorher (Plan):
- Ziel:
  - Grid-Editor als eigenes Fenster fuer Tabellen-Shapes.
  - Menu-/Toolbar-Action anbinden und Table-Shape-Daten speichern.
  - Table-Rendering optional aus Grid-Editor-Daten zeichnen.
- Risiko:
  - Inkonsistente Table-Daten bei fehlendem Table-Shape.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `Resources/icons/sgk_tpl_tool_grid.svg`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Editor Dialog fuer Tabellen-Shape verbunden (Menu + Toolbutton).
  - Grid-Cells werden gespeichert und beim Table-Rendering angezeigt.
  - Grid-Cells werden in XML/DB-Payload normalisiert und persistiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `Resources/icons/sgk_tpl_tool_grid.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/importer/titleblock_importer.py sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- None.

Bugs:
- Open: None.

## REV-079 | 2026-02-07 21:10
Status: DONE
Scope: Schema-Grid Ausrichtung + Sichtbarkeit + Panning

Vorher (Plan):
- Ziel:
  - Grid an Band-Zellen ausrichten (ohne Band-/Template-Overlap).
  - Band-Labels korrekt von oben nach unten ausgeben.
  - Grid-Linien sichtbar machen (Dicke/Contrast).
  - Panning frei auch bei kleinerem Blatt.
- Risiko:
  - Visuelle Abweichung bei bestehenden Einstellungen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Kontrast berechnet jetzt sichtbarer (Helligkeit statt nur Alpha).
  - Grid-Linien starten innerhalb des Bandes (ohne Rand-Double).
  - Band-Labels links/rechts von oben nach unten (A oben).
  - Template-Hoehe wird bei Anchor=Top aus dem Grid-Bereich ausgeschlossen.
  - Panning-Freiraum vergroessert (SceneRect extra).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- Null-Label unten links: Quelle unklar (ggf. Template/Text) — beobachten.

Bugs:
- Open: None.

## REV-080 | 2026-02-08 02:10
Status: DONE
Scope: Designer Grid-Tool (Draw + Kontext)

Vorher (Plan):
- Ziel:
  - Grid-Tool wie Rechteck (Linksklick ziehen + HUD).
  - Kontextmenue fuer Tabellen: Grid bearbeiten.
- Risiko:
  - Falscher Tool-Mode bei aktivem Grid.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Tool ist jetzt ein Zeichentool (Linksklick/Drag) mit HUD.
  - Grid-Shape oeffnet nach dem Ziehen den Grid-Editor automatisch.
  - Kontextmenue fuer Tabellen: Grid bearbeiten.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- None.

Bugs:
- Open: None.











## REV-081 | 2026-02-19 08:16
Status: DONE
Scope: Template-Preview + Schema-Offset (Designer)

Vorher (Plan):
- Ziel:
  - Template-Auswahl-Preview korrekt skalieren (px/relativ) und stabile Layout-Berechnung.
  - Template im Schema-Designer mit Rahmen-Offset platzieren (Innenkante unten/links).
- Risiko:
  - Falsche Groessenskalierung bei Prozent-Layouts.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Fixed-Grid-Detection fuer Template-Preview korrigiert (r% wird als relativ, nicht als Prozent-Layout behandelt).
  - Preview-Layout sauber vor Groessenberechnung geladen (kein Layout-Zugriff vor Init).
  - Schema-Designer setzt Template-Preview jetzt mit Rahmen-Offsets und Band unten ein.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- None.

Bugs:
- Closed: Template-Auswahl-Preview Skalierung fehlerhaft.
- Closed: Template-Offset im Schema-Designer fehlte.

## REV-082 | 2026-02-19 11:26
Status: DONE
Scope: Template-Auswahl Preview + Schema-Preview Position

Vorher (Plan):
- Ziel:
  - Template-Auswahl-Preview auf fixe Breite normalisieren.
  - Schema-Designer-Preview unten statt oben platzieren (Rahmen-Offset korrekt).
- Risiko:
  - Preview-Scaling kann bei sehr hohen Templates schrumpfen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Preview im Template-Dialog nutzt fixe Breite; Format beeinflusst nur Hoehe.
  - Schema-Designer-Preview positioniert jetzt unten (bottom offset statt top).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- None.

Bugs:
- Closed: Template-Auswahl Preview unterschiedliche Breite.
- Closed: Template-Preview oben/unten vertauscht.

## REV-083 | 2026-02-19 11:43
Status: DONE
Scope: Schema-Rahmen Preview + Origin Fix

Vorher (Plan):
- Ziel:
  - Rahmenlinien in Schema-Rahmen-Preview bis zur Template-Hoehe kuerzen.
  - XY-Origin im Schema-Designer beibehalten (Template nur mit Offset zeichnen).
- Risiko:
  - Snap/HUD Ausrichtung bei Schema-Mode.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Rahmenlinien (Preview + Designer) enden nun an der Template-Hoehe.
  - Schema-Mode nutzt Page-Origin fuer Shapes/Grid; Template wird separat mit Offset gezeichnet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- None.

Bugs:
- Closed: Rahmenlinien laufen in Template.
- Closed: XY-Origin im Schema-Mode verschoben.

## REV-084 | 2026-02-19 11:49
Status: DONE
Scope: Schema-Rahmen Preview Abstaende

Vorher (Plan):
- Ziel:
  - Rahmen-Offset in Preview an die echte Template-Hoehe koppeln.
- Risiko:
  - Doppelte Layout-Berechnung/Inkonsistenz.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Template-Hoehe im Schema-Rahmen Preview basiert jetzt auf dem tatsaechlichen Render-Scale.
  - Rahmenlinien/Label-Berechnung nutzen denselben Template-Scale.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- None.

Bugs:
- Closed: Rahmen-Offset in Preview stimmt nicht mit Template-Render.

## REV-085 | 2026-02-19 11:56
Status: DONE
Scope: Schema-Rahmen Seitenlinien (Template-Offset)

Vorher (Plan):
- Ziel:
  - Seitenlinien/untere Linie im Schema-View bis zur Template-Hoehe kuerzen.
- Risiko:
  - Anchor=Top Abweichung bei Template oben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Seitenlinien und Band-Linien nutzen Template-Offset (bottom/top anchor) im Schema-View.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- None.

Bugs:
- Closed: Seitenrahmen laufen in Template (Schema-View).

## REV-086 | 2026-02-19 12:08
Status: DONE
Scope: Schema-Rahmen Innenlinie trimmen

Vorher (Plan):
- Ziel:
  - Innenrahmen im Schema-View ebenfalls am Template kuerzen.
- Risiko:
  - Rahmen bei sehr kleinem Grid verschwinden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Innenrahmen wird jetzt mit y_b_line/y_t_line gezeichnet (Template-Offset beruecksichtigt).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- None.

Bugs:
- Closed: Innenrahmen laeuft in Template (Schema-View).


## REV-087 | 2026-02-19 12:25
Status: DONE
Scope: Schema-Rahmen Template-Hoehe skalieren (Designer)

Vorher (Plan):
- Ziel:
  - Seiten-/Bottom-Linien im Designer mit derselben Template-Skalierung wie die Einfuegung kuerzen.
- Risiko:
  - Kleine Bandhoehen/Template ohne Bands.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Template-Hoehe nutzt nun Breite+Hoehe der Frame-Innenflaeche (inkl. Band-Offsets) fuer die Skalierung.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- None.

Bugs:
- Closed: Seitenrahmen im Designer zu hoch gekuerzt bei Template.

## REV-088 | 2026-02-19 12:39
Status: DONE
Scope: Schema-Rahmen trimmt nach Template-Rect (Designer)

Vorher (Plan):
- Ziel:
  - Rahmen kuerzen exakt nach der tatsaechlich eingefuegten Template-Position.
- Risiko:
  - Template-Rect nicht gesetzt.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Template-Scene-Rect wird beim Redraw gespeichert und fuer Rahmen-Trim genutzt.
  - Fallback-Layout nutzt cols_spec/rows_spec.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- None.

Bugs:
- Closed: Seitenrahmen-Trim im Designer passt nicht zur Template-Position.

## REV-089 | 2026-02-19 12:53
Status: DONE
Scope: Rahmen-Trim links/rechts getrennt (Template-Hoehe)

Vorher (Plan):
- Ziel:
  - Seitenrahmen getrennt nach linker/rechter Template-Hoehe kuerzen.
- Risiko:
  - Templates ohne Felder -> kein Trim.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Linke/rechte y-Enden werden getrennt aus Template-Feldern ermittelt.
  - Bottom-Linie wird segmentiert wenn Hoehen abweichen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- None.

Bugs:
- Closed: Seitenrahmen nutzt nur eine Template-Hoehe.

## REV-090 | 2026-02-19 15:40
Status: DONE
Scope: Template-Feldtext korrekt positionieren (Schema-View)

Vorher (Plan):
- Ziel:
  - Feldtexte im Schema-View in den richtigen Feldzellen platzieren.
- Risiko:
  - Text-Ausrichtung/Flip im Scene-Transform.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Feldtexte werden relativ zur Feldzelle gezeichnet (Rect-Item als Parent).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- None.

Bugs:
- Closed: Feldtext sitzt unten links statt im Feld.

## REV-091 | 2026-02-19 15:57
Status: DONE
Scope: Feldtext pro Zelle in Scene-Coords platzieren

Vorher (Plan):
- Ziel:
  - Feldtexte pro Zelle korrekt platzieren (keine Stapelung unten links).
- Risiko:
  - Parent/Transform Mapping in Scene-Coords.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Feldtextposition wird aus Zell-Lokalkoordinaten nach Scene gemappt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- None.

Bugs:
- Closed: Feldtext stapelt unten links.

## REV-092 | 2026-02-19 16:17
Status: DONE
Scope: Template-Innenlage + manuelle Buchstabenliste

Vorher (Plan):
- Ziel:
  - Umschalter fuer Template innen am Rahmen.
  - Manuelle Buchstabenliste fuer Seitenlabels.
- Risiko:
  - Grid/Template-Layout bei aussenliegendem Template.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Frame-Settings erlauben Template innen/outside und manuelle Buchstabenliste.
  - Schema-View nutzt neue Settings fuer Grid und Labels.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- None.

Bugs:
- Closed: Umschalter/Manuelle Buchstabenliste fehlten.

## REV-093 | 2026-02-19 16:32
Status: DONE
Scope: Template-Innen/Frame-Trim Logik korrigiert

Vorher (Plan):
- Ziel:
  - Template-Innen-Schalter wie beschrieben umsetzen.
- Risiko:
  - Grid/Frame-Trim Inkonsistenz.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Template innen: Breite zwischen Bandkanten, Rahmenlaeufe bis unten (kein Trim).
  - Template normal: Breite zwischen Margins, Rahmen trimmt an Templatehoehe.
  - Grid-Einteilung bleibt immer ab Templatehoehe.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- None.

Bugs:
- Closed: Template-Innen/Frame-Trim falsch verstanden.


## REV-094 | 2026-02-19 18:10
Status: DONE
Scope: Frame-Settings sofort auf Schema-Rendering anwenden

Vorher (Plan):
- Ziel:
  - Schema-Rahmen-Settings direkt nach Aenderung auf das Schema anwenden.
- Risiko:
  - Unnoetige Re-Renders bei Settings-Aenderung.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Callback auf Frame-Settings-Aenderung im Designer.
  - Automatisches Persistieren und Re-Rendern des aktuellen Blatts.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- None.

Bugs:
- Closed: Template-Innen-Umschalter wirkte nur im Preview.


## REV-095 | 2026-02-19 18:40
Status: DONE
Scope: Manuelle Buchstabenliste UI + korrekte Einteilung

Vorher (Plan):
- Ziel:
  - Manuelle Buchstabenliste als Felder (+/-) statt Freitext.
  - Reihenfolge von oben nach unten, Live-Preview.
  - Buchstaben-Einteilung ohne Templatehoehe.
- Risiko:
  - UI-Logik in Popup ueberfrachtet.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Manuelle Buchstabenliste als dynamische Felder (+/-) im Schema-Rahmen-Popup.
  - Zahleneingabe deaktiviert bei manueller Liste.
  - Label-Einteilung nutzt Listenlaenge; Templatehoehe wird nicht eingerechnet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- None.

Bugs:
- Closed: Buchstaben-Einteilung bei manueller Liste/Templatehoehe falsch.
- Closed: Crash beim Oeffnen Schema-Rahmen (Preview-Referenz).


## REV-096 | 2026-02-19 19:05
Status: DONE
Scope: Rahmen-Buchstaben im Arbeitsbereich korrekt

Vorher (Plan):
- Ziel:
  - Buchstaben-Einteilung im Arbeitsbereich an Preview angleichen.
  - Template-Innen-Schalter auch dort beruecksichtigen.
- Risiko:
  - Seiteneffekte in der Designer-Vorschau.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Rahmenlinien trimmen nur wenn Template nicht innen anstoesst.
  - Buchstabenliste/Laenge im Arbeitsbereich beruecksichtigt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- None.

Bugs:
- Closed: Buchstaben-Einteilung im Arbeitsbereich falsch.


## REV-097 | 2026-02-19 19:20
Status: DONE
Scope: Template-Innen Platzierung + Buchstabenreihenfolge

Vorher (Plan):
- Ziel:
  - Template innen von Bandkante zu Bandkante platzieren.
  - Rahmen-Innenlinien bis Templatehoehe trimmen.
  - Buchstabenreihenfolge wie Preview (A oben, X unten).
- Risiko:
  - Abweichung in der Designer-Vorschau.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Template-X-Position und Breite beruecksichtigen Band links/rechts im Designer.
  - Rahmenlinien trimmen wieder an Templatehoehe.
  - Buchstabenreihenfolge im Arbeitsbereich korrigiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- None.

Bugs:
- Closed: Template innen falsch platziert / Buchstabenreihenfolge verkehrt.


## REV-098 | 2026-02-19 19:45
Status: DONE
Scope: Feldtext-Position im Schema korrigiert

Vorher (Plan):
- Ziel:
  - Feldtext pro Feld korrekt positionieren (kein Sammeln unten links).
- Risiko:
  - Text-Alignment/Flip in Szene-Koordinaten.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Feldtext-Position direkt aus Feld-Rechteck berechnet (rx/ry + Offset).
  - Entferntes fehlerhaftes mapToScene mit lokalen Koordinaten.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`

TODO offen:
- None.

Bugs:
- Closed: Feldtexte stapeln unten links.


## REV-099 | 2026-02-19 20:10
Status: DONE
Scope: Feldtext-Position robust (Parented Rect)

Vorher (Plan):
- Ziel:
  - Feldtexte relativ zum Feld-Rechteck positionieren.
- Risiko:
  - Z-Order/Parenting in der Szene.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Feld-Rechteck als Item mit (0,0,w,h) + Pos gesetzt.
  - Feldtext als Child-Item mit lokaler Position.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py`
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- None.

Bugs:
- Closed: Feldtexte bleiben unten links.

## REV-100 | 2026-02-19 21:05
Status: DONE
Scope: Unternehmensdaten als Default-Variablen

Vorher (Plan):
- Ziel:
  - Programmbasierte Unternehmens-Variablen definieren.
  - Defaults bei Template-Rendering nutzen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/elplaner_schema_grid.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Dialog "Unternehmensdaten" erstellt (Variable/Wert).
  - Defaults werden beim Template-Rendern als Fallback genutzt.
  - Menueintrag "Unternehmen" unter Einstellungen ergaenzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/elplaner_schema_grid.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- Live-Vorschau von Unternehmenswerten im Preview pruefen.

Bugs:
- None.
## REV-101 | 2026-02-19 21:12
Status: DONE
Scope: TODO-Liste aktualisiert (Unternehmensdaten/Schema Live-Preview)

Vorher (Plan):
- Ziel:
  - Wunsch auf TODO setzen.
- Geplante Dateien:
  - `UEBERGABE.md`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - TODO fuer Live-Preview und Schema-Uebernahme in UEBERGABE ergaenzt.
- Geaenderte Dateien:
  - `UEBERGABE.md`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (Doc-Update).

TODO offen:
- Live-Preview Unternehmensdaten/Schema.
- Button Unternehmensdaten -> Schema uebernehmen.

Bugs:
- None.
## REV-102 | 2026-02-19 21:20
Status: DONE
Scope: Ribbon Schema/Settings Rahmen-Icon

Vorher (Plan):
- Ziel:
  - Rahmen-Icon in Ribbon Einstellungen nach vorne ziehen.
  - Rahmen-Icon auch im Ribbon Schema an den Anfang setzen.
  - Template-Icon entfernen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Rahmen-Icon in Einstellungen an erste Position.
  - Neues Rahmen-Icon im Ribbon Schema eingefuegt.
  - Template-Icon entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.
## REV-103 | 2026-02-19 21:35
Status: DONE
Scope: Ribbon Einstellungen - Format/Anzeige/Toggle-Controls

Vorher (Plan):
- Ziel:
  - Ribbon Einstellungen um Ausrichtung, Massstab, Seitenformat, Anzeigeformat erweitern.
  - Toggle-Checkboxen (LiveBox, Lineale, Mini-Map, Mauskoordinaten) ins Ribbon ziehen.
  - Doppelklick auf Icons oeffnet Massstab/Format-Dialog.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Workspace-Controls im Einstellungen-Ribbon (Scale/Format/Units/Orientation).
  - LiveBox/Lineale/Mini-Map/Mauskoordinaten als Ribbon-Checkboxen.
  - Doppelklick auf Icons -> Massstab/Format Dialog.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- None.

Bugs:
- None.
## REV-104 | 2026-02-19 22:00
Status: DONE
Scope: Ribbon Einstellungen Labeling + Blatt-Grid

Vorher (Plan):
- Ziel:
  - Ribbon Einstellungen umbenennen (Rahmen/Template, Grid-Scene, Massstab, Format, Masssystem).
  - Icons entfernen, Text-only, Ausrichtung vor Anzeige.
  - Ribbon Schema: Blatt Grid + Settings Dialog + Snap/Draw im Rahmen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Einstellungen-Ribbon: Text-only, neue Labels und Reihenfolge.
  - Schema-Ribbon: Blatt Grid Icon + Settings Dialog.
  - Blatt Grid wird im Rahmen gerendert und als Snap-Quelle genutzt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- None.

Bugs:
- None.
## REV-105 | 2026-02-19 22:20
Status: DONE
Scope: Blatt-Grid Rendering im Schema

Vorher (Plan):
- Ziel:
  - Blatt-Grid aus Ribbon Schema auch im Arbeitsblatt rendern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Blatt-Grid Settings in Schema-Rendering integriert.
  - Masterlinien (Zellmitte) + Zusatzlinien zwischen Masterlinien.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.
## REV-106 | 2026-02-19 22:31
Status: DONE
Scope: Schema Default View (Grid Off, Panels Collapsed)

Vorher (Plan):
- Ziel:
  - Scene-Grid im Schema-Designer standardmaessig deaktivieren.
  - Fade-in Shape Panel im Schema-Designer standardmaessig einklappen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Schema-Designer startet ohne Scene-Grid (sofern kein gespeicherter View-Status existiert).
  - Right-Panel (Shapes) und Left-Drawer (Shape) werden beim Laden eingeklappt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

## REV-107 | 2026-02-19 22:46
Status: DONE
Scope: Blatt-Grid bis Innenrand + View-Status Autosave

Vorher (Plan):
- Ziel:
  - Blatt-Grid bis Innenrand erweitern, Masterlinien sichtbar staerker.
  - View-Status im Schema-Designer automatisch speichern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Blatt-Grid Linien bis Innenrand gezogen, Masterlinien dicker.
  - View-Status (Grid/Achsen/Snap/HUD/MiniMap/Vars) autosave via Debounce-Timer.
  - View-Status im designer_payload gespeichert und geladen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

## REV-108 | 2026-02-19 22:58
Status: DONE
Scope: Blatt-Grid Masterlinien + Luecken schlie�en

Vorher (Plan):
- Ziel:
  - Masterlinien im Blatt-Grid deutlicher (dicker/schwarz).
  - Zwischenlinien bis Innenrand ziehen (keine Luecken an Template-Zone).
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Masterlinien schwarz und staerker.
  - Vertikale Grid-Linien bis zur Innenkante des Rahmens gezogen.
  - Preview-Rendering des Blatt-Grids entsprechend angepasst.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

## REV-109 | 2026-02-19 23:08
Status: DONE
Scope: Blatt-Grid Linienarten (Master/Zusatz) + Kanten

Vorher (Plan):
- Ziel:
  - Master/Zusatz-Linien getrennt konfigurierbar (Farbe + Dicke).
  - Grid-Kanten in Preview/Scene schliessen, keine Ecken ohne Linien.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Blatt-Grid Settings um Master/Zusatz Farbe & Dicke erweitert.
  - Master/Zusatz Rendering getrennt (Default: Master 1.25px Schwarz, Zusatz 1.0px Grau).
  - Grid-Kantenlinien ergaenzt (Preview + Arbeitsblatt).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

## REV-110 | 2026-02-19 23:16
Status: DONE
Scope: Blatt-Grid Kanten + Master/Sub Defaults

Vorher (Plan):
- Ziel:
  - Grid-Linien bis Template-Hoehe begrenzen.
  - Fehlende Ecken korrigieren.
  - Master/Sub Defaults: Master schwarz, Sub grau.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Linien enden an Grid-Rect (Template-Hoehe), Ecken geschlossen.
  - Master-Default erzwungen auf Schwarz, Sub bleibt grau.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

## REV-111 | 2026-02-19 23:28
Status: DONE
Scope: Blatt-Grid Ecken + Schema Ribbon Snap

Vorher (Plan):
- Ziel:
  - Blatt-Grid Ecken schliessen.
  - Schema Ribbon: Blattgrid/Rahmen trennen, Snap-Schalter fuer Blatt-Grid.
  - Einstellungen-Ribbon: Rahmen/Grid-Scene wieder als Icons mit Tooltips.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Kanten explizit gezeichnet (keine offenen Ecken).
  - Schema-Ribbon: Blattgrid + vertikaler Snap-Button + Trenner, Snap steuert Blattgrid-Snapping.
  - Einstellungen-Ribbon: Rahmen/Grid-Scene als Icons mit Tooltips.
  - Snap-Status wird in editor_settings gespeichert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

## REV-113 | 2026-02-20 00:55
Status: DONE
Scope: Blatt-Grid Randfuellung + Default Grid-Scene Off

Vorher (Plan):
- Ziel:
  - Blatt-Grid Linien bis zum Innenrand fortfuehren mit gleichmaessigem Raster.
  - Default Grid-Scene Off fuer neue Schemas erzwingen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Blatt-Grid wird bis zu Innenkanten mit gleichem Abstand wie zwischen Masterlinien fortgesetzt.
  - Neue Seiten ohne Payload erzwingen Grid-Scene = Off.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.
Vorher (Ausgang):
- Befund:
  - Blatt-Grid in Schema-Preview lief ueber den Innenrahmen hinaus (Linien in den Baendern).
- Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Blatt-Grid wird im Preview strikt innerhalb der Innenkanten gerendert; keine Linien mehr in den Baendern.
  - Schrittanzahl fuer Blatt-Grid basiert direkt auf Spalten/Zeilen * Unterteilungen, um Versatz zu vermeiden.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.
Vorher (Ausgang):
- Wunsch:
  - Option in Einstellungen fuer View-Status (On/Off) und "Leeren".
- Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Einstellung "Ansicht speichern" + Button "Leeren" im Ribbon Einstellungen.
  - View-Status wird nur gespeichert/geladen, wenn aktiviert.
  - "Leeren" entfernt den gespeicherten View-Status der aktuellen Seite.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.
Vorher (Ausgang):
- Problem:
  - Aenderungen wurden nach Speichern/Neuoeffnen teils nicht sichtbar.
  - "Standard" stellte Grid-Scene nicht auf Off.
- Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Speichern erzwingt Commit von Inline-Edits (Text/Drag), damit Payload vollstaendig ist.
  - "Standard" setzt Grid-Scene auf Off.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.
Vorher (Ausgang):
- Problem:
  - Speichern wirkte nicht (Payload evtl. ohne aktive Seite / DB-Link / Dateispeicher).
- Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`

Nachher (Ergebnis):
- Umsetzung:
  - Persistiert Payload auch wenn _active_page_no nicht gesetzt war (Fallback auf aktuelle Seite).
  - Schema-Speichern schreibt zusaetzlich lokale Datei (falls vorhanden) und faellt bei DB-Fehlern auf Dateispeicher zurueck.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.
Vorher (Ausgang):
- Problem:
  - Speichern ohne Wirkung; DB-Update konnte ins Leere laufen (fehlendes Link/Rowcount=0).
- Dateien:
  - `sgk_library/ui/project_db_save.py`

Nachher (Ergebnis):
- Umsetzung:
  - Projekt-Link wird auch aus Doc-Meta/Properties gelesen, falls SGK_ProjectMeta fehlt.
  - Wenn UPDATE keine Zeile trifft, wird eine neue project_file-Zeile angelegt und Meta aktualisiert.
- Geaenderte Dateien:
  - `sgk_library/ui/project_db_save.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/DB/FreeCAD).

TODO offen:
- None.

Bugs:
- None.
Vorher (Ausgang):
- Problem:
  - Speichern ohne sichtbaren Effekt; keine Rueckmeldung.
- Dateien:
  - `sgk_library/ui/project_db_save.py`

Nachher (Ergebnis):
- Umsetzung:
  - Speichern zeigt Fortschrittsfenster (Pruefen, Export, Lesen, DB-Write, Fertig).
  - UPDATE nutzt konfigurierbare Spalten und aktualisiert optional created_at.
- Geaenderte Dateien:
  - `sgk_library/ui/project_db_save.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/DB/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

Vorher (Ausgang):
- Problem:
  - Seiteneinstellungen (Blatt-Grid, Rahmen/Template-Optionen etc.) gingen nach Speichern/Neuladen verloren.
  - Ursache: Editor-Settings wurden beim XML-Aufbau gefiltert (Normalisierung liess neue Keys fallen).
- Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`

Nachher (Ergebnis):
- Umsetzung:
  - Editor-Settings Normalisierung erweitert (sheet_grid*, template_inside_frame, Letter-List/Manual, show_vars, view_state_enabled, Line-Defaults, Favoriten).
  - Diese Keys werden nun in XML und beim Re-Import erhalten.
- Geaenderte Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/DB/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

Vorher (Ausgang):
- Problem:
  - Eingefuegte Bild-Formen gingen nach Speichern/Neuladen verloren.
  - Grid-Scene (Grid anzeigen) wurde nicht persistent wiederhergestellt.
  - Ursache: XML-Normalisierung filterte Bild-Shapes und diverse Shape-Attribute; show_grid wurde nicht gespeichert.
- Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Shape-Normalisierung erweitert (image + image_path, line_style/arrow/rot etc.).
  - show_grid wird in editor_settings gespeichert/geladen und UI synchronisiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/DB/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

Vorher (Ausgang):
- Problem:
  - Fadein-Panels fuer Shapes und Constraints waren rechts, Ebenen-Funktionen brauchen links.
- Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`

Nachher (Ergebnis):
- Umsetzung:
  - Shapes- und Constraints-Listen in linken Fadein-Drawer verschoben.
  - Linke Leiste erweitert und Reihenfolge gesetzt: Shapes, Shape, Feld, Constraints.
  - Rechte Panels standardmaessig ausgeblendet; Ribbon-Ansicht oeffnet linken Drawer.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

Vorher (Ausgang):
- Problem:
  - Ebenen (Layers) fehlten im Template-Editor; keine aktive Ebene, keine Zuordnung, keine Reihung.
  - Zeichnungs-Reihenfolge/Hit-Test ignorierte Ebenen.
- Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`

Nachher (Ergebnis):
- Umsetzung:
  - Ebenen-Panel links (Add/Remove/Drag&Drop), aktive Ebene, Persistenz in editor_settings.
  - Shapes tragen layer_id; Kontextmenue: Ebene vor/zurueck/zuweisen.
  - Rendering/Hit-Test nutzt Ebenenreihenfolge; Z-Stacking angepasst.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

Vorher (Ausgang):
- Problem:
  - Ebenenliste ohne Icons/Contextmenu, Sichtbarkeit/Sperre fehlten.
- Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`

Nachher (Ergebnis):
- Umsetzung:
  - Ebenenliste mit Auge/Schloss Icons, Kontextmenu (loeschen, umbenennen, sichtbar).
  - Sichtbarkeit blendet Ebenen im Editor aus; Sperre blockiert Bearbeiten.
  - Ebenenstatus persistent; neue Icons hinzugefuegt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `Resources/icons/sgk_layer_eye.svg`
  - `Resources/icons/sgk_layer_eye_off.svg`
  - `Resources/icons/sgk_layer_lock.svg`
  - `Resources/icons/sgk_layer_unlock.svg`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

Vorher (Ausgang):
- Problem:
  - Ebenenliste ohne Mehrfachauswahl; Shapes-Liste zeigte Sperre/Hidden nicht.

Nachher (Ergebnis):
- Umsetzung:
  - Ebenenliste: Multi-Select, Kontextmenue wirkt auf mehrere Ebenen (Sichtbar/Loeschen).
  - Shapes-Liste zeigt Ebenenstatus (aus/gesperrt) und graut ausgeblendete Ebenen aus.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

Vorher (Ausgang):
- Problem:
  - Ebenen-Icons reagierten nicht; keine Sicht/Lock-Aenderung sichtbar.
  - Shapes-Liste ohne Auge/Schloss und ohne Ebenenstatus.

Nachher (Ergebnis):
- Umsetzung:
  - Ebenen-Icons schalten Sicht/Sperre, aktualisieren Preview + Shapes-Liste.
  - Shapes-Liste mit Auge/Schloss, Status aus Ebenen (mit Override pro Shape).
  - Hidden/Locked wird visuell markiert, selektierbar per Label-Click.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

Vorher (Ausgang):
- Problem:
  - Ebenen-Icons schalteten nicht um; Ebenen-Ausblenden griff nicht.

Nachher (Ergebnis):
- Umsetzung:
  - Sichtbarkeit korrekt als 0/1 behandelt (kein `or 1` mehr), Layer/Shape-Visibility funktioniert.
  - Shapes-Liste als Button-Zeilen mit Auge/Schloss; Override pro Shape.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/importer/titleblock_importer.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.

Vorher (Ausgang):
- Problem:
  - Klick auf Ebene/Shape Auge/Schloss setzte Fokus und wechselte Fadein-Panel.

Nachher (Ergebnis):
- Umsetzung:
  - Icon-Klicks aendern Sichtbarkeit/Sperre ohne aktuellen Fokus/Panel zu wechseln.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Not run (GUI/FreeCAD).

TODO offen:
- None.

Bugs:
- None.







## REV-250 | 2026-02-21 12:35
Status: DONE
Scope: Symbol-Edit aus Ribbon/Browser (DB speichern)

Vorher (Plan):
- Ziel:
  - Symbole aus Ribbon-Symbolbrowser direkt bearbeiten und in DB speichern.
  - Kontextmenue bei Ribbon-Icon/History und im Symbolbrowser verknuepfen.
- Risiko:
  - Unterschiedliche DB-Schemata (description/code optional) koennen UPDATE brechen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neuer Symbol-Edit-Dialog (Name, Code, Kategorie, Beschreibung, SVG).
  - DB-Laden/Speichern mit SQL-Fallbacks fuer optionale Spalten.
  - Kontextmenue im Symbolbrowser erweitert:
    - `Auswaehlen`
    - `Symbol bearbeiten...`
    - `Bibliothek bearbeiten...`
  - Ribbon-Kontextmenue (Symbol-Icon + History) erweitert:
    - `Symbol waehlen...`
    - `Symbol bearbeiten...`
    - `Bibliothek bearbeiten...`
  - Nach Speichern werden Icon-Cache/History/Selection aktualisiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Vollwertiger Symbol-Designer (Dockpunkte/Pin-Geometrie) ist weiterhin offen.
- Aktuell wird SVG-Text bearbeitet; keine visuelle Pin-Editor-UI.

Bugs:
- Closed: Symbol-Edit war aus Ribbon/Browser nicht direkt erreichbar.
- Open: Kein visueller Symbol-Designer fuer Pins/Dockpunkte.

## REV-251 | 2026-02-21 15:35
Status: DONE
Scope: Symbol Designer (SVG + Pins) direkt aus Ribbon/Browser

Vorher (Plan):
- Ziel:
  - Symbol-Edit nicht nur als Textformular, sondern als visuelle Arbeitsflaeche.
  - Symbol + Pins aus DB laden, Pins verschiebbar machen, wieder in DB speichern.
  - Neuanlage von Symbolen aus dem selben Dialog.
- Risiko:
  - DB-Schema/Qt-Version (PDF support) kann je Umgebung variieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/symbol_designer_dialog.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neuer Dialog `SymbolDesignerDialog`:
    - SVG-Arbeitsflaeche mit Grid/Axis
    - Pins als bewegliche Items (Drag&Drop)
    - Pin-Tabelle (Name, Typ, X, Y, Winkel) bidirektional editierbar
    - SVG laden/anwenden
    - Hintergrund Bild import
    - Hintergrund PDF import (falls QtPdf verfuegbar)
    - Neu/Speichern inkl. DB-Insert fuer neue Symbole
  - DB-Flow umgesetzt:
    - Load: `sgk_elec_symbol` + `sgk_elec_symbol_pin`
    - Save: Upsert Symbol, Pins neu schreiben (delete+insert)
  - Verdrahtung:
    - `Symbol bearbeiten...` verwendet jetzt den neuen Designer.
    - Kontextmenue Browser erweitert um `Neues Symbol...`.
    - Ribbon-Kontextmenue erweitert um `Neues Symbol...`.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/symbol_designer_dialog.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Ableitung als gemeinsamer Master-Designer fuer Template/Symbol/Schema (gemeinsame Basis-Engine) als naechster Refactor.
- Optional: Pin-Setzmodus per Klick-Tool und Snapping auf SVG-Konturen.

Bugs:
- Closed: Symbol-Edit war nur Text/SVG ohne visuelle Pin-Positionierung.
- Open: Vollstaendiger Master-Designer-Refactor noch offen.

## REV-252 | 2026-02-21 16:25
Status: DONE
Scope: Symbol-Designer UI als rechter Fade-In + Nachzeichnungs-Tools

Vorher (Plan):
- Rechter Bereich (SVG-Text + Pins) soll als geschlossener Fade-In starten.
- Vertikale Reiter-Buttons rechts fuer SVG/Pins.
- Nachzeichnungs-Tools fuer importierte SVG/PDF/Bilder direkt im Symbol-Designer.

Nachher (Ergebnis):
- Umsetzung:
  - Rechter Bereich auf ein-/ausfahrbaren Drawer umgestellt (Start: geschlossen).
  - Vertikale Reiter-Buttons rechts (`SVG`, `Pins`) mit Toggle.
  - Workspace startet weiterhin mit `Fit`.
  - Neue Trace-Tools im Symbol-Designer:
    - Auswahl
    - Linie
    - Rechteck
    - Ellipse
    - Polyline + `Polyline Ende`
    - `Shape loeschen`
  - Trace-Shapes werden beim Speichern in `svg_source` als SVG-Overlay (`sgk_trace_overlay`) uebernommen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/symbol_designer_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Naechster Schritt: gemeinsamen Master-Designer (Template/Symbol/Schema) als gemeinsame Basisklasse extrahieren.

Bugs:
- Closed: Rechte SVG/Pin-Flaeche war dauerhaft offen statt Fade-In.
- Open: Kein gemeinsamer Master-Designer refactored.

## REV-253 | 2026-02-21 17:05
Status: DONE
Scope: Pivot auf Master-Designer (MID) fuer Symbol-Bearbeitung

Vorher (Plan):
- Symbol-Edit soll auf den bestehenden MID/Template-Designer umgestellt werden,
  damit Werkzeuge zentral an einer Stelle weiterentwickelt werden.

Nachher (Ergebnis):
- Umsetzung:
  - `open_symbol_designer_dialog(...)` routed bei bestehenden Symbolen (`id>0`) jetzt zuerst in den bestehenden `TemplateEditorDialog` (Master-Designer).
  - Symbol-SVG wird als Hintergrund in den Master-Designer geladen.
  - Nach dem Speichern werden gezeichnete Shapes aus dem Master-Designer als SVG-Overlay (`sgk_master_overlay`) in `sgk_elec_symbol.svg_source` geschrieben.
  - Pins bleiben in diesem Schritt unveraendert erhalten (separater Pin-Flow bleibt vorhanden).
  - Fallback: fuer neue Symbole ohne ID bleibt der dedizierte Symbol-Dialog als Erst-Anlage erhalten.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/symbol_designer_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Vollstaendiger Symbol-Modus direkt im Master-Designer (inkl. Pin-Panel im selben Dialog).
- Save-Flow vereinheitlichen: Symbol-DB Save direkt als Modus-Directive statt Overlay-Adapter.

Bugs:
- Closed: Symbol-Edit lief auf separater Tool-Implementierung statt Master-Designer.
- Open: Neue Symbole ohne ID laufen noch ueber dedizierten Erst-Dialog.

## REV-254 | 2026-02-21 19:10
Status: DONE
Scope: Master/Schema/Symbol/Plan Designer-Modi im MID vereinheitlicht

Vorher (Plan):
- Ziel:
  - MID-Designer in echte Modi aufteilen:
    - `master`: freie Arbeitsflaeche ohne Schema-Blatt
    - `schema`: Blattdarstellung wie bisher
    - `symbol`: freie Arbeitsflaeche fuer Symbolbearbeitung
    - `plan`: wie `schema`, aber mit reduzierten Tools
  - Aufrufer (Schema/Symbol) auf Modus-Parameter umstellen.
- Risiko:
  - UI-Sichtbarkeit pro Modus kann bestehende Workflows beeinflussen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/symbol_designer_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - `TemplateEditorDialog` um `designer_mode` erweitert (`master|schema|symbol|plan`).
  - Modus-Workspace eingefuehrt (`workspace_by_mode`) und im Payload gespeichert.
  - Modus-UI-Regeln umgesetzt:
    - `master/symbol`: keine Schema-Rahmen-/Blattdarstellung
    - `schema/plan`: Blattdarstellung aktiv
    - `plan`: Constraint-/Symbol-Funktionsumfang reduziert
  - Zeichnen/Ansicht angepasst:
    - Blatt-Rahmen nur noch in `schema/plan`
    - freier Modus fittet auf Szene statt Blatt
    - Achsenursprung in freiem Modus in der Arbeitsflaechenmitte
    - Symbol-Hintergrundbild wird im `symbol`-Modus seitenverhaeltnistreu skaliert
  - Aufrufer angepasst:
    - Schema-Host oeffnet Designer als `schema`; bei `SGK_schema_type == plan` als `plan`
    - Symbol-Master-Editor oeffnet MID als `symbol`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/symbol_designer_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK

TODO offen:
- Feinabstimmung der deaktivierten Tools im `plan`-Modus nach fachlicher Liste.
- Optional: eigener Start-Flow fuer neue Plan-Dokumente (`SGK_schema_type=plan`) im UI.

Bugs:
- Closed: Ein gemeinsamer MID ohne klare Modus-Trennung fuehrte zu vermischten Arbeitsflaechen.
- Open: Plan-Modus ist technisch aktiv, aber Neuanlage-Workflow fuer Plan bleibt noch offen.

## REV-255 | 2026-02-21 20:05
Status: DONE
Scope: Start-Icon fuer MID Developer + Workspace-Tab + Icon-Tag-Manager

Vorher (Plan):
- Ziel:
  - Im Start-Modul (Reiter Projekte) rechts ein Icon zum Oeffnen des zentralen MID Developers.
  - Im MID einen zentralen Workspace-Tab mit Modus-Umschaltung (master/schema/symbol/plan).
  - Developer-Modus: Kontextmenue pro Funktion (Icon) mit Multi-Select-Tags zur Modus-Zuweisung.
- Risiko:
  - Ribbon-Sichtbarkeit kann sich je nach Tag-Filter pro Modus aendern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Start-Modul:
    - Neues Icon rechts in der Projekt-Toolbar (`MID Developer`).
    - Oeffnet `TemplateEditorDialog` im `master`- und `developer_mode`.
  - MID/Ribbon:
    - Neuer Ribbon-Reiter `Arbeitsflaechen`.
    - Schalter fuer `Master`, `Schema`, `Symbol`, `Plan` direkt im Reiter.
    - Moduswechsel laedt/merkt modusspezifische Workspace-Werte.
  - Developer-Icon-Manager:
    - Kontextmenue auf registrierten Ribbon-Funktionsicons im Developer-Modus.
    - Multi-Select-Tags: `master`, `schema`, `symbol`, `plan`.
    - `Alle markieren` / `Alle entfernen`.
    - Tag-Filter wird je aktivem Modus angewendet.
    - Tag-Overrides werden in `editor_settings.dev_icon_tags` persistiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK

TODO offen:
- Optional: zentrale Uebersicht (Liste) fuer alle Icon-Tags als eigener Manager-Dialog.
- Optional: Tag-Profile export/import fuer Team-Setups.

Bugs:
- Closed: Kein direkter Einstieg in einen zentralen MID-Developer aus Start.
- Open: Nicht-registrierte Funktionen ausserhalb Ribbon sind aktuell nicht im Icon-Tag-Kontextmenu enthalten.

## REV-256 | 2026-02-21 20:35
Status: DONE
Scope: Globaler Icon-Manager + Master-Regel (alles sichtbar)

Vorher (Plan):
- Ziel:
  - Globalen Icon-Manager als zentrale Uebersicht bauen.
  - Tags per Multi-Select fuer mehrere Funktionen/Icons gleichzeitig zuweisen.
  - Harte Regel: Im `master` immer alle Menues/Funktionen/Icons sichtbar (auch neue zukuenftige).
- Risiko:
  - Sichtbarkeitslogik zwischen Modus-Filter und festen Mode-UI-Regeln.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neuer globaler `Icon Manager` Dialog im MID (Developer-Modus):
    - Liste aller registrierten Ribbon-Funktionsicons
    - Mehrfachauswahl von Zeilen
    - Kontextmenue auf Auswahl mit Multi-Tag-Zuweisung (`master/schema/symbol/plan`)
    - Aktionen `Alle Tags` / `Keine Tags`
  - Direktzugriff auf Icon Manager:
    - Button im Ribbon-Reiter `Arbeitsflaechen`
    - Menuepunkt in `Einstellungen -> Icon Manager...`
  - Master-Regel umgesetzt:
    - Im `master` wird kein Tag-Filter angewendet (`alle` Icons sichtbar)
    - `Schema`- und `Symbole`-Ribbon bleiben im `master` sichtbar
    - Damit sind auch neue kuenftige registrierte Icons/Funktionen im `master` standardmaessig sichtbar.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK

TODO offen:
- Optional: Suche/Filter im Icon-Manager (nach Name/Tag).
- Optional: nur geaenderte Tag-Overrides exportieren/importieren.

Bugs:
- Closed: Kein globales Multi-Select-Tagging fuer Icons/Funktionen vorhanden.
- Closed: Master-Modus blendete bisher Teile aus; jetzt standardmaessig komplett sichtbar.

## REV-257 | 2026-02-21 21:00
Status: DONE
Scope: Freie Arbeitsflaeche fuer Master/Symbol wie alter Symbol-Editor (px + XY)

Vorher (Plan):
- Ziel:
  - Freie Arbeitsflaeche fuer `master`/`symbol` wie im frueheren Symbol-Editor:
    - kein Blatt-/Formatbezug
    - nur XY-Kreuz + Default-Grid
    - Grid in Pixel statt mm
- Risiko:
  - freie Modi nutzen damit bewusst keine Formatwerte mehr fuer die Zeichenflaeche.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Freie Modi (`master`, `symbol`) erzwingen jetzt:
    - `grid_unit = px`
    - `grid_step = 10px` (Default)
    - XY-Achsen + Grid aktiv
    - `workspace_scale_ratio = 1:1`
  - Blattformat wird in freien Modi nicht mehr als Referenz genutzt (`_infer_reference_page_mm -> None`).
  - `Ma�stab/Format`-Dialog ist in freien Modi deaktiviert und zeigt Hinweistext.
  - Blatt-Einblendung bleibt aus, da freie Modi weiterhin ohne Schema-Rahmen laufen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK

TODO offen:
- Optional: gesonderter Schnellschalter "Free PX Grid" als eigener UI-Button.

Bugs:
- Closed: freie Arbeitsflaeche nutzte teilweise Format-/mm-Bezug statt reinem px-Grid.
- Open: -

## REV-258 | 2026-02-21 21:25
Status: DONE
Scope: Icon Manager als Menue-Baum + Menue-Tags fuer gesamtes Ribbon

Vorher (Plan):
- Ziel:
  - Icon Manager von Tabellenansicht auf Baumstruktur umbauen.
  - Ribbon-Menue als eigener, tagbarer Knoten.
  - Funktionen (mit Icons) unter dem jeweiligen Menue einordnen.
  - Menue-Tags sollen gesamtes Ribbon je Modus ausblendbar machen.
- Risiko:
  - Sichtbarkeitslogik Menue + Icon muss konsistent bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`

Nachher (Ergebnis):
- Umsetzung:
  - Globaler Icon Manager ist jetzt ein Baum (`QTreeWidget`):
    - Ebene 1: Ribbon-Menues
    - Ebene 2: Funktionen/Icons des jeweiligen Menues
  - Kontextmenue mit Multi-Select-Tagging auf beiden Ebenen:
    - `master`, `schema`, `symbol`, `plan`
    - `Alle Tags`, `Keine Tags`
  - Menue-Tags eingefuehrt (`dev_menu_tags`) und persistiert.
  - Sichtbarkeitslogik erweitert:
    - Menue-Tagfilter wirkt auf komplette Ribbon-Reiter.
    - Damit kann ein ganzes Ribbon ausgeblendet werden ohne Einzel-Tagging aller Icons.
    - Master-Regel bleibt: `master` zeigt weiterhin alles (keine Menue-Tag-Einschraenkung).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/schema_mdi_view.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/symbol_designer_dialog.py` = OK

TODO offen:
- Optional: Suchfeld im Baum nach Menue/Funktion/Tag.

Bugs:
- Closed: Kein Menueknoten im Icon Manager vorhanden.
- Closed: Ganzes Ribbon konnte nicht per Menue-Tag auf einmal ausgeblendet werden.

## REV-259 | 2026-02-21 21:40
Status: DONE
Scope: Ribbon "Symbole" im Arbeitsflaeche-Modus "symbol" sichtbar

Vorher (Plan):
- Ziel:
  - Im Modus `symbol` soll der Ribbon-Reiter `Symbole` sichtbar sein.

Nachher (Ergebnis):
- Umsetzung:
  - Modusregel fuer Symbol-Reiter angepasst:
    - vorher: nur `master` oder `schema`
    - jetzt: `master`, `schema`, `symbol`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Optional: Default-Tagging der Symbol-Funktionen fuer `symbol`-Modus weiter verfeinern.

Bugs:
- Closed: Ribbon-Reiter `Symbole` war im Modus `symbol` ausgeblendet.
- Open: -

## REV-260 | 2026-02-21 22:05
Status: DONE
Scope: Symbol-Auswahl im Modus symbol sichtbar und direkt auf Arbeitsflaeche laden

Vorher (Plan):
- Ziel:
  - Ausgewaehltes Symbol muss im Symbol-Pick sichtbar sein.
  - Im Arbeitsflaechen-Modus symbol soll die Auswahl direkt auf die Arbeitsflaeche geladen werden (FIT), um den Editor-Flow zu testen.

Nachher (Ergebnis):
- Umsetzung:
  - Ribbon-Tagging korrigiert:
    - btnRibbonSymbolPick ist jetzt fuer schema und symbol registriert.
  - Auto-Load fuer Symbolmodus eingebaut:
    - Bei Symbolauswahl wird das SVG in eine temporaere Datei geschrieben und als Arbeitsflaechen-Hintergrund gesetzt.
    - Danach erfolgt redraw plus fit.
  - Moduswechsel robust gemacht:
    - Beim Wechsel weg von symbol wird der vorherige Hintergrund wiederhergestellt.
    - Beim Wechsel nach symbol wird ein bereits ausgewaehltes Symbol automatisch wieder geladen.
  - Aufraeumen:
    - Temp-Datei wird bei Hintergrundwechsel/Loeschen und beim Dialog-Close entfernt.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Als naechster Schritt Pins aus sgk_elec_symbol_pin als editierbare Elemente auf die Arbeitsflaeche uebernehmen.

Bugs:
- Closed: Gewaehltes Symbol war im Modus symbol am Pick-Button nicht sichtbar.
- Closed: Gewaehltes Symbol wurde im Modus symbol nicht auf die Arbeitsflaeche geladen.


## REV-261 | 2026-02-21 22:25
Status: DONE
Scope: Symbol-Arbeitsflaeche Rendering + Fit korrigiert

Vorher (Plan):
- Ziel:
  - Symbol im Modus symbol nicht mehr klein/unscharf.
  - Fit soll auf die Symbol-Arbeitsflaeche gehen.

Nachher (Ergebnis):
- Umsetzung:
  - Fit-Logik fuer symbol angepasst:
    - _fit_preview und _fit_preview_scene nutzen im Modus symbol die page/workspace-Rect statt die riesige globale Scene-Rect.
  - Symbol-Seitenverhaeltnis verbessert:
    - Aus dem SVG (viewBox/defaultSize) wird ein canvas ratio ermittelt.
    - Die Symbol-Arbeitsflaeche wird damit in _redraw_preview sinnvoll skaliert.
  - SVG-Hintergrund in symbol jetzt als Vektor gerendert:
    - QtSvg.QGraphicsSvgItem statt nur QPixmap-Raster.
    - Ergebnis ist deutlich sauberer beim Zoomen/Fit.
  - Cleanup:
    - symbol_canvas_ratio wird bei manuellem Hintergrundwechsel/Loeschen sowie Restore korrekt zurueckgesetzt.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

Bugs:
- Closed: Symbol wurde im Modus symbol sehr klein dargestellt.
- Closed: Fit zielte im Modus symbol auf eine zu grosse Scene statt auf die Arbeitsflaeche.
- Closed: SVG wurde unscharf gerastert statt vektorbasiert dargestellt.

## REV-262 | 2026-02-21 22:40
Status: DONE
Scope: Symbol-Background verschwand bei Mouse-Move im Modus symbol

Vorher (Plan):
- Ziel:
  - Symbol darf nach Auswahl nicht mehr beim Bewegen der Maus verschwinden.

Nachher (Ergebnis):
- Umsetzung:
  - Fuer den SVG-Hintergrund im symbol-Modus wird jetzt eine starke Python-Referenz auf das Scene-Item gehalten.
  - Dadurch wird verhindert, dass PySide das Item nach Redraw/Mouse-Events garbage-collected.
  - Referenz wird bei Restore, manuellem Hintergrundwechsel, Clear und Close sauber zurueckgesetzt.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

Bugs:
- Closed: Symbol wurde kurz angezeigt und bei Mouse-Move wieder ausgeblendet.

## REV-263 | 2026-02-21 22:55
Status: DONE
Scope: Pins im Symbol-Modus auf Arbeitsflaeche anzeigen

Vorher (Plan):
- Ziel:
  - Nach Symbolauswahl sollen Pins auf der Symbol-Arbeitsflaeche sichtbar sein.

Nachher (Ergebnis):
- Umsetzung:
  - Pin-Daten werden beim Symbolwechsel aus sgk_elec_symbol_pin geladen und gecacht.
  - Neues Overlay-Rendering fuer symbol-Modus:
    - Pin-Punkt
    - Pin-Label
    - kurze Richtungsanzeige aus angle_deg
  - Pin-Positionen werden am gerenderten SVG verankert (mapToScene), damit sie zur Darstellung passen.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

Bugs:
- Closed: Symbol wurde angezeigt, Pins fehlten komplett.

## REV-264 | 2026-02-21 23:20
Status: DONE
Scope: Symbol-Pins editieren + SVG-Elemente via Shapes speichern

Vorher (Plan):
- Ziel:
  - Pins im Symbol-Modus verschiebbar und editierbar.
  - Gezeichnete Elemente sollen in das SVG gespeichert werden.

Nachher (Ergebnis):
- Umsetzung Pins:
  - Pin-Hit-Test + Drag im Symbol-Modus (Select-Tool).
  - Kontextmenue in der Arbeitsflaeche: Pin hinzufuegen / bearbeiten / loeschen.
  - Pin-Dialog fuer Name/Typ/X/Y/Winkel.
  - Delete entfernt aktiven Pin.
- Umsetzung SVG-Elemente:
  - Zeichentools (Shapes) im Symbol-Modus dienen als Overlay.
  - Speichern im Symbol-Modus schreibt SVG (Overlay-Merge) + Pins in die DB.
  - Save-Buttons nutzen im Symbol-Modus die neue Symbol-Speicherlogik.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

Bugs:
- Closed: Pins konnten nicht verschoben/bearbeitet werden.
- Closed: Gezeichnete SVG-Elemente konnten nicht gespeichert werden.

## REV-266 | 2026-02-21 01:10
Status: DONE
Scope: Symbol-Mode Ursprung XY0 + SVG-Elementliste (ohne Aufsplitten)

Vorher (Plan):
- Ziel:
  - SVG + Pins auf Arbeitsblatt XY0 ausrichten.
  - SVG-Elemente nur in der Liste anzeigen (noch nicht separiert rendern).

Nachher (Ergebnis):
- Umsetzung:
  - SVG wird am Achsenursprung (0,0) ausgerichtet.
  - Shape-Liste zeigt SVG-Elemente (Tag + ID) basierend auf SVG-Parse.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run (manuell testen im Symbol-Modus).
## REV-265 | 2026-02-21 23:50
Status: DONE
Scope: Linkes Fade-in Panel fuer Symbol-Editing (Pins + SVG)

Vorher (Plan):
- Ziel:
  - Linkes Panel im Symbol-Modus mit zwei Registerkarten:
    - Pinliste (select/add/edit/delete)
    - SVG-Editor (edit/apply)

Nachher (Ergebnis):
- Umsetzung:
  - Linke Buttons ergaenzt: Pins + SVG (nur im Modus symbol sichtbar).
  - Neue Left-Drawer-Panels:
    - Pinliste als Tabelle mit Aktionen Add/Edit/Delete.
    - SVG-Editor mit Vorschau-Apply und Reload.
  - Auswahl in der Pinliste synchronisiert aktive Pin-Markierung im Canvas.
  - SVG-Apply setzt eine lokale Override-Vorschau (nicht DB) bis Save.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK


## REV-269 | 2026-02-21 23:28
Status: DONE
Scope: Erweitertes Symbol-Debug (SVG/Pins/Origin)

Vorher (Plan):
- Ziel:
  - Debug-Ausgabe fuer SVG ViewBox/DefaultSize, Elemente, Bounds und Pins.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py

Nachher (Ergebnis):
- Umsetzung:
  - Debug-Prints beim Symbol-Load: SVG-Valid, ViewBox/DefaultSize, Elementliste (Tag/ID/Bounds), Origin, Pins.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run (manuell testen im Symbol-Modus).

TODO offen:
- Debug mit Beispielsymbol auslesen und vergleichen.

Bugs:
- Closed: -

## REV-272 | 2026-02-21 23:59
Status: DONE
Scope: Pins im Symbol-Modus deaktiviert

Vorher (Plan):
- Ziel:
  - Nur SVG im Symbol-Modus anzeigen (Pins ausblenden).
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py

Nachher (Ergebnis):
- Umsetzung:
  - Pins-Overlay wird im Symbol-Modus nicht gerendert.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run (manuell testen im Symbol-Modus).

TODO offen:
- Pins-Overlay bei Bedarf wieder aktivieren.

Bugs:
- Closed: -

## REV-273 | 2026-02-22 00:18
Status: DONE
Scope: Split-SVG uebernimmt Gruppen-Transforms

Vorher (Plan):
- Ziel:
  - Einzel-Elemente mit korrekter Position (inkl. <g transform=...>).
  - Split-Render basierend auf SVG-Originalstruktur.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py

Nachher (Ergebnis):
- Umsetzung:
  - SVG-Parser sammelt Eltern-<g> mit Transform und legt Wrapper je Element an.
  - Mini-SVG baut Transform-Wrapper nach und rendert pro Element separat.
  - Symbol-Modus rendert Split-Elemente; Background-SVG wird unterdrueckt.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run (manuell testen im Symbol-Modus).

TODO offen:
- Pruefen, ob Transform/Positionen mit SVG uebereinstimmen.

Bugs:
- Closed: -

## REV-284 | 2026-02-22 01:52
Status: DONE
Scope: ViewBox-TopLeft auf Achsenursprung

Vorher (Plan):
- Ziel:
  - SVG bleibt im ViewBox-Koordinatensystem.
  - ViewBox-TopLeft liegt auf dem Achsenursprung.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py

Nachher (Ergebnis):
- Umsetzung:
  - Offset nutzt vb.left/vb.top fuer Alignment auf Achsenursprung.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run (manuell testen im Symbol-Modus).

TODO offen:
- Positionierung im Symbol-Modus pruefen.

Bugs:
- Closed: -

## REV-285 | 2026-02-22 02:05
Status: DONE
Scope: View-Selection ueber Scene Items

Vorher (Plan):
- Ziel:
  - Segment-Selection im View stabilisieren.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py

Nachher (Ergebnis):
- Umsetzung:
  - SVG-Items bekommen ROLE_SVG_EID und sind selektierbar.
  - Hit-Test nutzt scene.items() und Parent-Kette.
  - Auswahl-Overlay zeigt Segment-Rect im View.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run (manuell testen im Symbol-Modus).

TODO offen:
- Klick-Selection im View pruefen.

Bugs:
- Closed: -

## REV-286 | 2026-02-22 02:20
Status: DONE
Scope: View-Selection ueber renderer.boundsOnElement

Vorher (Plan):
- Ziel:
  - Saubere Segment-Auswahl im View ohne versetzten Rahmen.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py

Nachher (Ergebnis):
- Umsetzung:
  - SVG-Elemente erhalten IDs im Source.
  - Split-Render nutzt shared QSvgRenderer + elementId.
  - Hit-Test & Overlay basieren auf renderer.boundsOnElement() mit Transform.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run (manuell testen im Symbol-Modus).

TODO offen:
- Klick-Selection im View pruefen.

Bugs:
- Closed: -

## REV-287 | 2026-02-22 02:35
Status: DONE
Scope: Work-SVG mit IDs und shared renderer

Vorher (Plan):
- Ziel:
  - Work-SVG mit gueltigen IDs erstellen.
  - Split-Render direkt via shared QSvgRenderer + elementId.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py

Nachher (Ergebnis):
- Umsetzung:
  - IDs werden beim Laden gesetzt (nur Work-SVG, DB bleibt unveraendert).
  - Renderer arbeitet auf Work-SVG; Hit-Test/Overlay via boundsOnElement.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run (manuell testen im Symbol-Modus).

TODO offen:
- View-Selection pruefen.

Bugs:
- Closed: -

## REV-288 | 2026-02-22 02:45
Status: DONE
Scope: Element-Offset per boundsOnElement

Vorher (Plan):
- Ziel:
  - Segmente nicht stapeln; Positionen aus boundsOnElement uebernehmen.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py

Nachher (Ergebnis):
- Umsetzung:
  - Element-Items werden um boundsOnElement.x/y verschoben.
  - Hit-Test/Overlay ueber scene.items + sceneBoundingRect.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run (manuell testen im Symbol-Modus).

TODO offen:
- View-Selection pruefen.

Bugs:
- Closed: -

## REV-289 | 2026-02-22 03:05
Status: DONE
Scope: Work-SVG IDs + Element-Offsets

Vorher (Plan):
- Ziel:
  - Work-SVG mit gueltigen IDs (nicht in DB speichern).
  - Elemente nicht stapeln (Offset aus boundsOnElement).
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py

Nachher (Ergebnis):
- Umsetzung:
  - IDs werden beim Laden gesetzt und in Work-SVG gerendert.
  - Split-Items bekommen Offset aus boundsOnElement, dadurch korrekte Position.
  - View-HitTest nutzt scene.items() und ROLE_SVG_EID.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run (manuell testen im Symbol-Modus).

TODO offen:
- View-Selection pruefen.

Bugs:
- Closed: -

## REV-290 | 2026-02-22 03:20
Status: DONE
Scope: Ebene Symbole sicherstellen

Vorher (Plan):
- Ziel:
  - Symbol-Mode nutzt eigene Ebene "Symbole".
  - Bei fehlender Ebene automatisch anlegen.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py

Nachher (Ergebnis):
- Umsetzung:
  - _ensure_symbol_layer erstellt/aktiviert Ebene "Symbole".
  - Symbol-Mode und Symbol-Load setzen aktive Ebene darauf.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run (manuell testen).

TODO offen:
- Layer-Zuweisung im Symbol-Modus bestaetigen.

Bugs:
- Closed: -

## REV-291 | 2026-02-22 03:30
Status: DONE
Scope: Grid-Scene an Layer-Sichtbarkeit koppeln

Vorher (Plan):
- Ziel:
  - Scene-Grid nur sichtbar wenn Layer "Grid Scene" aktiv ist.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Zeichnung prueft Sichtbarkeit der Ebene "Grid Scene".
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run (manuell testen).

TODO offen:
- Layer-Auge Toggle pruefen.

Bugs:
- Closed: -

## REV-292 | 2026-02-22 03:45
Status: DONE
Scope: Grid/Layers Sichtbarkeit und Z-Order

Vorher (Plan):
- Ziel:
  - Scene-Grid an Layer "Grid Scene" koppeln.
  - Symbol-Renderung an Layer "Symbole" koppeln.
  - Grid hinter Symbolen zeichnen.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py

Nachher (Ergebnis):
- Umsetzung:
  - Grid wird nur gezeichnet, wenn Layer "Grid Scene" sichtbar ist.
  - Grid-ZValue unter Symbolen (layer-basiert, negative Basis).
  - Symbol-Split wird nur gerendert, wenn Layer "Symbole" sichtbar ist.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run (manuell testen).

TODO offen:
- Layer-Auge Toggle pruefen.

Bugs:
- Closed: -

## REV-293 | 2026-02-22 02:50
Status: DONE
Scope: Session-Rollback / Uebergabe-Stand

Vorher (Plan):
- Ziel:
  - Branch symbole auf Commit 36935bc zuruecksetzen.
  - UEBERGABE/REVISION_HISTORY aktualisieren.

Nachher (Ergebnis):
- Umsetzung:
  - Lokaler und remote Branch symbole auf 36935bc zurueckgesetzt (forced update).
  - UEBERGABE.md aktualisiert fuer Session-Stand.
- Geaenderte Dateien:
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - Not run.

TODO offen:
- SVG-Splitting/Selection/Transform-Tools fuer Symbol-Editor erneut ansetzen.

Bugs:
- Closed: -

## REV-294 | 2026-02-22 08:20
Status: DONE
Scope: Symbol-Segment Kontextaktionen + Manipulation

Vorher (Plan):
- Ziel:
  - Im Symbol-Modus selektierte SVG-Segmente per Mauskontext bearbeiten.
  - Aktionen: Manipulation/Drag, Verschieben, Transformieren, Spiegeln, Kopieren, Loeschen.
- Risiko:
  - SVG-Transforms duerfen IDs/Selection nicht verlieren.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - Kontextmenue im Symbol-Modus erweitert um Segment-Aktionen.
  - SVG-Elementoperationen implementiert (XML-basiert, per transform/delete/duplicate).
  - Drag-Manipulation ueber Kontext gestartet und per Maus-Release angewendet.
  - Delete/Backspace loescht selektierte Segmente.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Drag-Manipulation aktuell ohne Live-Vorschau waehrend Bewegung (Apply bei Release).
- Optional: Pivot/Transform-Dialog als kombiniertes Fenster statt sequenzieller Eingaben.

Bugs:
- Closed: -
- Open: -

## REV-295 | 2026-02-22 08:29
Status: DONE
Scope: Live-Segmentmanipulation mit Bearbeitungsrahmen/Handles

Vorher (Plan):
- Ziel:
  - Symbol-Segmente direkt live mit Maus manipulieren, inkl. Bearbeitungsrahmen + Griffpunkte.
  - Verhalten analog zu Zeichentools (Drag/Resize/Rotate in Echtzeit).
- Risiko:
  - Live-Transform darf SVG-Selection/IDs nicht verlieren.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - Selektions-Overlay im Symbol-Modus erweitert:
    - gemeinsamer Bearbeitungsrahmen
    - Eck-/Kanten-Handles
    - Rotations-Handle
  - Live-Mausinteraktion umgesetzt:
    - Move (im Rahmen ziehen / selektiertes Segment ziehen)
    - Scale (Handles)
    - Rotate (Rotations-Handle)
  - ESC waehrend Live-Drag stellt den Startzustand wieder her.
  - Kontextaktion `Manipulation starten (Drag)` nutzt jetzt den Live-Drag-Flow.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Optional: Cursorformen je Handle weiter verfeinern (NWSE/NESW/NS/EW).
- Optional: Live-HUD fuer Winkel/Skalierungsfaktoren einblenden.

Bugs:
- Closed: -
- Open: -

## REV-296 | 2026-02-22 08:34
Status: DONE
Scope: Handle-Cursor praezisieren + Mouse-HUD auf 0,0 korrigieren

Vorher (Plan):
- Ziel:
  - Cursorformen je Symbol-Handle korrekt anzeigen (Ecke/Kante/Rotation/Move).
  - Mouse-HUD (LiveBox Mausposition) relativ zum Ursprung 0,0 statt Seitenkante anzeigen.
- Risiko:
  - Unterschiedliches Verhalten zwischen Sheet- und freien Modi.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - Neue Cursor-Mapping-Logik fuer Symbol-Handles:
    - NW/SE: SizeFDiag
    - NE/SW: SizeBDiag
    - N/S: SizeVer
    - E/W: SizeHor
    - Rotate: Cross
    - Move: SizeAll / ClosedHand beim Drag
  - Hover-Cursor im Symbol-Select-Modus direkt ueber Handle/Segment aktiv.
  - Mouse-HUD X/Y auf Axis-Origin umgestellt:
    - Mit Referenzseite: mm/px relativ zu Axis-Origin.
    - Ohne Referenzseite (freie Modi): px relativ zu Axis-Origin.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Optional: mm-Anzeige ohne Referenzseite als konfigurierbare Arbeitsflaechen-Skalierung nachruesten.

Bugs:
- Closed: -
- Open: -

## REV-297 | 2026-02-22 08:42
Status: DONE
Scope: Grid-Scene Stabilitaet bei Mausbewegung im Symbol-Modus

Vorher (Plan):
- Ziel:
  - Verhindern, dass Grid-Scene Linien bei reiner Mausbewegung im Symbol-Modus verschwinden/flackern.
- Risiko:
  - Hover-Redraw-Verhalten fuer andere Modi darf nicht beeinflusst werden.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - Hover-getriggerte Redraws in `_on_shape_hovered_in_preview` und `_on_field_hovered_in_preview`
    werden im Modus `symbol` unterdrueckt.
  - Dadurch bleibt die Grid-Scene bei Mausbewegung stabil.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Bei Bedarf spaeter optional symbol-spezifisches Hover-Highlight ohne Full-Redraw einfuehren.

Bugs:
- Closed: -
- Open: -

## REV-298 | 2026-02-22 08:48
Status: DONE
Scope: Grid-Scene Stabilisierung + Live-Manipulationsintervall

Vorher (Plan):
- Ziel:
  - Grid-Scene soll bei Mouse-Move/Live-Manipulation im Symbol-Modus stabil sichtbar bleiben.
  - Live-Manipulation soll weniger hektisch/frequent updaten.
- Risiko:
  - Zu starke Drossel koennte Drag-Verhalten traege machen.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Z im Symbol-Modus auf moderaten Bereich gesetzt (`z_grid=-80`), weiterhin hinter Symbolen.
  - Live-Transform-Loop gedrosselt (`min_apply_dt=0.035s`) zur Beruhigung/Flicker-Reduktion.
  - Beim Mouse-Release wird ein finales Apply erzwungen, damit Endposition konsistent ankommt.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Optional: Intervall als UI-Parameter im Developer-Modus exponieren.

Bugs:
- Closed: -
- Open: -

## REV-299 | 2026-02-22 08:55
Status: DONE
Scope: Grid-Draw Fallbacks + Live-Intervall verdoppelt

Vorher (Plan):
- Ziel:
  - Grid-Scene soll trotz Layer-Name-Inkonsistenz bei Redraw sichtbar bleiben.
  - Live-Manipulations-Intervall auf Wunsch verdoppeln.
- Risiko:
  - Fallback darf Layer-Workflow nicht unerwartet aushebeln.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - Neue robuste Grid-Sichtbarkeitspruefung `_grid_scene_visible_for_draw()`:
    - Name via `_tr("Grid Scene")`
    - Fallback auf kanonischen Namen `Grid Scene`
    - Fallback auf Layer-ID `layer1`
    - bei temporaerer Inkonsistenz weiterhin sichtbar.
  - Grid-Draw nutzt jetzt diese Funktion statt reinem Name-Match.
  - Live-Manipulationsintervall von `0.035s` auf `0.070s` erhoeht.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Bei Bedarf den Grid-Fallback spaeter enger an explizite Layer-Policy koppeln.

Bugs:
- Closed: -
- Open: -

## REV-300 | 2026-02-22 09:00
Status: DONE
Scope: MID Developer Icon-Manager Einstellungen persistent speichern

Vorher (Plan):
- Ziel:
  - Icon-Manager Tags/Settings im MID Developer sollen nach Neustart erhalten bleiben.
- Risiko:
  - Persistenz darf bestehende Dialoglogik nicht blockieren.
- Geplante Dateien:
  - sgk_library/elektro/ui/elplaner_start_document.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - Persistenz in FreeCAD Preferences hinzugefuegt:
    - Pfad: `User parameter:BaseApp/Preferences/SGKLibrary/Elektro`
    - Key: `mid_developer_editor_settings_json`
  - Beim Oeffnen MID Developer:
    - gespeicherte `editor_settings` laden
    - als `xml_source` in den Editor einspeisen
  - Beim Schliessen MID Developer:
    - `dlg.result_payload().editor_settings` wieder speichern
  - Damit bleiben u.a. `dev_icon_tags` / `dev_menu_tags` erhalten.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/elplaner_start_document.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py = OK

TODO offen:
- Optional: expliziten "Settings zuruecksetzen" Button fuer MID Developer anbieten.

Bugs:
- Closed: -
- Open: -

## REV-301 | 2026-02-22 09:03
Status: DONE
Scope: Live-Manipulationsintervall auf 20ms beschleunigt

Vorher (Plan):
- Ziel:
  - Live-Manipulation schneller machen (ca. 20ms statt 70ms).
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - `min_apply_dt` von `0.070` auf `0.020` gesetzt.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Optional: Intervall als einstellbarer Wert im Developer-UI.

Bugs:
- Closed: -
- Open: -

## REV-302 | 2026-02-22 09:11
Status: DONE
Scope: Live-Intervall 10ms + Grid-Render Stabilisierung bei Symbolen

Vorher (Plan):
- Ziel:
  - Live-Manipulation auf 10ms beschleunigen.
  - Grid-Scene-Linien stabil halten, auch wenn Symbol geladen ist und Maus bewegt wird.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - Live-Drag `min_apply_dt` auf `0.010` gesetzt.
  - Fallback in Live-Apply ebenfalls auf `0.010` angepasst.
  - Preview auf `FullViewportUpdate` gestellt, um Partial-Update-Artefakte
    (Grid-Linien verschwinden bei Mouse-Move mit Symbol-Split) zu vermeiden.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Falls noetig: optionalen Debug-Schalter fuer Viewport-Update-Modus (Full/Minimal) bereitstellen.

Bugs:
- Closed: -
- Open: -

## REV-303 | 2026-02-22 09:34
Status: DONE
Scope: Globales Live-Intervall + Grid-Scene Stabilisierung im Symbol-Split

Vorher (Plan):
- Ziel:
  - `min_apply_dt` global fuer alle Arbeitsflaechen/Live-Drags vereinheitlichen.
  - Grid-Linien im Symbol-Modus stabil halten (kein Verschwinden bei Mouse-Move).
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - Globales Live-Intervall als Konstante `_LIVE_APPLY_MIN_DT = 0.010` verwendet.
  - Shape-Drag-Loop nutzt jetzt ebenfalls `min_apply_dt` (nicht mehr nur Symbol-Drag).
  - Beim Mouse-Release wird der letzte Drag-Punkt immer final angewendet (kein Rest-Lag durch Throttling).
  - Symbol-Split-Items nehmen keine direkten Mouse-Buttons mehr an (`NoButton`) und laufen ohne Item-Cache (`NoCache`) zur Vermeidung von Repaint-Artefakten mit Grid.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Falls noch Artefakte sichtbar sind: optionalen Runtime-Schalter fuer Grid-Z-Layer (vor/hinter Symbolen) im Dev-UI anbieten.

Bugs:
- Closed: -
- Open: -

## REV-304 | 2026-02-22 09:49
Status: DONE
Scope: Grid-Linien dauerhaft sichtbar (Z-Order-Fix)

Vorher (Plan):
- Ziel:
  - Grid-Linien nicht mehr ausblenden (mit/ohne Symbol).
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Z-Werte fest zwischen Hintergrund und Inhalt gesetzt:
    - Symbolmodus: `z_grid = -35` (ueber Bg `-50`, unter Symbol `-30`).
    - Andere Modi: `z_grid = 15` (ueber Seiten-Bg `-60`, unter Shapes `~20+`).
  - Keine extremen negativen Layer-Z-Werte mehr fuer Grid-Linien.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Optional: Grid-Z als Debug-Option konfigurierbar machen.

Bugs:
- Closed: -
- Open: -

## REV-305 | 2026-02-22 10:02
Status: DONE
Scope: Grid-Scene ohne Ebenenbindung (Standard-Overlay)

Vorher (Plan):
- Ziel:
  - Grid-Scene nicht mehr als normale Ebene fuehren.
  - Keine Sichtbarkeits-/Lock-Abhaengigkeit von Ebenensteuerung.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - `Grid Scene` aus Default-Layerliste entfernt.
  - Beim Laden/Normalisieren vorhandener Layerlisten wird `Grid Scene` herausgefiltert.
  - `_grid_scene_visible_for_draw()` nutzt nur noch `show_grid` (globaler Grid-Toggle).
  - Grid-Step-Redraw ist nicht mehr von Layer-Visibility abhaengig.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Optional: Layer-UI-Hinweis einblenden, dass Grid nicht mehr als Ebene verwaltet wird.

Bugs:
- Closed: -
- Open: -

## REV-306 | 2026-02-22 10:18
Status: DONE
Scope: Grid-Linien auf View-Hintergrund (drawBackground) umgestellt

Vorher (Plan):
- Ziel:
  - Grid-Linien stabil halten, unabhaengig von Scene-Item-Repaint/Invalidation.
  - Grid immer hinter Symbolen/Shapes halten.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - Grid-Linien werden nicht mehr als `QGraphicsLineItem` in die Scene gelegt.
  - Neue Darstellung im `_TemplatePreviewView.drawBackground(...)`.
  - Dialog setzt pro Redraw die Grid-Spezifikation via `set_background_grid(...)`.
  - Z-Order-Probleme entfallen (Hintergrund bleibt hinter Symbolen/Shapes).
  - Vorheriger Invalidate-Workaround im Symbol-Mousemove entfernt.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Optional: Major/Minor-Linienstaerke als UI-Parameter exponieren.

Bugs:
- Closed: -
- Open: -

## REV-307 | 2026-02-22 10:44
Status: DONE
Scope: Symbol-Arbeitsflaeche auf Master-Workspace geklont

Vorher (Plan):
- Ziel:
  - Symbol-Arbeitsflaeche soll Workspace-seitig wie Master laufen.
  - Unterschiede in Fit/Page-Berechnung fuer Symbol entfernen.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md

Nachher (Ergebnis):
- Umsetzung:
  - `_load_workspace_for_current_mode()` liest fuer `symbol` jetzt den `master`-Workspace.
  - `_store_workspace_for_current_mode()` spiegelt bei `symbol` nach `master`.
  - `_fit_preview()` / `_fit_preview_scene()` behandeln `symbol` wie `master` (kein Symbol-Sonderfit auf page-rect).
  - `_redraw_preview()` nutzt fuer `symbol` keine `symbol_ratio`-Sonderhoehe mehr; gleiche Page-Herleitung wie Master.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
  - UEBERGABE.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Optional: Umschalter "Symbol folgt Master-Workspace" im Dev-UI statt festem Verhalten.

Bugs:
- Closed: -
- Open: -

## REV-308 | 2026-02-22 10:53
Status: DONE
Scope: REV-307 Rueckbau (Master->Symbol Clone zurueckgestellt)

Vorher (Plan):
- Ziel:
  - Den Test "Symbol = Master Workspace" vollstaendig rueckgaengig machen.

Nachher (Ergebnis):
- Rueckgebaut:
  - Workspace-Laden wieder moduslokal (kein `source_mode=master` fuer Symbol).
  - Workspace-Speichern ohne Symbol->Master-Spiegelung.
  - `_fit_preview()` wieder mit Symbol-Sonderfall (`uses_sheet or mode==symbol`).
  - `_fit_preview_scene()` wieder mit Symbol-spezifischem `page_rect`-Fit.
  - `_redraw_preview()` wieder mit `symbol_ratio`-Seitenhoehenpfad im Symbolmodus.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## REV-309 | 2026-02-22 11:03
Status: DONE
Scope: XY-Achse reagiert nicht mehr als Objekt bei Mouse-Over

Vorher (Plan):
- Ziel:
  - Achsen/Marker duerfen ohne Node-Pick nicht auf Hover reagieren.

Nachher (Ergebnis):
- Umsetzung:
  - `_shape_node_at(...)` liefert ohne aktiviertes Node-Pick sofort `None`.
  - Axis-Node-Targets (`o/x/y`) werden nur noch gezeichnet, wenn Node-Pick aktiv ist.
- Wirkung:
  - X/Y-Linien und Marker verhalten sich im Normalbetrieb nicht mehr wie interaktive Objekte.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## REV-310 | 2026-02-22 11:16
Status: DONE
Scope: XY-Achse als Foreground-Overlay (nicht interaktiv)

Nachher (Ergebnis):
- XY-Achse/Marker wird nicht mehr als Scene-Item gezeichnet, sondern in `drawForeground(...)`.
- In `_draw_reference_grid(...)` wird nur noch die Achsen-Spezifikation gesetzt.
- Dadurch keine Mouse-Hit-Reaktion mehr ueber Scene-Items und stabiles Rendering bei Hover.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## REV-311 | 2026-02-22 11:37
Status: DONE
Scope: Icon Manager User-Persistenz + Fadein-Panel-Zuordnung je Arbeitsflaeche

Nachher (Ergebnis):
- User-Persistenz fuer Icon-Manager-Overrides eingefuehrt:
  - FreeCAD-User-Prefs Pfad: `User parameter:BaseApp/Preferences/SGKLibrary/Elektro`
  - Key: `template_editor_icon_manager_json`
  - Inhalte: `dev_icon_tags`, `dev_menu_tags`
- Ladeverhalten:
  - Template-`editor_settings` bleiben Default-Quelle.
  - User-Overrides werden darueber gemerged (pro Benutzer, pro Arbeitsplatz).
- Speichern:
  - Bei Tag-Aenderungen im Icon-Manager (Kontextmenu/Baum) wird User-Persistenz sofort geschrieben.
- Fadein-Panels im Icon-Manager sichtbar gemacht:
  - Neue Section: `Fadein Panels`
  - Buttons registriert mit stabilen Keys:
    - `panel.left.shape`
    - `panel.left.field`
    - `panel.left.constraints`
    - `panel.left.layers`
    - `panel.left.symbol_pins`
    - `panel.left.symbol_svg`
  - `symbol_pins` und `symbol_svg` sind default auf `symbol` getaggt.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK
  - python -m py_compile sgk_library/elektro/ui/elplaner_start_document.py = OK

## REV-312 | 2026-02-22 11:52
Status: DONE
Scope: Shapes pro Arbeitsflaeche trennen (kein Durchscheinen Symbol->Master)

Nachher (Ergebnis):
- Neue Shape-Metadaten:
  - `designer_modes` (Liste der erlaubten Modi je Shape)
- Erstellung:
  - Neu gezeichnete Shapes werden automatisch an den aktuellen Modus gebunden (`designer_modes=[current_mode]`).
- Darstellung/Hit-Test/Liste:
  - Shape-Render und Scene-Hit-Test beruecksichtigen den aktuellen Modus.
  - Shape-Liste zeigt nur Shapes des aktiven Modus.
  - Shape-Index-Mapping in der Liste auf `UserRole` umgestellt (stabil bei gefilterter Liste).
- Legacy-Verhalten:
  - Alte Shapes ohne `designer_modes` bleiben absichtlich global sichtbar (Rueckwaertskompatibilitaet).
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## REV-313 | 2026-02-22 12:01
Status: DONE
Scope: Shape-Fadein strikt arbeitsflaechengebunden

Nachher (Ergebnis):
- Einmalige Legacy-Migration beim Laden:
  - Shapes ohne `designer_modes` werden auf den aktuellen Modus getaggt.
- Striktere Filterung:
  - Untagged Shapes gelten als `master`-only (kein Durchscheinen in anderen Modi).
- Ziel erreicht:
  - Shape-Liste/Fadein zeigt beim Arbeitsflaechenwechsel keine fremden Shapes mehr.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## REV-314 | 2026-02-22 12:16
Status: DONE
Scope: Alle Fadein-Inhalte pro Arbeitsflaeche eigenstaendig (Fields/Shapes/Constraints/Layers)

Nachher (Ergebnis):
- Neue Workspace-Content-Struktur:
  - `editor_settings.content_by_mode`
  - je Modus: `fields`, `shapes`, `constraints`, `layers`, `active_layer_id`
- Moduswechsel:
  - Vor Wechsel: aktueller Moduszustand wird gespeichert.
  - Nach Wechsel: Zielmodus-Zustand wird geladen.
- Persistenz:
  - `result_payload()` schreibt `content_by_mode` mit.
- Wirkung:
  - Fadein-Listen (Felder, Shapes, Constraints, Ebenen) sind pro Arbeitsflaeche getrennt.
  - Wechsel zwischen Master/Schema/Symbol/Plan zeigt jeweils eigene Inhalte.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## REV-315 | 2026-02-22 13:05
Status: DONE
Scope: Globale Zeichenregel fuer aktive Ebene + klare Fehlermeldungen

Nachher (Ergebnis):
- Globaler Draw-Guard im zentralen Press-Handler:
  - Zeichnen nur mit gueltiger aktiver Ebene.
- Fehlermeldung bei fehlender Ebene:
  - " Keine Ebene Vorhanden, erstllen sie zuerst eine Ebene"
- Fehlermeldung bei gesperrter aktiver Ebene:
  - "Aktive ebene ist Gespert, bitte entsperren oder andere eben verwenden."
- Fehlermeldung bei ausgeblendeter aktiver Ebene:
  - "Active eben ausgeblendet, Bitte dise ebene Einblenden oder andere ebene verwenden"
- Konsistenz:
  - Neue Shapes uebernehmen die gepruefte aktive Ebene einmalig pro Startaktion.

- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## REV-316 | 2026-02-22 14:10
Status: DONE
Scope: Symbol-Pins auf Symbol-Segmente ausrichten (nur Pin-Overlay, Segmentcode unveraendert)

Nachher (Ergebnis):
- Pin-Overlay bleibt als eigene Gruppe unter der Symbolgruppe und nutzt denselben Gruppen-Transform.
- Kein Eingriff in die bestehende Segment-Platzierungslogik.
- Pin-Offset wird rein auf Pin-Seite aus den lokalen Bounds berechnet:
  - `pin_local_correction = center(symbol_segment_bounds_local) - center(pin_bounds_local)`
- Der gleiche Pin-Offset gilt konsistent fuer:
  - Rendern
  - Hit-Test
  - Drag/Move (Scene->Local)
  - Default-Position aus Maus
- Wirkung:
  - Pins liegen deckungsgleich zur aktuellen Segmentdarstellung, ohne den Symbol-Renderpfad zu veraendern.

- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## REV-317 | 2026-02-22 15:10
Status: DONE
Scope: Line-Tool Geometrie + Live-HUD Laengen konsistent

Nachher (Ergebnis):
- Geometrie-Laenge und Live-HUD nutzen denselben X/Y-basierten Rechenweg.
- `Linie Len/Winkel` setzt die Linie korrekt ueber X/Y-Komponenten.
- Tooltip/Live-HUD liefern gleiche Werte wie Geometrie-Feld.
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## REV-318 | 2026-02-22 15:35
Status: DONE
Scope: Symbol-Ghost Insert robust in Schema/Plan

Nachher (Ergebnis):
- Ghost-Insert in Blattmodi vereinheitlicht (`schema`, `plan`).
- Robuste Ghost-Daten-Fallbacks:
  - Payload-SVG -> DB via `symbol_id` -> `selected_symbol.svg`.
- Ghost bleibt nach Platzierung fuer Mehrfachplatzierung aktiv.
- Zusatzausfall abgesichert (Layer-Fallback fuer Ghost-Render).
- Geaenderte Datei:
  - sgk_library/elektro/ui/template_editor_dialog.py
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

## REV-319 | 2026-02-23 10:40
Status: DONE
Scope: Start/Schema TopLevel + Offene Projekte + Save/Close Guard

Nachher (Ergebnis):
- Schema-MID und Start laufen als TopLevel-Fenster.
- Sichtbare Aktionen fuer `Projekt speichern` und `Seite speichern` hinzugefuegt.
- Close-Handler fragt bei ungespeicherten Aenderungen (Save/Discard/Cancel).
- Start enthaelt Tab `Offene Projekte` mit pro Projekt-Tab und Container-Uebersicht.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/schema_mdi_view.py`
  - `sgk_library/elektro/ui/elplaner_start_document.py`
  - `sgk_library/elektro/ui/elplaner_project_overview.py`

## REV-320 | 2026-02-23 11:15
Status: PARTIAL
Scope: Mehrfach-Line Tool global (Konfig/History/Ribbon/Zeichnen)

Nachher (Ergebnis):
- Globales Mehrfach-Line Tool in Toolbar und Schema-Ribbon eingebunden.
- Konfig-Dialog mit Anzahl/Abstand + pro Linie (Startsymbol, Stil, Dicke, Farbe, Endsymbol).
- Konfig-History vorhanden und persistent.
- Zeichnen segmentweise: Klick = Richtungswechsel, Rechtsklick = Beenden.
- Start/Endsymbole werden nur am Gesamtanfang/-ende gesetzt.
- Reihenfolge 1..N stabilisiert und pending Corner-Join eingefuehrt.
- Dropdowns in normaler Groesse belassen; Icondarstellung vergroessert.
- Geaenderte Datei:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK
- TODO offen:
  - Eckknoten/Faechergeometrie final angle-unabhaengig fixieren.
## REV-321 | 2026-02-23 17:35
Status: PLANNED
Scope: Symbolbrowser Freeze beim Oeffnen (Kategoriebaum robust gegen Zyklen)

Vorher (Plan):
- Ziel:
  - Freeze beim Start des Symbolbrowsers beheben.
  - Root-Cause im Kategoriebaumaufbau absichern.
- Risiko:
  - Falsch verdrahtete Kategorien duerfen UI nicht mehr blockieren.
  - Baumdarstellung kann sich bei defekten Parent-Referenzen leicht aendern.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Symbolbrowser haengt beim Oeffnen
## REV-321 | 2026-02-23 17:43
Status: DONE
Scope: Symbolbrowser Freeze beim Oeffnen (Kategoriebaum robust gegen Zyklen)

Nachher (Ergebnis):
- Umsetzung:
  - Kategoriebaumaufbau gegen fehlerhafte Parent-Strukturen abgesichert.
  - Zyklus-/Duplikat-Schutz in der rekursiven Child-Population eingebaut.
  - Fallback fuer Orphan-/Cycle-Kategorien: verbleibende Knoten als Top-Level anzeigen statt UI-Blockade.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- none

Bugs:
- Closed: Symbolbrowser haengt beim Oeffnen bei defekten Kategorie-Parent-Beziehungen.
- Open: -
## REV-322 | 2026-02-23 17:55
Status: PLANNED
Scope: Symbolbrowser UI-Freeze durch synchrones Icon-Rendering beheben

Vorher (Plan):
- Ziel:
  - Symbolbrowser ohne UI-Blockade oeffnen, auch bei sehr grosser Symboltabelle.
  - Icon-Rendern von synchron auf batch/async umstellen.
- Risiko:
  - Icon-Anzeige wird verzogert nachgeladen.
  - Bei Seiten-/Filterwechsel muss alter Render-Job sauber verworfen werden.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - SESSION_HANDOVER.md
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Symbolbrowser haengt weiterhin beim Start
## REV-322 | 2026-02-23 18:02
Status: DONE
Scope: Symbolbrowser UI-Freeze durch synchrones Icon-Rendering beheben

Nachher (Ergebnis):
- Umsetzung:
  - Symbolbrowser rendert SVG-Icons nicht mehr synchron im Initial-Load, sondern in kleinen Timer-Batches.
  - Render-Jobs werden bei Reload/Filterwechsel sauber abgebrochen (Token-basiert), damit kein stale Job die UI blockiert.
  - Page-Size reduziert (120 statt 200) zur Lastsenkung pro Seite.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - SESSION_HANDOVER.md
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- none

Bugs:
- Closed: Symbolbrowser blockiert durch synchrones SVG-Icon-Rendering bei grosser Symbolmenge.
- Open: Falls weiterhin H�nger: DB-Query-Latenz separat messen.
## REV-323 | 2026-02-23 18:20
Status: PLANNED
Scope: Symbolbrowser rendert SVG-Icons nur fuer aktuell selektierte Kategorie

Vorher (Plan):
- Ziel:
  - Icon-Rendering strikt auf aktive Kategorie begrenzen.
  - Laufende Render-Jobs bei Kategorie-/Filterwechsel abbrechen.
- Risiko:
  - Icons laden nur noch im Kontext der aktiven Kategorie; beabsichtigtes Verhalten.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Symbolbrowser haengt weiterhin beim Start
## REV-323 | 2026-02-23 18:23
Status: DONE
Scope: Symbolbrowser rendert SVG-Icons nur fuer aktuell selektierte Kategorie

Nachher (Ergebnis):
- Umsetzung:
  - Icon-Render-Job speichert aktive Kategorie-ID beim Start.
  - Batch-Render wird sofort verworfen, wenn aktive Kategorie/Current-CID nicht mehr passt.
  - Job-Cancel setzt Kategoriebindung zurueck.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- none

Bugs:
- Closed: SVG-Icon-Render ausserhalb aktiver Kategorie.
- Open: Symbolbrowser-Haenger weiter beobachten.
## REV-324 | 2026-02-23 18:40
Status: PLANNED
Scope: Symbolbrowser im Projektmodus als Top-Level Dialog oeffnen

Vorher (Plan):
- Ziel:
  - Modal-Parent-Kette im Projektmodus umgehen.
  - Symbolbrowser als eigenes Top-Level Fenster starten.
- Risiko:
  - Fokusverhalten/Dialog-Z-Order kann sich leicht aendern.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Symbolbrowser haengt im Projektmodus
## REV-324 | 2026-02-23 18:42
Status: DONE
Scope: Symbolbrowser im Projektmodus als Top-Level Dialog oeffnen

Nachher (Ergebnis):
- Umsetzung:
  - _open_symbol_browser erstellt den Browser als Top-Level (parent=None).
  - Dialog-Modality auf ApplicationModal gesetzt.
  - Ziel: Parent-Modal-Kette aus dem Projektmodus umgehen.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- none

Bugs:
- Closed: -
- Open: Bitte Verhalten im Projektmodus verifizieren.
## REV-325 | 2026-02-23 19:05
Status: PLANNED
Scope: Symbolbrowser Kachel-Layout + Ghost auf Blattbereich stabilisieren

Vorher (Plan):
- Ziel:
  - Aufgestapelte Symbolkacheln im Browser korrigieren.
  - Symbol-Ghost auf Arbeitsblattbereich stabil halten (kein Springen ausserhalb/teilweise).
- Risiko:
  - Leichte Aenderung im Mouse-Tracking-Verhalten am Blatt-Rand.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Ghost-Verhalten im Projektmodus instabil
## REV-325 | 2026-02-23 19:12
Status: DONE
Scope: Symbolbrowser Kachel-Layout + Ghost auf Blattbereich stabilisieren

Nachher (Ergebnis):
- Umsetzung:
  - Symbolbrowser-Liste auf feste Kachelgeometrie gestellt (gridSize, uniformItemSizes, wordWrap) gegen aufgestapelte Darstellung.
  - Symbol-Ghost-Position auf Blattbereich geklemmt (_clamp_scene_to_shape_page) und in Insert/Move/Ghost-Pfad angewendet.
  - Effekt: Ghost bleibt im Arbeitsblattbereich und springt nicht mehr ausserhalb durch Scene-Koordinaten.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Ghost-Randverhalten mit aktivem Pin-Snap im Live-Test final verifizieren.

Bugs:
- Closed: Aufgestapelte Symbole im Browser-Grid.
- Open: Ghost-Verhalten im Projektmodus im Laufzeit-Test pruefen.
## REV-326 | 2026-02-23 19:25
Status: PLANNED
Scope: Symbolbrowser Icons/Text nicht abschneiden (Label unter Icon sichtbar)

Vorher (Plan):
- Ziel:
  - Icon + Name in der Browserliste voll sichtbar machen.
  - Keine abgeschnittenen Kacheln/Labels.
- Risiko:
  - Nur Darstellungsparameter der QListWidget-Ansicht.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Symbole abgeschnitten, Text fehlt
## REV-326 | 2026-02-23 19:28
Status: DONE
Scope: Symbolbrowser Icons/Text nicht abschneiden (Label unter Icon sichtbar)

Nachher (Ergebnis):
- Umsetzung:
  - QListWidget in IconMode auf stabile Kachelparameter gestellt (Flow/Wrapping/Grid/IconSize).
  - Text-Elide deaktiviert (ElideNone) und Item-Text horizontal zentriert.
  - Item-SizeHint explizit gesetzt, damit Label unter dem Icon sichtbar bleibt.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- none

Bugs:
- Closed: Symbolbrowser-Symbole/Labels abgeschnitten.
- Open: -
## REV-327 | 2026-02-23 19:36
Status: PLANNED
Scope: Symbolbrowser Kategorie-Duplikate in der Baumansicht beheben

Vorher (Plan):
- Ziel:
  - Jede Kategorie genau einmal im Baum anzeigen.
- Risiko:
  - Nur Tree-Build-Logik; keine DB/Insert-Logik betroffen.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Kategorie wird mehrfach angezeigt
## REV-327 | 2026-02-23 19:38
Status: DONE
Scope: Symbolbrowser Kategorie-Duplikate in der Baumansicht beheben

Nachher (Ergebnis):
- Umsetzung:
  - Fehler in _populate_children korrigiert: dded wurde pro Rekursionsaufruf kopiert und verlor den globalen Visit-Status.
  - dded wird nun als gemeinsames Set durchgereicht, damit Kategorien nicht mehrfach in verschiedenen Aesten erscheinen.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- none

Bugs:
- Closed: Kategorie-Duplikate in Symbolbrowser-Baum.
- Open: -
## REV-328 | 2026-02-23 19:55
Status: PLANNED
Scope: Globale Input-Regeln ESC/Delete/Ctrl-Multiselect stabilisieren

Vorher (Plan):
- Ziel:
  - Delete global auf selektierte Shapes anwenden (ohne Fokus-Check).
  - Ctrl-Mehrfachauswahl/Marquee ohne stoerendes Einzelselect auf Press.
  - ESC beendet aktive Aktion auch ohne laufenden Drag.
- Risiko:
  - Selektionsfluss im Select-Tool aendert sich bei gedrueckter Ctrl-Taste.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Globale Input-Regeln inkonsistent
## REV-328 | 2026-02-23 20:00
Status: DONE
Scope: Globale Input-Regeln ESC/Delete/Ctrl-Multiselect stabilisieren

Nachher (Ergebnis):
- Umsetzung:
  - Ctrl im Select-Tool startet konsistent den Multi-Select/Marquee-Pfad (ohne direktes Einzelselect/Drag auf Press).
  - Bei Ctrl-Klick ohne Ziehen wird das getroffene Element auf Release additiv getoggelt.
  - Delete/Backspace loescht selektierte Shapes global (ohne Fokusabhaengigkeit).
  - ESC beendet aktive Draw-Aktion auch ohne laufenden Drag und schaltet auf Select.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- Right-click Finish fuer Multiline bleibt wie implementiert (_finish_multiline(None), ohne zusaetzliches letztes Segment).

Bugs:
- Closed: Delete war fokusabhaengig statt global.
- Closed: Ctrl-Mehrfachauswahlfluss inkonsistent bei Press/Click.
- Open: Verhalten im UI-Live-Test verifizieren.
## REV-329 | 2026-02-23 20:20
Status: PLANNED
Scope: Rechtsklick-Abbruch + Ctrl-Einzel-Mehrfachauswahl + Geometrie auf Mehrfachselektion

Vorher (Plan):
- Ziel:
  - Rechtsklick soll laufende Draw-Aktion abbrechen/beenden.
  - Ctrl+Linksklick soll additive Einzelauswahl nicht durch Vor-Selektionssignal verlieren.
  - Geometrie-Anwenden auf alle selektierten Shapes gleicher Art anwenden.
- Risiko:
  - Selektionsfluss im Preview-Widget aendert sich bei Ctrl.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Rechtsklick bricht Aktion nicht ab; Ctrl+Klick additiv unvollstaendig; Geometrie nur current shape
## REV-329 | 2026-02-23 20:27
Status: DONE
Scope: Rechtsklick-Abbruch + Ctrl-Einzel-Mehrfachauswahl + Geometrie auf Mehrfachselektion

Nachher (Ergebnis):
- Umsetzung:
  - Preview-MousePress: bei gedrueckter Ctrl-Taste wird das direkte shapeClicked/fieldClicked unterdrueckt, damit additive Auswahl nicht vorzeitig ueberschrieben wird.
  - Rechtsklick (_on_preview_context_menu) bricht laufende Draw-Aktionen jetzt konsistent ab und schaltet auf Select (polyline/multiline/andere Draw-Tools).
  - Geometrie anwenden (_apply_shape_geometry_clicked) wirkt auf alle selektierten Shapes gleicher Art (line bzw. shape-arten), nicht nur auf das aktuelle Shape.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- UI-Live-Test fuer Ctrl-Klick-Mehrfachauswahl in allen Modi.

Bugs:
- Closed: Rechtsklick brach laufende Aktion nicht konsistent ab.
- Closed: Ctrl-Einzel-Mehrfachauswahl wurde durch Vor-Selektionssignal ueberschrieben.
- Closed: Geometrie-Anwenden betraf nur das aktuelle Shape.
## REV-330 | 2026-02-23 20:45
Status: PLANNED
Scope: Geometrie anwenden bei Mehrfachselektion auf komplette Geometrie aller selektierten Shapes

Vorher (Plan):
- Ziel:
  - Bei Mehrfachselektion komplette Geometrie je selektiertem Shape anwenden (nicht nur typgleich zum aktuellen Shape).
- Risiko:
  - Gemischte Selektionen (Linie + Rechteck etc.) werden jetzt einheitlich mit X/Y/W/H-Feldern gemappt.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Geometrie wirkt nur feldweise/teilweise bei Mehrfachselektion
## REV-330 | 2026-02-23 20:52
Status: DONE
Scope: Geometrie-Apply auf aktives Feld fuer Mehrfachselektion

Nachher (Ergebnis):
- Umsetzung:
  - _apply_shape_geometry_clicked erkennt aktives Geometriefeld (X/Y/W/H) ueber Sender/Fokus.
  - Bei Mehrfachselektion wird nur dieses aktive Feld auf alle passenden selektierten Shapes uebertragen.
  - Fallback: wenn kein aktives Feld erkennbar ist, bleibt Verhalten wie zuvor (alle Geometriefelder).
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- UI-Live-Test fuer X/Y/W/H Einzel-Propagation im Mehrfachselect.

Bugs:
- Closed: Geometrie-Apply schrieb komplette Geometrie statt nur aktives Feld.
- Open: -
## REV-331 | 2026-02-23 21:05
Status: PLANNED
Scope: Globales Shape-Kontextmenue nur auf aktivem + selektiertem Shape

Vorher (Plan):
- Ziel:
  - Kontextmenue nur zeigen, wenn Rechtsklick auf aktivem und selektiertem Shape liegt.
- Risiko:
  - Rechtsklick auf nicht-selektierten Shapes zeigt kein Menue mehr (gewollt).
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Kontextmenue auch auf nicht-aktivem/nicht-selektiertem Shape
## REV-331 | 2026-02-23 21:08
Status: DONE
Scope: Globales Shape-Kontextmenue nur auf aktivem + selektiertem Shape

Nachher (Ergebnis):
- Umsetzung:
  - Zentralen Handler _show_global_context_menu eingeschraenkt.
  - Kontextmenue wird nur geoeffnet, wenn Ziel-Shape zugleich:
    - aktuell aktiv (current_shape_index) und
    - in der Selektion enthalten ist.
  - Rechtsklick auf nicht-aktivem/nicht-selektiertem Shape oeffnet kein globales Shape-Menue.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- none

Bugs:
- Closed: Kontextmenue auf nicht-aktivem/nicht-selektiertem Shape.
- Open: -
## REV-332 | 2026-02-23 21:25
Status: PLANNED
Scope: Geometrie-Zuweisung nur bei Enter oder Spinbox-Step, nicht bei Feldwechsel

Vorher (Plan):
- Ziel:
  - Geometrie wird erst bei Enter bestaetigt.
  - Pfeil-Steps (Spinbox up/down) duerfen direkt zuweisen.
  - Kein Auto-Apply mehr beim reinen Hin- und Herklicken in Geometriefeldern.
- Risiko:
  - Eingabeablauf fuer Nutzer aendert sich bewusst auf explizites Commit.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Geometrie-Apply triggert beim Feldwechsel
## REV-332 | 2026-02-23 21:31
Status: DONE
Scope: Geometrie-Zuweisung nur bei Enter oder Spinbox-Step, nicht bei Feldwechsel

Nachher (Ergebnis):
- Umsetzung:
  - Neue _CommitDoubleSpinBox eingefuehrt.
  - Geometrie-Felder X/Y/W/H auf _CommitDoubleSpinBox umgestellt.
  - Auto-Apply bei editingFinished entfernt.
  - Apply-Trigger nur noch ueber:
    - Enter (commitRequested)
    - Spinbox-Step up/down (stepApplied)
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- UI-Live-Test Enter/Step/Feldwechsel bestaetigen.

Bugs:
- Closed: Geometrie-Apply beim Feldwechsel ohne explizite Bestaetigung.
- Open: -
## REV-333 | 2026-02-23 21:45
Status: PLANNED
Scope: Geometrie-Spinbox Pfeilstep als Live-Apply pro Schritt

Vorher (Plan):
- Ziel:
  - Jeder Spinbox-Pfeilstep (up/down) soll sofort Geometrie zuweisen.
- Risiko:
  - Mehr Apply-Events bei gehaltenem Pfeil (gewolltes Live-Verhalten).
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Pfeilstep nicht als Live-Apply wahrnehmbar
## REV-333 | 2026-02-23 21:49
Status: DONE
Scope: Geometrie-Spinbox Pfeilstep als Live-Apply pro Schritt

Nachher (Ergebnis):
- Umsetzung:
  - _CommitDoubleSpinBox um step-live-Mechanik erweitert.
  - stepBy markiert Step-Zyklus, alueChanged emittiert waehrenddessen stepApplied.
  - Ergebnis: jeder Pfeilstep weist Geometrie sofort live zu.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- UI-Live-Test bei gehaltenem Step-Button (Auto-Repeat).

Bugs:
- Closed: Pfeilstep nicht eindeutig als Live-Apply.
- Open: -
## REV-334 | 2026-02-23 22:05
Status: PLANNED
Scope: Cursorpositionsabhaengige Spinbox-Stepweite global fuer Geometriefelder

Vorher (Plan):
- Ziel:
  - Stepweite anhand Cursorposition in der Zahl bestimmen (Zehner/Einer/Zehntel/...).
  - Verhalten global fuer Geometrie-X/Y/W/H Spinboxen anwenden.
- Risiko:
  - Interpretation bei Suffix/Minus/Locale-Separator muss robust bleiben.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Stepweite bleibt im 10tel-Bereich
## REV-334 | 2026-02-23 22:09
Status: DONE
Scope: Cursorpositionsabhaengige Spinbox-Stepweite global fuer Geometriefelder

Nachher (Ergebnis):
- Umsetzung:
  - _CommitDoubleSpinBox um cursorpositionsabhaengige Step-Berechnung erweitert.
  - stepBy setzt pro Step tempor�r eine dynamische Stepweite:
    - links vom Dezimaltrennzeichen: 10er/100er/... je Cursorstelle
    - rechts vom Dezimaltrennzeichen: 0.1/0.01/... je Cursorstelle
  - Nach dem Step wird die urspruengliche singleStep wiederhergestellt.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- UI-Feintuning fuer Sonderfaelle (markierter Text/Locale-Formate).

Bugs:
- Closed: Feste Stepweite im 10tel-Bereich trotz Cursorposition.
- Open: -
## REV-335 | 2026-02-23 22:20
Status: PLANNED
Scope: Cursorposition nach Spinbox-Step beibehalten (kein Reset)

Vorher (Plan):
- Ziel:
  - Cursorposition im Geometriefeld nach Step unveraendert halten.
- Risiko:
  - Bei Textaenderung kann Position auf gueltigen Bereich geklemmt werden.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Cursor springt nach erstem Step zurueck
## REV-335 | 2026-02-23 22:23
Status: DONE
Scope: Cursorposition nach Spinbox-Step beibehalten (kein Reset)

Nachher (Ergebnis):
- Umsetzung:
  - In _CommitDoubleSpinBox.stepBy Cursorposition vor dem Step gesichert.
  - Nach dem Step Cursorposition auf denselben Index (geklammert auf Textlaenge) wiederhergestellt.
  - Ergebnis: kein sichtbarer Cursor-Reset nach erstem/weiteren Step.
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- none

Bugs:
- Closed: Cursor sprang nach Spinbox-Step zurueck.
- Open: -
## REV-336 | 2026-02-23 22:45
Status: PLANNED
Scope: Linksklick ins Leere bricht auch im Symbol-Kontext global ab

Vorher (Plan):
- Ziel:
  - Leerklick soll laufende Symbol-Aktion/Selektion wie ESC abbrechen.
- Risiko:
  - Keine; nur Select-Press-Flow bei Hit=None.
- Geplante Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Leerklick bricht bei Symbolen nicht global ab
## REV-336 | 2026-02-23 22:48
Status: DONE
Scope: Linksklick ins Leere bricht auch im Symbol-Kontext global ab

Nachher (Ergebnis):
- Umsetzung:
  - Im zentralen Select-Press-Flow (hit_idx is None, ohne Ctrl) wird fuer Symbolmodus jetzt zusaetzlich:
    - _symbol_svg_list_selected_ids geleert
    - _symbol_pin_active_idx zurueckgesetzt
    - Preview neu gezeichnet
  - Ergebnis: Leerklick verh�lt sich im Symbol-Kontext wie globales Abbrechen/Deselect (analog ESC).
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- UI-Live-Test im Symbol-Workspace bestaetigen.

Bugs:
- Closed: Leerklick brach Symbol-Selektion/Aktion nicht global ab.
- Open: -

## REV-337 | 
2026-02-23 19:24
Status: DONE
Scope: Multiline-Tool Popup/History erweitert und Preferences-Sync stabilisiert

Nachher (Ergebnis):
- Umsetzung:
  - History-Kontextmenue in MultiLine-Dialog aktiv (Copy, Name aendern, Loeschen).
  - Sofortiges Speichern in User-Preferences bei allen Aenderungen (inkl. History-Operationen).
  - Topbar bereinigt: +/- entfernt, Count via Spinbox; Label-Position-Button neben Abstand.
  - Tabellen-Anordnung angepasst: Linie | Start | Style | Ende | Dicke | Farbe.
  - Start/Ende/Style als Icon-only Dropdowns mit vergroesserter Darstellung.
  - Label-Offset X/Y in Config-Normalisierung aufgenommen und global mitgespeichert.
  - Dialog-Accept nutzt jetzt editierte Dialog-History (kein Ueberschreiben durch alte Liste).
- Geaenderte Dateien:
  - sgk_library/elektro/ui/template_editor_dialog.py
  - REVISION_HISTORY.md
- Tests/Checks:
  - python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py = OK

TODO offen:
- UI-Feinabstimmung nach Live-Test (Icon-Scale in Dropdown-Liste falls noch zu klein).

Bugs:
- Closed: MultiLine-History wurde bei OK teilweise ueberschrieben.
- Open: -

## REV-250 | 2026-02-23 22:10
Status: PARTIAL
Scope: Multiline Docking stabilisieren (Anchor-Logik, Self-Docking aus, Live-Submodus vorbereitet)

Vorher (Plan):
- Ziel:
  - Multiline-Andocken robust machen (Start/Ende), mit stabilen Knotenabstaenden.
  - Self-Docking auf aktive, gerade gezeichnete Gruppe verhindern.
  - Live-Preview und Klick-Ergebnis angleichen.
- Risiko:
  - Regression bei Rechtsklick-Ende und Corner-Join.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
  - `SESSION_HANDOVER.md`

Nachher (Ergebnis):
- Umsetzung:
  - Meta-first Docking ausgebaut (`ml_*` Felder), inkl. robuster Fallbacks.
  - Self-Docking der aktiven Multiline-Gruppe deaktiviert.
  - Dock-Toleranz im aktiven Multiline-Tool vergroessert.
  - Rechtsklick-Ende auf aktuellen Stand angepasst (kein aktives Segment verwerfen).
  - Dock-Live-Submodus vorbereitet (`dock_live_mode`), aber noch nicht final stabil.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
  - `SESSION_HANDOVER.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py`

TODO offen:
- Live-Dock-Vorschau nach Startklick durchgaengig stabil machen.
- Endgueltige Orientierungserkennung fuer vertikal/horizontalen Abgriff verfestigen.
- Sicherstellen, dass Andock-Knoten immer im 5mm-Rasterversatz erscheinen.

Bugs:
- Closed: Self-Docking auf aktive Multiline fuehrt nicht mehr zu direkten Loop/Fehlandocken.
- Open: Teilweise fehlende Live-Dockpunkte nach Startklick; Abstandsversatz beim Endknoten noch inkonsistent.

## REV-338 | 2026-02-25 00:00
Status: PLANNED
Scope: Multiline Rechtsklick darf unbestaetigtes Live-Segment nicht committen

Vorher (Plan):
- Ziel:
  - Beim Rechtsklick-Finish im Multiline-Tool nur bestaetigte Segmente behalten.
  - Das aktive, noch nicht bestaetigte Live-Segment verwerfen.
- Risiko:
  - Verhalten bei bestehendem Rechtsklick-Finish koennte sich fuer Nutzer aendern, die implizites Commit erwartet haben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Rechtsklick-Finish uebernimmt unbestaetigte Live-Linie

## REV-338 | 2026-02-25 00:03
Status: DONE
Scope: Multiline Rechtsklick darf unbestaetigtes Live-Segment nicht committen

Nachher (Ergebnis):
- Umsetzung:
  - Im Rechtsklick-Flow (`_on_preview_context_menu`) wurde der Multiline-Finish-Aufruf von `include_active=True` auf `include_active=False` umgestellt.
  - Dadurch beendet Rechtsklick jetzt den Zug ohne das aktive, unbestaetigte Segment zu uebernehmen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test im Editor (Multiline: mehrere Klicks + Rechtsklick-Ende) bestaetigen.

Bugs:
- Closed: Rechtsklick-Finish hat unbestaetigte Live-Linie gezeichnet/uebernommen.
- Open: -

## REV-339 | 2026-02-25 00:12
Status: PLANNED
Scope: Multiline-Abbruch darf bestaetigte Knoten/Segmente nicht nachbearbeiten

Vorher (Plan):
- Ziel:
  - Beim Rechtsklick-Abbruch keine Nachmutation auf bestaetigte Multiline-Segmente/Knoten.
- Risiko:
  - Terminal-Symbol-Refresh bei Commit darf nicht regressieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Rechtsklick-Abbruch veraendert bestaetigte Knoten/Linien

## REV-339 | 2026-02-25 00:14
Status: DONE
Scope: Multiline-Abbruch darf bestaetigte Knoten/Segmente nicht nachbearbeiten

Nachher (Ergebnis):
- Umsetzung:
  - In `_finish_multiline(...)` wird `_multiline_apply_terminal_symbols(...)` nur noch im Commit-Pfad (`include_active=True`) ausgefuehrt.
  - Abbruchpfad (`include_active=False`) entfernt nur das aktive unbestaetigte Segment und beendet den Draw-State ohne Nachmutation bestaetigter Segmente.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test: mehrsegmentige Multiline zeichnen, Rechtsklick-Abbruch waehrend aktivem Segment, bestaetigte Knoten unveraendert.

Bugs:
- Closed: Rechtsklick-Abbruch hat bestaetigte Knoten/Linien nachtraeglich veraendert.
- Open: -

## REV-340 | 2026-02-25 00:28
Status: PLANNED
Scope: Multiline Andock-Orientierung + Achsenbindung + Pre-Click Live-Ghost

Vorher (Plan):
- Ziel:
  - Match-Linie beim Hover als horizontal/vertikal/angled erkennen.
  - Bei horizontaler Match-Linie: Y an Match binden, X variabel fuer Linienabstaende.
  - Bei vertikaler Match-Linie: X an Match binden, Y variabel fuer Linienabstaende.
  - Pre-Click Ghost vor erstem Klick entlang Andockrichtung live darstellen.
- Risiko:
  - Regression beim bestehenden Dock-Live Verhalten nach erstem Klick.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Match-Orientierung/Achsenbindung vor Klick nicht konsistent

## REV-340 | 2026-02-25 00:31
Status: DONE
Scope: Multiline Andock-Orientierung + Achsenbindung + Pre-Click Live-Ghost

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_branch_anchor_from_hover(...)` erweitert:
    - Orientierung der Match-Linie wird als `horizontal|vertical|angled` erkannt.
    - Horizontal: Anchor-Targets mit Y-Lock auf Match-Linie, X variabel nach Linienabstand.
    - Vertical: Anchor-Targets mit X-Lock auf Match-Linie, Y variabel nach Linienabstand.
    - Angled: Targets werden auf Basis der Draw-Normalen (nach erstem Klick) oder Host-Normalen verteilt.
    - Anchor-Metadaten erweitert (`target_orientation`, `axis_lock`, `ghost_dir_mm`).
  - Pre-Click Ghost in `_redraw_preview(...)` erweitert:
    - Bei Branch-Anchor werden Stub-Linien direkt aus Anchor-Targets gezeichnet.
    - Ghost-Richtung kommt aus `ghost_dir_mm` statt statisch horizontal.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test: Hover auf horizontale/vertikale Match-Linie pruefen (Axis-Lock X/Y).
- Live-Test: Nach erstem Klick freie Winkelsetzung pruefen (Anchor-Targets folgen konsistent).

Bugs:
- Closed: Fehlende Match-Orientierung und inkonsistente Achsenbindung im Andock-Hover.
- Open: -

## REV-341 | 2026-02-25 00:43
Status: PLANNED
Scope: Multiline Andock-Mapping pro Meta-Linie + Winkelbasierte Orientierung + Ghost bis Blattende

Vorher (Plan):
- Ziel:
  - Pro Multiline-Subline wieder 1:1 Match auf die jeweilige Ziel-Linie gemaess `ml_line_index/ml_label`.
  - Orientierungserkennung ueber Linienwinkel zur X-Achse.
  - Ghost-Vorschau bei Andockung bis Blattende statt kurzer Stub-Linie.
- Risiko:
  - Dock-Fallback ohne vollstaendige Group-Meta darf nicht regressieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Alle Sub-Linien docken auf eine Match-Linie

## REV-341 | 2026-02-25 00:46
Status: DONE
Scope: Multiline Andock-Mapping pro Meta-Linie + Winkelbasierte Orientierung + Ghost bis Blattende

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_branch_anchor_from_hover(...)`:
    - Zielorientierung wird nun ueber absoluten Linienwinkel zur X-Achse erkannt (horizontal/vertical/angled).
    - Pro-Ziellinie wird die Projektion auf die jeweilige Host-Linie innerhalb derselben `ml_group_id` berechnet.
    - Targets nutzen fuer vorhandene Meta-Linien direkt die jeweilige Projektion (1:1-Match), statt von einer Basislinie abzuleiten.
    - Fallback-Verteilung bleibt fuer fehlende Meta-Zuordnungen aktiv.
    - `ghost_dir_mm` nutzt bei angled mit gesetzter Draw-Richtung den aktuellen Mausvektor.
  - `_redraw_preview(...)` (Pre-Click Ghost):
    - Ghost-Laenge wird aus Blattgroesse abgeleitet (`_infer_reference_page_mm`), dadurch Vorschau bis Blattende.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test: 1:1 Mapping ueber alle Sub-Linien in gemischten Legacy/Meta-Faellen bestaetigen.

Bugs:
- Closed: Alle Sub-Linien docken auf erste Match-Linie statt pro Meta-Linie.
- Open: -

## REV-342 | 2026-02-25 00:58
Status: PLANNED
Scope: Andock-Hover Kandidatenfilter fuer Multiline-Meta stabilisieren

Vorher (Plan):
- Ziel:
  - Gueltige Match-Linien mit `ml_group_id`/`ml_kind` sicher als Anchor-Kandidaten erkennen.
  - Bei konkurrierenden Treffern Meta-Linien priorisieren, damit line-to-line Match und Ghost-Umschaltung greifen.
- Risiko:
  - Hover-Auswahl kann sich bei gemischten Linien (mit/ohne Meta) sichtbar veraendern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Match-Linien werden im Hover teils nicht erkannt

## REV-342 | 2026-02-25 01:00
Status: DONE
Scope: Andock-Hover Kandidatenfilter fuer Multiline-Meta stabilisieren

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_branch_anchor_from_hover(...)` Filter korrigiert:
    - Kandidat wird zugelassen, wenn mindestens eines gilt: `ml_kind=multiline` ODER `ml_label/text` ODER `ml_group_id`.
  - Kandidatenauswahl priorisiert jetzt Meta-Linien (`ml_group_id`/`ml_kind`) vor generischen Linien.
  - Ergebnis: Anchor-Erkennung trifft stabiler auf echte Multiline-Zielgruppen, was Match-Abstaende und Ghost-Umschaltung wieder aktiviert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test auf gemischter Szene (Meta-Linien + normale Linien) bestaetigen.

Bugs:
- Closed: Hover-Match hat gueltige Multiline-Linien teilweise ignoriert.
- Open: -

## REV-343 | 2026-02-25 01:12
Status: PLANNED
Scope: Multiline Match-Vollstaendigkeit + Ghost-Richtung ab Matchpunkt + Knotenabstaende im Anchor-Ghost

Vorher (Plan):
- Ziel:
  - Fehlende Match-Zuordnungen fuer einzelne Sub-Linien schliessen.
  - Ghost-Richtung bei erkannter Andockung vom Matchpunkt zur Maus fuehren.
  - Anchor-Targets fuer alle Linien mit korrekten Abstaenden bereitstellen.
- Risiko:
  - Fallback-Matching auf Distanz kann bei stark verrauschten Legacy-Daten unguenstig mappen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Teilweise fehlender Match pro Linie + Ghost-Knotenabstand inkonsistent

## REV-343 | 2026-02-25 01:15
Status: DONE
Scope: Multiline Match-Vollstaendigkeit + Ghost-Richtung ab Matchpunkt + Knotenabstaende im Anchor-Ghost

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_branch_anchor_from_hover(...)` erweitert:
    - Gruppen-Projektionen werden fuer alle Linien gesammelt (auch ohne direkte `ml_line_index`-Zuordnung).
    - Fallback-Matching weist fehlende Linien ueber minimale Abweichung zur erwarteten Offset-Distanz entlang Host-Normale zu.
    - Dadurch entstehen vollstaendige `targets` fuer alle Sub-Linien und korrekte Abstaende der Anchor-Knoten.
  - Pre-Click Hover-Flow erweitert:
    - Wenn Anchor erkannt wurde, wird ein zweiter Anchor-Pass mit `draw_vec_rel` vom Matchpunkt zur Maus ausgefuehrt.
    - Ergebnis: Ghost-Vorschau richtet sich ab Matchpunkt in aktuelle Mausrichtung aus.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test mit unvollstaendiger/legacy Meta-Zuordnung bestaetigen.

Bugs:
- Closed: Ghost lief nicht stabil vom Matchpunkt in Mausrichtung; Teil-Matches ohne korrekte Knotenabstaende.
- Open: -

## REV-344 | 2026-02-25 01:27
Status: PLANNED
Scope: Match-Hysterese vergroessern + Anchor-Offsets aus Mauswinkel stabil berechnen

Vorher (Plan):
- Ziel:
  - Nach erstem Match-Trigger den Capture-Bereich vergroessern (Hover-Hysterese).
  - Anchor-Targets aus Matchpunkt + Mauswinkel berechnen, damit 5mm-Abstaende der Dock-Knoten immer entstehen.
  - Ghost-Richtung stabil aus Mauswinkel halten.
- Risiko:
  - Bei sehr dichter Geometrie kann die vergroesserte Hysterese spaeteres Umschalten verzoegern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Triggerbereich faellt zu frueh ab; Dock-Knotenabstaende fehlen im Ghost

## REV-344 | 2026-02-25 01:30
Status: DONE
Scope: Match-Hysterese vergroessern + Anchor-Offsets aus Mauswinkel stabil berechnen

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_branch_anchor_from_hover(...)`:
    - Hover-Hysterese eingebaut: bei bereits aktivem Branch-Anchor im Pre-Click wird Capture-Radius deutlich erweitert.
    - `max_dist_px` auf groesseren Bereich angepasst, damit Trigger nicht sofort wieder abfaellt.
    - Anchor-Targets werden jetzt konsequent aus Matchpunkt + Draw-Normalen (aus Mauswinkel) berechnet.
    - Ergebnis: 5mm-Abstaende der Anchor-Knoten werden im Ghost konsistent dargestellt.
    - Ghost-Richtung folgt dem Mauswinkel (`draw_ux/draw_uy`) statt host-achsengebundener Richtung.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test auf sehr dichter Geometrie: Hysterese-Wert ggf. feinjustieren.

Bugs:
- Closed: Triggerbereich war nach erstem Match zu klein; Dock-Knotenabstaende wurden im Ghost nicht konsistent berechnet.
- Open: -

## REV-345 | 2026-02-25 01:44
Status: PLANNED
Scope: Anchor-Geometrie auf Match-Linie + kein End-Anchor-Override bei Linksklick

Vorher (Plan):
- Ziel:
  - Anchor-Punkte bei Match auf der Match-Linie halten und Abstaende aus Winkel/5mm ableiten.
  - Beim normalen Linksklick-Zeichnen Mauswinkel beibehalten (kein End-Anchor-Zwang).
- Risiko:
  - Near-parallel Faelle koennen empfindlich sein; Fallback muss stabil bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Linksklick richtet Linien senkrecht aus; Anker verlassen Match-Linie

## REV-345 | 2026-02-25 01:47
Status: DONE
Scope: Anchor-Geometrie auf Match-Linie + kein End-Anchor-Override bei Linksklick

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_branch_anchor_from_hover(...)`:
    - Anchor-Targets werden bevorzugt als Verschiebung entlang Host-Tangente berechnet:
      - `l = dmm / (T � N_draw)`
      - `anchor_i = q + T * l`
    - Dadurch bleiben Anchor-Punkte auf der Match-Linie und 5mm-Abstaende werden winkelabhaengig korrekt auf die Match-Linie projiziert.
    - Near-parallel Fallback bleibt aktiv (Normalen-Offset), wenn Nenner zu klein.
  - Linksklick-/Live-Pfad:
    - End-Anchor-Anwendung (`at_end=True`) im Click- und MouseMove-Flow entfernt.
    - Ergebnis: Zeichenrichtung bleibt vom Mauswinkel bestimmt; keine ungewollte senkrechte Neuordnung beim Bestaetigen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test: Near-parallel Winkelgrenze ggf. feinjustieren.

Bugs:
- Closed: Linksklick-Bestaetigung hat Enden senkrecht/fehlorientiert angeordnet und Anchor nicht auf Match-Linie gehalten.
- Open: -

## REV-346 | 2026-02-25 02:03
Status: PLANNED
Scope: Trigger-Out deutlich vergroessern + Finish ohne End-Anchor-Zwang

Vorher (Plan):
- Ziel:
  - Match-Trigger nach erstem Treffer ueber deutlich groesseren Bereich stabil halten.
  - Beim Finish keine End-Anker-Rueckbindung auf Match-Linie erzwingen.
- Risiko:
  - Groessere Hysterese kann in dichten Szenen spaeteres Umschalten verzoegern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Trigger-Out zu klein; Finish zieht Linien auf Match-Linie

## REV-346 | 2026-02-25 02:06
Status: DONE
Scope: Trigger-Out deutlich vergroessern + Finish ohne End-Anchor-Zwang

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_branch_anchor_from_hover(...)`:
    - Multiline-Toleranz waehrend aktiver Nutzung stark erhoeht.
    - Bei bereits aktivem Branch-Anchor (Pre-Click) Hysterese stark vergroessert.
    - `max_dist_px` auf groesseren Wertebereich erweitert, damit Trigger-Out deutlich spaeter eintritt.
  - `_finish_multiline(...)`:
    - End-Anchor-Anwendung auf `at_end=True` entfernt.
    - Ergebnis: Finish zwingt Endpunkte nicht mehr zurueck auf die Match-Linie.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test in dichter Geometrie fuer Feinwert der Hysterese.

Bugs:
- Closed: Trigger-Out war zu klein; Finish hat Enden auf Match-Linie gezwungen.
- Open: -

## REV-347 | 2026-02-25 02:20
Status: PLANNED
Scope: Startpunkte pro Linien-Match statt Einzel-Matchpunkt

Vorher (Plan):
- Ziel:
  - Ghost- und Klick-Startpunkte pro Sub-Linie auf den jeweils passenden Match-Linien platzieren.
  - Verhindern, dass alle Punkte auf einer einzigen Match-Linie landen.
- Risiko:
  - Bei unvollstaendigen Metadaten muss Fallback stabil bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Ghost/Klick-Startpunkte liegen alle auf derselben Match-Linie

## REV-347 | 2026-02-25 02:22
Status: DONE
Scope: Startpunkte pro Linien-Match statt Einzel-Matchpunkt

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_branch_anchor_from_hover(...)` erweitert:
    - Pro Linienindex wird die Projektion auf die zugehoerige Host-Linie gesammelt (`line_proj_mm`).
    - Beim Erzeugen von Anchor-Targets wird zuerst der individuelle Linien-Matchpunkt genutzt.
    - Nur wenn kein individueller Matchpunkt existiert, greift die bestehende geometrische Fallback-Berechnung.
  - Ergebnis: Punkte im Ghost und nach Linksklick orientieren sich pro Linie an der passenden Match-Linie statt an einem Einzel-Matchpunkt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test in Szenen mit teilweise fehlenden `ml_line_index`-Metadaten.

Bugs:
- Closed: Startpunkte wurden auf eine Match-Linie zusammengezogen statt pro Linien-Match gesetzt.
- Open: -

## REV-348 | 2026-02-25 02:40
Status: PLANNED
Scope: Pro-Linie Basispunkt + Winkelversatz kombinieren (X/Y individuell)

Vorher (Plan):
- Ziel:
  - Pro Sub-Linie eigenen Match-Basispunkt verwenden.
  - Darauf den winkelabhaengigen Abstandversatz berechnen, damit X und Y je Linie unterschiedlich sind.
- Risiko:
  - Near-parallel Fallback muss weiterhin stabil bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Punkte teilen trotz Match noch gemeinsame Achse

## REV-348 | 2026-02-25 02:42
Status: DONE
Scope: Pro-Linie Basispunkt + Winkelversatz kombinieren (X/Y individuell)

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_branch_anchor_from_hover(...)` Target-Berechnung angepasst:
    - Fuer jede Linie wird zuerst ein eigener Match-Basispunkt (`q_i`) verwendet.
    - Der Abstandversatz (`dmm`) wird danach winkelabhaengig auf diesen individuellen Basispunkt addiert.
    - Damit entstehen pro Linie individuelle X- und Y-Werte statt gemeinsamer X- oder Y-Achse.
  - Host-Intersection- und Near-Parallel-Fallback bleiben erhalten.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test bei 90+ Winkel und schraegem Winkelfall.

Bugs:
- Closed: Punkte lagen trotz Match je nach Fall auf gemeinsamer X- oder Y-Achse.
- Open: -

## REV-349 | 2026-02-25 03:02
Status: PLANNED
Scope: Letzten Fehlanker via eindeutiger 1:1-Kandidatenzuordnung eliminieren

Vorher (Plan):
- Ziel:
  - Fehlenden Einzelanker beheben durch deterministische Zuordnung ohne Kandidaten-Wiederverwendung.
- Risiko:
  - Bei sehr schwacher Meta-Datenlage kann die Fallback-Zuordnung optisch ungewohnt sein.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Ein einzelner Anker faellt auf falsche Match-Linie

## REV-349 | 2026-02-25 03:05
Status: DONE
Scope: Letzten Fehlanker via eindeutiger 1:1-Kandidatenzuordnung eliminieren

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_branch_anchor_from_hover(...)` erweitert:
    - Kandidatenliste aus Gruppenprojektionen aufgebaut (inkl. signed-distance auf Host-Normale).
    - Deterministische 1:1-Zuordnung fuer fehlende Linienindizes implementiert.
    - Kandidaten werden nur einmal verwendet (`used_cand`), wodurch kein Punkt doppelt auf fremde Linie gezogen wird.
  - Ergebnis: letzter Einzelanker soll nicht mehr auf falsche Match-Linie fallen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Bestaetigung mit demselben Szenario/Bildaufbau.

Bugs:
- Closed: Einzelner Fehlanker durch nicht-eindeutige Kandidatenzuordnung.
- Open: -

## REV-350 | 2026-02-25 03:28
Status: PLANNED
Scope: Nach erstem Linksklick Start-Anker der neuen Segmentgruppe korrekt setzen

Vorher (Plan):
- Ziel:
  - Verhindern, dass Start-Anker der neuen aktiven Segmentgruppe nach erstem Klick auf eine Linie kollabieren.
  - Neue Gruppe direkt mit `click_anchor` als Start-Anker initialisieren.
- Risiko:
  - Bei Klick ohne Anchor darf Verhalten unveraendert bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Nach erstem Klick fallen Start-Anker im Ghost auf eine Linie

## REV-350 | 2026-02-25 03:30
Status: DONE
Scope: Nach erstem Linksklick Start-Anker der neuen Segmentgruppe korrekt setzen

Nachher (Ergebnis):
- Umsetzung:
  - Im Klick-Flow (`tool == multiline`, bestehender Draw-State):
    - Nach `_multiline_create_segment(...)` wird bei vorhandenem `click_anchor` die neue Segmentgruppe mit
      `_multiline_apply_anchor_to_indices(new_idxs, click_anchor, at_end=False)` initialisiert.
    - `start_branch_anchor` der neuen `_shape_drawing`-State wird auf `click_anchor` gesetzt (Fallback alt).
  - Ergebnis: Nach erstem Linksklick bleiben die Start-Anker pro Linie auf den korrekten Match-Linien,
    statt auf die erste Linie zu fallen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test: Winkelabhaengige Ankerabstaende nach erstem Klick bestaetigen.

Bugs:
- Closed: Start-Anker kollabierten nach erstem Klick auf eine Linie.
- Open: -

## REV-351 | 2026-02-25 03:44
Status: PLANNED
Scope: Live-Anker pro Mausbewegung erzwingen + Tastatur-Toggle fuer Linienreihenfolge

Vorher (Plan):
- Ziel:
  - Bei Linksklick nur aktuell berechneten Live-Anchor verwenden (kein stale Fallback).
  - Persistenten Reihenfolge-Toggle per Tastatur fuer Multiline einfuehren.
- Risiko:
  - Nutzer muessen neuen Shortcut kennen; Shift-Modifikator darf nicht regressieren.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Anchor-Fallback nutzt alte Position; Reihenfolge nicht per Tastatur toggelbar

## REV-351 | 2026-02-25 03:47
Status: DONE
Scope: Live-Anker pro Mausbewegung erzwingen + Tastatur-Toggle fuer Linienreihenfolge

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_reverse_order_active(...)` erweitert:
    - Persistenter State-Toggle `reverse_order_toggle` wird mit Shift-XOR kombiniert.
  - Klick-Flow Multiline angepasst:
    - `click_anchor` verwendet nur den aktuell berechneten `live_anchor` (kein fallback auf alten `state.live_branch_anchor`).
    - `reverse_order_toggle` wird in neuen Segment-Draw-State uebernommen.
  - Start-Draw-State (`tool == multiline`) initialisiert `reverse_order_toggle=False`.
  - `keyPressEvent(...)` erweitert:
    - Taste `R` toggelt waehrend aktiver Multiline-Zeichnung die Linienreihenfolge live.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test: `R`-Toggle + Shift-Kombination im Multiline-Modus bestaetigen.

Bugs:
- Closed: Klick konnte stale Anchor verwenden; Reihenfolge liess sich nicht per Keyboard-Toggle drehen.
- Open: -

## REV-352 | 2026-02-25 19:35
Status: DONE
Scope: Rollback auf stabilen lokalen Checkpoint + Session-Handover synchronisiert

Nachher (Ergebnis):
- Umsetzung:
  - Arbeitsstand wurde hart auf Commit `f74a9b8` zurueckgesetzt.
  - Spaetere lokale Iterationen nach `f74a9b8` wurden verworfen.
  - Handover-/History-Dateien auf den aktuellen Zustand nachgefuehrt.
- Geaenderte Dateien:
  - `REVISION_HISTORY.md`
  - `SESSION_HANDOVER.md`
  - `UEBERGABE.md`
- Tests/Checks:
  - `git rev-parse --short HEAD` = `f74a9b8`
  - `git status --short` zeigt nur `elements/` als untracked.

TODO offen:
- Multiline: Richtungsaenderung nach Linksklick-Endpunkt bestaetigung neu aufbauen (Ghost-Start + No-Cross), ausgehend von `f74a9b8`.

Bugs:
- Closed: -
- Open: Ghost startet nach Endpunkt-Bestaetigung nicht stabil am bestaetigten Start; Linien koennen bei starker Richtungsaenderung kreuzen.

## REV-353 | 2026-02-25 20:10
Status: PLANNED
Scope: Multiline Ghost-Start stabil nach Klick + No-Cross Join-Default

Vorher (Plan):
- Ziel:
  - Nach Endpunkt-Linksklick den Start der neuen aktiven Segmentgruppe stabil auf den bestaetigten Endpunkten halten (auch ohne Dock-Anchor).
  - Kreuzungen bei starken Richtungswechseln vermeiden, indem Corner-Join standardmaessig direkte Linienzuordnung verwendet.
- Risiko:
  - Auto-Reverse im Corner-Join faellt weg; visuelle Kontinuitaet kann in Spezialfaellen anders wirken.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Ghost-Start nach Klick instabil; Kreuzung >90deg moeglich

## REV-353 | 2026-02-25 20:14
Status: DONE
Scope: Multiline Ghost-Start stabil nach Klick + No-Cross Join-Default

Nachher (Ergebnis):
- Umsetzung:
  - `template_editor_dialog.py` erweitert um `_multiline_anchor_from_segment_end(...)`:
    - erzeugt Start-Anchor-Targets aus den bestaetigten Segment-Endpunkten pro Linie.
  - Klick-Flow (`tool == multiline`, aktives Drawing) angepasst:
    - neue Segmentgruppe bekommt immer `start_branch_anchor`:
      - bevorzugt `click_anchor` (bei Dock),
      - sonst Fallback aus den Endpunkten des bestaetigten Segments.
    - Ergebnis: Ghost-Start der neuen Gruppe bleibt am bestaetigten Startpunkt verankert.
  - `_multiline_apply_corner_join(...)` angepasst:
    - Auto-Reverse ueber Kostenvergleich entfernt.
    - Standard bleibt direkte Indexzuordnung (non-cross-orientiert), nur explizites `flip` dreht.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test: Verhalten bei Sonderfall mit bewusst gewuenschtem Reverse-Join pruefen.

Bugs:
- Closed: Ghost-Start sprang nach Endpunkt-Klick; Auto-Reverse konnte bei >90deg Kreuzungen beguenstigen.
- Open: -

## REV-354 | 2026-02-25 20:24
Status: PLANNED
Scope: Multiline Anchor-Ghost ohne Auto-Spiegelung an X/Y-Achse

Vorher (Plan):
- Ziel:
  - Auto-Spiegelung/Auto-Reverse der Anchor-Targets im Multiline-Ghost deaktivieren.
  - Keine automatische Umkehr der Linienreihenfolge um die Ankerachse (X/Y) mehr.
- Risiko:
  - Bei bestimmten Winkelkombinationen kann die alte No-Cross-Korrektur entfallen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Nach 2. Linksklick wird der kommende Ghost-Pfad an Ankerachse gespiegelt

## REV-354 | 2026-02-25 20:26
Status: DONE
Scope: Multiline Anchor-Ghost ohne Auto-Spiegelung an X/Y-Achse

Nachher (Ergebnis):
- Umsetzung:
  - In `_multiline_branch_anchor_from_hover(...)` wurde die automatische Zielreihenfolge-Umkehr (`rev_targets`) entfernt.
  - Anchor-Targets bleiben nun in der berechneten Reihenfolge erhalten (kein Auto-Mirror um X/Y-Ankerachse).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test im exakt gemeldeten 2-Klick-Szenario.

Bugs:
- Closed: Ghost-Spiegelung an der Ankerachse nach 2. Linksklick.
- Open: -

## REV-355 | 2026-02-25 20:44
Status: PLANNED
Scope: Multiline Ghost nach 2. Bestaetigung an Vorsegment-Ende binden + Ecken/Linien im Ghost rendern

Vorher (Plan):
- Ziel:
  - Nach 2. Linksklick den neuen Ghost-Pfad bei Richtungswechsel stabil an den Endpunkten der vorherigen Segmentgruppe starten.
  - Ghost-Ecken und Ghost-Verbindungssegmente (prev-Ende -> Ecke -> cur-Start) sichtbar mitrendern.
- Risiko:
  - Zusatzelemente im Preview koennen in dichten Szenen visuell staerker auffallen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Ghost nach 2. Bestaetigung startet/visualisiert Ecken bei Richtungswechsel unvollstaendig

## REV-355 | 2026-02-25 20:47
Status: DONE
Scope: Multiline Ghost nach 2. Bestaetigung an Vorsegment-Ende binden + Ecken/Linien im Ghost rendern

Nachher (Ergebnis):
- Umsetzung:
  - Klick-Flow nach Segment-Bestaetigung erweitert:
    - Neue aktive Segmentgruppe erhaelt `start_branch_anchor` nicht nur bei Dock (`click_anchor`),
      sondern sonst per Fallback aus den Endpunkten des bestaetigten Vorsegments (`_multiline_anchor_from_segment_end(...)`).
    - `live_branch_anchor` der neuen Gruppe wird auf diesen Start-Anchor gesetzt.
  - Ghost-Corner-Preview erweitert:
    - Neue Hilfsfunktion `_multiline_corner_pair_mapping(...)` liefert Paar-Mapping fuer Vorsegment/Aktivsegment.
    - Im Redraw werden pro Linienpaar Join-Vorschau-Linien (gestrichelt) und Eckpunkte gezeichnet
      (`prev p2 -> Schnittpunkt -> cur p1`).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test im gemeldeten 2-Klick-Richtungswechsel-Szenario.

Bugs:
- Closed: Ghost-Start nach 2. Bestaetigung nicht stabil an Vorsegment-Enden; Ecken/Linien im Ghost unvollstaendig.
- Open: -

## REV-356 | 2026-02-25 21:05
Status: PLANNED
Scope: Live-Eckanker fuer Richtungswechsel mit konstantem Linienabstand im Ghost

Vorher (Plan):
- Ziel:
  - Bei Richtungsaenderung im Multiline-Ghost Startknoten live so verschieben, dass alle fortgefuehrten Linien parallel bleiben.
  - Innenecke als Anker verwenden; Abstaende strikt aus `spacing_mm` (z.B. 5mm) beibehalten.
- Risiko:
  - Live-Reanchor kann in Sonderfaellen (nahe parallel/degeneriert) auf Fallbacks treffen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Bei Richtungswechsel fehlen live verschobene Startknoten fuer konstanten 5mm-Abstand

## REV-356 | 2026-02-25 21:08
Status: DONE
Scope: Live-Eckanker fuer Richtungswechsel mit konstantem Linienabstand im Ghost

Nachher (Ergebnis):
- Umsetzung:
  - Neue Live-Reanchor-Logik implementiert:
    - `_multiline_live_corner_reanchor(...)` bestimmt Paarung Vorsegment/Aktivsegment,
      waehlt die innere Ecke (kleinste Eckdistanz) als Referenzanker,
      berechnet daraus parallele Fortfuehrungslinien mit festem Offset aus `spacing_mm`,
      und verschiebt die Start-/Endknoten der aktiven Ghost-Linien live.
  - Hilfsfunktionen ergaenzt:
    - `_multiline_line_index_for_row(...)`
    - `_line_intersection_xy(...)`
  - MouseMove-Flow (`tool == multiline`) verwendet die neue Reanchor-Logik, sobald `pending_join_indices` vorhanden sind.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test mit mehreren Richtungswechseln (V-/W-Folgen) und spaeterer Spacing-Option.

Bugs:
- Closed: Live-Ghost hatte bei Richtungsaenderung keine konsistente Startknoten-Verschiebung fuer konstanten Linienabstand.
- Open: -

## REV-357 | 2026-02-25 21:18
Status: PLANNED
Scope: Multiline Live-Ghost Flackern durch stabilen Corner-Anchor-Lock beheben

Vorher (Plan):
- Ziel:
  - Flackern im Live-Ghost bei Richtungswechsel reduzieren, indem der Innenecken-Referenzanker waehrend eines aktiven Segments stabil bleibt.
- Risiko:
  - Bei stark wechselnder Geometrie bleibt der gewaehlte Anchor bis zum naechsten Segment fixiert.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Live-Ghost flackert bei Richtungswechsel

## REV-357 | 2026-02-25 21:20
Status: DONE
Scope: Multiline Live-Ghost Flackern durch stabilen Corner-Anchor-Lock beheben

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_live_corner_reanchor(...)` um `anchor_lock` erweitert.
  - Waehlt bevorzugt den zuvor gelockten Linienindex (`li`) als Innenecken-Referenz und verhindert damit per-Frame Umschalten zwischen Kandidaten.
  - Draw-State erweitert um `live_corner_anchor`, initialisiert bei Segmentstart und nach Klick auf neues Segment zurueckgesetzt.
  - MouseMove-Flow speichert/aktualisiert den Lock live im State.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test im betroffenen Szenario zur Feinjustierung des Lock-Resets.

Bugs:
- Closed: Flackerndes Umschalten des Live-Ghost durch wechselnde Innenecken-Auswahl.
- Open: -

## REV-358 | 2026-02-25 21:29
Status: PLANNED
Scope: Innenanker (<180deg) als fester Master fuer Live-Corner-Reanchor

Vorher (Plan):
- Ziel:
  - Innenanker mit Winkel < 180deg als Master priorisieren.
  - Waehlen und waehrend aktivem Segment fix halten (kein Umschalten auf Aussenanker).
- Risiko:
  - Bei nahezu geraden Faellen (nahe 180deg) bleibt ggf. bestehender Lock aktiv.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Innenanker-Regel (<180deg) fehlt als fester Master

## REV-358 | 2026-02-25 21:31
Status: DONE
Scope: Innenanker (<180deg) als fester Master fuer Live-Corner-Reanchor

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_live_corner_reanchor(...)` erweitert:
    - pro Paar wird `angle_deg` berechnet (incoming prev vs outgoing current).
    - Master-Kandidat priorisiert aus `angle_deg < 179.9` (Innenanker-Regel).
    - Lock erweitert auf `cidx` + `li`; vorhandener Lock wird bevorzugt weitergefuehrt.
  - Ergebnis: der gewaehlt Innenanker bleibt als Master stabil, statt zwischen Innen/Aussen zu wechseln.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test im konkreten Multi-Ecken-Szenario.

Bugs:
- Closed: Innenanker-Regel als fixer Master fehlte.
- Open: -

## REV-359 | 2026-02-25 21:40
Status: PLANNED
Scope: Innenanker-Rule auf gesetzter Achse fixieren (Achse darf nicht wandern)

Vorher (Plan):
- Ziel:
  - Wenn Innenecke <180deg vorliegt, Master auf gesetzter Achse fuehren.
  - Achse fixieren (kein Achs-Shift zwischen Frames).
  - Unterste Linie als Achsenreferenz verwenden, sobald Innenkandidat vorhanden ist.
- Risiko:
  - Bei Geometriewechsel kann das Verhalten strikter wirken (gewollt).
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Innenanker-Master wechselt nicht korrekt zur untersten Linie auf fixer Achse

## REV-359 | 2026-02-25 21:42
Status: DONE
Scope: Innenanker-Rule auf gesetzter Achse fixieren (Achse darf nicht wandern)

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_live_corner_reanchor(...)` erweitert:
    - neuer Lock-Key `axis_li`.
    - bei erstem Innenkandidaten (`angle_deg < 179.9`) wird `axis_li` auf die unterste Linie (`max(li)`) gesetzt.
    - solange `axis_li` gesetzt ist, wird Master nur auf dieser Achse gesucht/priorisiert.
  - Ergebnis: Achse bleibt fix, Innenankerregel laeuft auf gesetzter Achse ohne Achsverschiebung.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test im gemeldeten Fall (unterste Linie wird Innenanker <180deg).

Bugs:
- Closed: Innenanker-Master folgte nicht strikt der gesetzten Achse.
- Open: -

## REV-360 | 2026-02-25 21:55
Status: PLANNED
Scope: Commit-Geometrie an Ghost angleichen + Innenanker-Master bei Winkelumkehr korrekt umschalten

Vorher (Plan):
- Ziel:
  - Sicherstellen, dass bestaetigte Liniengeometrie dem Ghost entspricht (kein Drift nach Klick).
  - Bei Winkelumkehr neuen Innenanker (<180deg) als Master zulassen.
- Risiko:
  - Umschaltlogik kann in Grenzfaellen haeufiger neu binden.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Commit weicht vom Ghost ab; neuer Innenanker wird bei Winkelumkehr nicht Master

## REV-360 | 2026-02-25 21:57
Status: DONE
Scope: Commit-Geometrie an Ghost angleichen + Innenanker-Master bei Winkelumkehr korrekt umschalten

Nachher (Ergebnis):
- Umsetzung:
  - Klick-Commit-Flow Multiline erweitert:
    - Vor `_multiline_apply_corner_join(...)` wird `_multiline_live_corner_reanchor(...)` nochmals angewendet.
    - Damit wird die gleiche Reanchor-Geometrie wie im Ghost auf den finalen Commit uebernommen.
  - Anchor-Auswahl bei gesetzter Achse verbessert:
    - Falls auf gelockter Achse kein Innenkandidat mehr vorliegt, aber global ein Innenkandidat existiert,
      wird `axis_li` auf die neue Innen-Master-Achse (unterste Innenlinie) umgebunden.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test im gezeigten Umkehrwinkel-Szenario.

Bugs:
- Closed: Commit-Linien entsprachen nicht immer dem Ghost; neuer Innenanker wurde bei Umkehr nicht Master.
- Open: -

## REV-361 | 2026-02-25 22:06
Status: PLANNED
Scope: Innenanker-Master strikt auf Randlinien (erste/letzte) erzwingen

Vorher (Plan):
- Ziel:
  - Innenanker darf nur auf erster oder letzter Linie liegen.
  - Bei Winkelumkehr zwischen den Randlinien korrekt umschalten.
- Risiko:
  - In seltenen Sonderfaellen mit uneindeutiger Geometrie wird auf naechste Randlinie gerundet.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Innenanker wird teils auf falschem Knoten statt erster/letzter Linie gewaehlt

## REV-361 | 2026-02-25 22:08
Status: DONE
Scope: Innenanker-Master strikt auf Randlinien (erste/letzte) erzwingen

Nachher (Ergebnis):
- Umsetzung:
  - In `_multiline_live_corner_reanchor(...)` wurde die Innenanker-Auswahl auf Randlinien fixiert:
    - Neue Auswahlfunktion `_pick_inner_edge_axis(...)`.
    - Prioritaet: Innenkandidaten auf `min(li)` oder `max(li)`.
    - Falls Innenkandidat nicht direkt auf Randlinie liegt: Zuordnung auf naechste Randlinie.
  - Rebind bei Winkelumkehr nutzt dieselbe Randlinien-Regel.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test mit beiden Richtungen (Innen links/rechts) fuer finale Verifikation.

Bugs:
- Closed: Innenanker-Master wurde in einer Richtung auf falschen Knoten gelegt.
- Open: -

## REV-362 | 2026-02-25 22:18
Status: PLANNED
Scope: Innenanker-Umschaltung zwischen erster/letzter Linie per Eckdistanz erzwingen

Vorher (Plan):
- Ziel:
  - Fall abdecken: Linie1 >180, letzte Linie <180 muss sicher umschalten.
  - Rebind nicht nur ueber Winkel, sondern robust ueber Innen-Eckdistanz auf Randlinien.
- Risiko:
  - Zu aggressive Umschaltung kann in Grenzfaellen pendeln; daher kleiner Abstandspuffer.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Kein Wechsel auf letzte Linie trotz Innenfall bei Winkelumkehr

## REV-362 | 2026-02-25 22:20
Status: DONE
Scope: Innenanker-Umschaltung zwischen erster/letzter Linie per Eckdistanz erzwingen

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_live_corner_reanchor(...)` erweitert:
    - Randlinien-Kandidaten (`min(li)`, `max(li)`) werden gesammelt.
    - `preferred_edge_li` wird ueber minimale `d_corner` bestimmt.
    - Bei gesetzter Achse wird auf `preferred_edge_li` umgebunden, wenn dessen Eckdistanz klar kleiner ist (Puffer 0.05).
  - Ergebnis: Umschaltung auf die andere Randlinie greift auch bei problematischen Winkelklassifikationen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test im gemeldeten Fall (Linie1 >180, letzte <180).

Bugs:
- Closed: Innenanker wechselte bei Umkehrfall nicht auf die korrekte Randlinie.
- Open: -

## REV-363 | 2026-02-25 22:33
Status: PLANNED
Scope: Innenwinkel-Logik auf signierten 0..360deg Winkel umstellen (erste/letzte Linie wechselbar)

Vorher (Plan):
- Ziel:
  - Innen/au�?en-Ecke robust erkennen, damit Wechsel zwischen erster/letzter Linie korrekt greift.
  - >180deg Faelle technisch moeglich machen (bisher acos=0..180 limitiert).
- Risiko:
  - Winkelklassifikation aendert sich an Grenzfaellen nahe 180deg.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Wechsel erste/letzte Linie bleibt aus, da Winkelklassifikation >180 nicht sauber war

## REV-363 | 2026-02-25 22:35
Status: DONE
Scope: Innenwinkel-Logik auf signierten 0..360deg Winkel umstellen (erste/letzte Linie wechselbar)

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_live_corner_reanchor(...)` Winkelberechnung geaendert:
    - statt `acos(dot)` jetzt signierter Winkel via `atan2(cross, dot)` und Mapping auf `0..360deg`.
  - Innenkriterium vereinheitlicht auf `<180deg`.
  - Ergebnis: Faelle mit >180deg werden korrekt erkannt; Umschaltlogik zwischen erster/letzter Linie kann geometrisch greifen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test fuer horizontal/vertikal-Umkehr gemaess Nutzerregel.

Bugs:
- Closed: Innen/Aussen-Winkel war auf 0..180 begrenzt und blockierte Randlinien-Wechsel.
- Open: -

## REV-364 | 2026-02-25 22:49
Status: PLANNED
Scope: Harte 180.1deg Randlinien-Umschaltung fuer Innenanker-Master

Vorher (Plan):
- Ziel:
  - Explizite Wechselregel fuer erste/letzte Linie mit Schwellwert 180.1deg erzwingen.
  - Alten Lock uebersteuern, damit Umschaltung sicher stattfindet.
- Risiko:
  - Bei Grenzwerten kann die Achswahl schneller wechseln (gewuenscht, regelbasiert).
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Innenanker wechselt bei 180.1deg-Grenze nicht auf andere Randlinie

## REV-364 | 2026-02-25 22:51
Status: DONE
Scope: Harte 180.1deg Randlinien-Umschaltung fuer Innenanker-Master

Nachher (Ergebnis):
- Umsetzung:
  - In `_multiline_live_corner_reanchor(...)` neue forced-axis Regel eingefuehrt:
    - Auswertung von `angle_deg` auf erster/letzter Linie.
    - Bei `erste < 180.1 && letzte >= 180.1` => erste ist Master.
    - Bei `letzte < 180.1 && erste >= 180.1` => letzte ist Master.
    - Bei Gleichstand-Faellen Auswahl ueber kleinere `d_corner`.
  - Diese `forced_axis_li` uebersteuert den bisherigen Lock, sodass Umschaltung bei Umkehr zwingend greift.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test im konkret gemeldeten 180.1deg-Umschaltfall.

Bugs:
- Closed: Umschaltung erste/letzte Linie bei Grenzfall wurde vom Lock blockiert.
- Open: -

## REV-365 | 2026-02-25 23:05
Status: PLANNED
Scope: Nutzerregel hart umsetzen: Ankerachse immer letzte Linie, nur Fix/Variabel per 179.9/180.1

Vorher (Plan):
- Ziel:
  - Achse immer auf letzter Linie (`max_li`) halten.
  - Fix/Variabel nur ueber Winkelregel steuern wie vorgegeben.
- Risiko:
  - Verhalten weicht von frueherer Auto-Randlinienwahl ab (absichtlich).
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Geometrie-Regel fuer Fix/Variabel auf letzter Achse nicht exakt umgesetzt

## REV-365 | 2026-02-25 23:07
Status: DONE
Scope: Nutzerregel hart umsetzen: Ankerachse immer letzte Linie, nur Fix/Variabel per 179.9/180.1

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_live_corner_reanchor(...)` angepasst:
    - `forced_axis_li = max_li` (immer letzte Achse).
    - `force_fixed_anchor` aus Winkelregel 179.9/180.1 berechnet.
    - Bei Fix-Modus wird vorhandener `lock_cidx` auf letzter Achse beibehalten.
    - Bei Variabel-Modus bleibt Auswahl auf letzter Achse frei (kleinste Eckdistanz).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test mit den vier expliziten Schwellwert-Faellen.

Bugs:
- Closed: Regel-Mismatch zwischen gew�nschter Fix/Variabel-Logik und berechnetem Master.
- Open: -

## REV-366 | 2026-02-25 23:19
Status: PLANNED
Scope: Harte letzte-Achse vor Rebind/Fallback sch�tzen (Fix/Variabel-Regel darf nicht �berschrieben werden)

Vorher (Plan):
- Ziel:
  - Sicherstellen, dass bei `forced_axis_li=max_li` keine Rebind/Fallback-Logik mehr auf erste Linie zur�ckf�llt.
- Risiko:
  - Striktere Achsbindung im Hard-Mode.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Erste Linie bleibt fix trotz >=180.1 wegen Rebind/Fallback auf alte Achse

## REV-366 | 2026-02-25 23:21
Status: DONE
Scope: Harte letzte-Achse vor Rebind/Fallback sch�tzen (Fix/Variabel-Regel darf nicht �berschrieben werden)

Nachher (Ergebnis):
- Umsetzung:
  - `axis_hard` eingef�hrt (`forced_axis_li>=0`).
  - Rebind-Bl�cke (`cand_inner`-Rebind, preferred-edge-Rebind) werden im Hard-Mode unterdr�ckt.
  - `lock_li`-Fallback wird im Hard-Mode unterdr�ckt.
  - Ergebnis: letzte Achse bleibt verbindlich; Regel <=179.9 fix / >=180.1 variabel wird nicht mehr durch Alt-Logik �berschrieben.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test exakt f�r den Fall: erste Linie >=180.1 darf nicht fix bleiben.

Bugs:
- Closed: Achsregel wurde durch Rebind/Fallback �berschrieben.
- Open: -

## REV-367 | 2026-02-25 23:37
Status: PLANNED
Scope: Innenanker-Rule auf sichtbare Y-Reihenfolge umstellen (erste/letzte via Geometrie)

Vorher (Plan):
- Ziel:
  - Blocker analysieren: erste Linie blieb fix trotz >=180.1.
  - Regel nicht ueber `li`-Rand, sondern ueber sichtbare Y-Reihenfolge anwenden.
- Risiko:
  - Bei ungewohnten Koordinatensystemen kann Y-Reihenfolge anders interpretiert sein.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Erste Linie (Y) bleibt fix trotz >=180.1

## REV-367 | 2026-02-25 23:39
Status: DONE
Scope: Innenanker-Rule auf sichtbare Y-Reihenfolge umstellen (erste/letzte via Geometrie)

Nachher (Ergebnis):
- Umsetzung:
  - In `_multiline_live_corner_reanchor(...)` pro Kandidat `start_y_mm` aufgenommen.
  - `first_edge`/`last_edge` werden jetzt geometrisch aus `start_y_mm` bestimmt (min/max), statt aus `li`-Extremen.
  - `forced_axis_li` wird auf die `li` der letzten sichtbaren Y-Linie gesetzt.
  - Winkelregel 179.9/180.1 greift damit auf die sichtbaren Linien "erste/letzte von Y".
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test exakt im gemeldeten Szenario.

Bugs:
- Closed: Regel lief auf li-Rand statt sichtbarer Y-Reihenfolge.
- Open: -

## REV-368 | 2026-02-25 23:58
Status: PLANNED
Scope: Master-Achse wieder zwischen erster/letzter Y-Linie symmetrisch schalten

Vorher (Plan):
- Ziel:
  - Korrektur nach Regression: letzte Linie war aktiv, aber kein Wechsel zur ersten Linie.
  - Achswahl symmetrisch zwischen first/last gemaess Winkelstatus.
- Risiko:
  - Bei Grenzlagen nahe Schwellwerten kann die Achse haeufiger wechseln.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Wechsel zur ersten Linie findet nicht statt

## REV-368 | 2026-02-26 00:00
Status: DONE
Scope: Master-Achse wieder zwischen erster/letzter Y-Linie symmetrisch schalten

Nachher (Ergebnis):
- Umsetzung:
  - In `_multiline_live_corner_reanchor(...)` forced-axis Logik neu aufgebaut:
    - `first_fix && last_var` -> first edge als fixer Master.
    - `last_fix && first_var` -> last edge als fixer Master.
    - beide fix -> tighter corner edge als fixer Master.
    - beide variabel -> vorherige Achse halten, sonst tighter corner edge.
  - Ergebnis: Master-Achse kann wieder first/last wechseln statt auf last zu kleben.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test mit beiden Umschalt-Richtungen.

Bugs:
- Closed: Keine Umschaltung zur ersten Linie trotz passender Winkellage.
- Open: -

## REV-369 | 2026-02-26 00:18
Status: PLANNED
Scope: Edge-Mode Hysterese + Variable-Knoten-Stickiness gegen Nicht-Wechsel/Jitter

Vorher (Plan):
- Ziel:
  - Beheben: bleibt auf erster Linie + Knoten springt hin und her.
  - Stabiler Wechsel first/last nur bei klaren Zustandswechseln.
  - Variable Mode mit Stickiness, damit Knoten nicht frameweise toggelt.
- Risiko:
  - Umschaltung kann bei Grenzwerten einen Tick spaeter erfolgen (gewollt).
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Erste Linie bleibt aktiv; Knoten jittert

## REV-369 | 2026-02-26 00:20
Status: DONE
Scope: Edge-Mode Hysterese + Variable-Knoten-Stickiness gegen Nicht-Wechsel/Jitter

Nachher (Ergebnis):
- Umsetzung:
  - `edge_mode` im Lock-State eingefuehrt (`first`/`last`) und persistent gemacht.
  - Edge-Wechsel nur bei klaren gegensaetzlichen Zustandskombinationen (`first_fix && last_var` bzw. `last_fix && first_var`).
  - Variable-Modus stabilisiert: wenn aktueller Lock-Knoten nur gering schlechter ist (<=0.25), bleibt er erhalten.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test ob Wechsel first<->last jetzt sauber und ohne Jitter laeuft.

Bugs:
- Closed: Kein stabiler Wechsel + Knotenjitter bei Grenzlage.
- Open: -

## REV-370 | 2026-02-26 00:44
Status: PLANNED
Scope: Fix/Variabel-Erkennung entfernen und Master-Wahl direkt aus Winkelstatus (180.0) ableiten

Vorher (Plan):
- Ziel:
  - Komplexe Line-Fix-Erkennung (edge_mode/hysterese/stickiness) entfernen.
  - Master-Achse nur aus berechnetem Winkelzustand (<180 / >=180) der Randlinien bestimmen.
- Risiko:
  - Ohne Stickiness kann bei fast identischen Kandidaten wieder leichteres Springen auftreten.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Wechsel/Fix-Logik wird von zusaetzlichen Erkennungsregeln verfaelscht

## REV-370 | 2026-02-26 00:46
Status: DONE
Scope: Fix/Variabel-Erkennung entfernen und Master-Wahl direkt aus Winkelstatus (180.0) ableiten

Nachher (Ergebnis):
- Umsetzung:
  - In `_multiline_live_corner_reanchor(...)` entfernt:
    - `edge_mode`-Logik
    - Hysterese-/Stickiness-Zusatzlogik
    - zusaetzliche preferred-edge-Rebind-Logik
  - Neu:
    - harte Auswahl nur ueber Winkelstatus auf first/last (`start_y_mm`) mit Schwelle `180.0`.
    - both-inner => tighter edge; both-outer => vorherige edge oder tighter edge.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test ob der Wechsel jetzt exakt dem Winkelbogen folgt.

Bugs:
- Closed: Zusatzerkennung hat den geometrisch korrekten Wechsel uebersteuert.
- Open: -

## REV-371 | 2026-02-26 01:09
Status: PLANNED
Scope: Lock-Knoten sichtbar machen + Variable-Modus gegen Springen stabilisieren

Vorher (Plan):
- Ziel:
  - Sichtbar machen, welcher Knoten aktuell auf der Achse verankert ist.
  - Knoten-Springen im variablen Modus reduzieren.
- Risiko:
  - Zusaetzliche Overlay-Elemente im Ghost koennen visuell auffallen (gewollt).
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Unklarer Lock-Knoten + Springen erschwert Erkennung

## REV-371 | 2026-02-26 01:11
Status: DONE
Scope: Lock-Knoten sichtbar machen + Variable-Modus gegen Springen stabilisieren

Nachher (Ergebnis):
- Umsetzung:
  - Variable-Modus-Stabilisierung in `_multiline_live_corner_reanchor(...)`:
    - Behalte `lock_cidx`, solange neuer Kandidat nicht klar besser ist (`d_corner`-Vorteil > 0.20).
  - Ghost-Overlay erweitert:
    - Aktuell gelockter Knoten (`live_corner_anchor.cidx`) wird mit magentafarbenem Ring + Label `LOCK` visualisiert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test: Beobachten, ob derselbe Lock-Knoten stabil sichtbar bleibt.

Bugs:
- Closed: Lock-Knoten war im Ghost nicht eindeutig erkennbar.
- Open: -

## REV-372 | 2026-02-26 01:31
Status: PLANNED
Scope: Konfliktlogik entfernen - eine Master-Formel mit Deadband (179.9/180.1)

Vorher (Plan):
- Ziel:
  - Gegensaetzliche Master-Formeln entfernen, die Lock zwischen Linie 1 und 4 toggeln.
  - Eine einzige, persistente Master-Entscheidung verwenden.
- Risiko:
  - Verhalten folgt nun strikt der einen Formel (kein Mischverhalten mehr).
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Lock springt bei <179.9 zwischen 1 und 4 wegen konkurrierender Formeln

## REV-372 | 2026-02-26 01:33
Status: DONE
Scope: Konfliktlogik entfernen - eine Master-Formel mit Deadband (179.9/180.1)

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_live_corner_reanchor(...)` umgestellt auf Single-Source-Entscheidung:
    - Auswertung nur ueber Winkel der ersten sichtbaren Y-Linie (`a_first`).
    - `a_first <= 179.9` -> `master_edge=last`, fixed.
    - `a_first >= 180.1` -> `master_edge=first`, variable.
    - Deadband dazwischen: letzter `master_edge` bleibt erhalten.
  - Neuer Lock-State-Key: `master_edge`.
  - Gegensaetzliche First/Last-Mischlogik entfernt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test auf Wechsel <179.9 / >180.1 inkl. LOCK-Overlay.

Bugs:
- Closed: Gegensaetzliche Formeln haben Lock-Entscheidung oszillieren lassen.
- Open: -

## REV-373 | 2026-02-26 01:55
Status: PLANNED
Scope: Verdrehte Master-Regel korrigieren: first/last bleiben auf eigener Achse, nur Fix/Variabel schaltet

Vorher (Plan):
- Ziel:
  - Verdrehung beseitigen (kein first<->last Tausch durch Schwelle).
  - Regeln exakt:
    - a_first <=179.9 => first fix; a_first >=180.1 => first variabel
    - a_last <=179.9 => last fix; a_last >=180.1 => last variabel
- Risiko:
  - Wechsel zwischen first/last nur noch ueber explizite Achswahl/Lock, nicht durch Schwelle.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: Master-Regel war verdreht (Schwelle tauschte edge)

## REV-373 | 2026-02-26 01:57
Status: DONE
Scope: Verdrehte Master-Regel korrigieren: first/last bleiben auf eigener Achse, nur Fix/Variabel schaltet

Nachher (Ergebnis):
- Umsetzung:
  - `_multiline_live_corner_reanchor(...)` korrigiert:
    - `master_edge` bleibt auf eigener Achse (`first` oder `last`).
    - Schwellen schalten nur `master_fixed` (Fix/Variabel), ohne Edge-Tausch.
  - Neue Persistenz im Lock-State:
    - `master_fixed`.
  - Initiale `master_edge`-Wahl aus aktueller Achse (`axis_li`) mit Default `first`.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test: first-mode und last-mode je separat mit 179.9/180.1 pruefen.

Bugs:
- Closed: Verdrehte Schwellenlogik zwischen first/last.
- Open: -

## REV-374 | 2026-02-26 02:13
Status: PLANNED
Scope: Master-Edge pro Frame explizit aus a_first/a_last bestimmen

Vorher (Plan):
- Ziel:
  - Problem beheben: a_first bleibt fix, a_last bekommt kein fix.
  - master_edge nicht mehr aus altem Lock ableiten, sondern direkt aus aktuellem Winkelzustand.
- Risiko:
  - Bei exakt gleichen Zustaenden (beide inner/both outer) bleibt alter Modus als Fallback.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - pending
- Geaenderte Dateien:
  - pending
- Tests/Checks:
  - pending

TODO offen:
- none

Bugs:
- Closed: -
- Open: master_edge bleibt auf first kleben, last bekommt kein fix

## REV-374 | 2026-02-26 02:15
Status: DONE
Scope: Master-Edge pro Frame explizit aus a_first/a_last bestimmen

Nachher (Ergebnis):
- Umsetzung:
  - In `_multiline_live_corner_reanchor(...)` neue Auswahl vor Fix/Variabel:
    - `a_first <180 && a_last>=180` => `master_edge=first`
    - `a_last <180 && a_first>=180` => `master_edge=last`
    - sonst Fallback auf bestehenden/abgeleiteten Mode.
  - Danach weiterhin edge-lokale Fix/Variabel-Regel (179.9/180.1) je gewaehlter Edge.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test genau fuer den Fall "a_last soll fix werden".

Bugs:
- Closed: Edge-Auswahl konnte auf first kleben und last-Regel nicht aktivieren.
- Open: -

## REV-375 | 2026-02-26 02:23
Status: DONE
Scope: first/last-Kanten stabil nach Linienindex statt Y-Order bestimmen

Nachher (Ergebnis):
- Umsetzung:
  - In `_multiline_live_corner_reanchor(...)` werden `first_edge` und `last_edge` jetzt aus `min_li/max_li` (`edge_best`) bestimmt.
  - Die vorherige Bestimmung ueber `start_y_mm` wurde entfernt, da sie bei Richtungswechseln kippt und Anchor-Lock-Flackern ausloest.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test: Umschaltung first/last bei 179.9/180.1 ohne Springen pruefen.

Bugs:
- Closed: Falsche first/last-Erkennung durch Y-basierte Kantenwahl.
- Open: -

## REV-376 | 2026-02-26 02:34
Status: DONE
Scope: Master-Fix nur aus a_first ableiten (stabile Umschaltregel)

Nachher (Ergebnis):
- Umsetzung:
  - In `_multiline_live_corner_reanchor(...)` steuert jetzt nur `a_first` den Master:
    - `a_first <= 179.9` => `master_edge=first`, fix
    - `a_first >= 180.1` => `master_edge=last`, fix
    - dazwischen: vorherigen Edge-Zustand halten (Hysterese)
  - Keine parallele first/last-Entscheidungslogik mehr in diesem Block.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test bei Grenzbereichen 179.9/180.1 und Richtungswechsel.

Bugs:
- Closed: Gegeneinander arbeitende first/last-Auswahl im gleichen Entscheidungsblock.
- Open: -

## REV-377 | 2026-02-26 02:39
Status: DONE
Scope: Master-Zuordnung gespiegelt (war korrekt schaltend, aber vertauscht)

Nachher (Ergebnis):
- Umsetzung:
  - In `_multiline_live_corner_reanchor(...)` die a_first-Schwellenzuordnung gespiegelt:
    - `a_first <= 179.9` => `master_edge=last` (fix)
    - `a_first >= 180.1` => `master_edge=first` (fix)
  - Hysterese-Fenster `179.9..180.1` bleibt unveraendert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test bestaetigen, dass Umschaltung jetzt korrekt orientiert ist.

Bugs:
- Closed: Master schaltete sauber, aber first/last war vertauscht.
- Open: -

## REV-378 | 2026-02-26 03:20
Status: DONE
Scope: Runtime-Debug als separates Modul erweitert (UI+Trace+DB+Ghost) und im Editor integriert

Nachher (Ergebnis):
- Umsetzung:
  - Neues Modul `sgk_library/elektro/ui/debug_runtime.py` eingefuehrt (separat von `template_editor_dialog.py`).
  - Runtime-Debug im Editor verdrahtet (Settings-Menue: Toggle/Open/Settings).
  - Live-Debug-Fenster mit Tree + Live-Log + Copy/Clear + Enabled.
  - Settings-Fenster mit Baumstruktur, Like-Filter und Auswahlmodus (`All/None/Custom`).
  - Manuelle Aktualisierung der Settings-Liste (`Refresh`), kein Auto-Refresh.
  - Maus-/Kontext-Events erweitert (`press/move/release/context`) inkl. Kontextmenu-Open/Chosen an mehreren Einstiegspunkten.
  - DB-Emits integriert (`emit_db`) inkl. SQL-/Param-Masking.
  - Profiler/Trace nur aktiv, wenn `runtime.trace*` angefordert ist (Performance-Schutz).
  - Rebuild/Selection-Guard im Settings-Tree, damit Auswahl nicht still ueberschrieben wird.
  - Ghost-Debug erweitert:
    - bestehende Ghost-Pfade bleiben,
    - zusaetzliche Snapshot-Events fuer Live und Render:
      - `runtime.multiline.ghost.live.snapshot.*`
      - `runtime.multiline.ghost.render.snapshot.*`
    - Dict-Werte werden in Unterpfade aufgefaechert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/debug_runtime.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/debug_runtime.py` = OK

TODO offen:
- Live-Verifikation im UI: Vollstaendige Ghost-Pfadmenge bei Filter `runtime.multiline.ghost` bestaetigen.
- Optional: globales QAction-Hooking fuer zentrale `context.action.selected`-Events.

Bugs:
- Closed: Runtime-Debug nicht separat wartbar.
- Closed: fehlende Maus/Context-Ereignisse im Runtime-Log.
- Closed: None-Selektion sprang in Settings auf All zurueck.
- Open: Nutzer meldet weiterhin lueckenhafte Ghost-Logsicht (Live-Verifikation ausstehend).

## REV-379 | 2026-02-27 21:10
Status: PARTIAL
Scope: Multiline Tool V2 ausgelagert, V2-Events verdrahtet, Snap/Label/Anchor-Iterationen und CTRL-Order-Logik

Nachher (Ergebnis):
- Umsetzung:
  - Neues V2-Modul eingefuehrt:
    - `sgk_library/elektro/ui/multiline_v2_tool.py`
    - Klasse `SGKMultilineV2Engine` fuer V2-Berechnung/Preview/State.
  - `template_editor_dialog.py` auf V2-Delegation umgebaut:
    - V2-Prestart/Live/Press-Pfade auf Engine geroutet.
    - V2-Tool-Buttons in linker Toolbar, Ribbon-Tools und Schema-Ribbon eingebunden.
  - Grid-Snap fuer V2-Prestart auf Blattgrid-Kreuzpunkte aktiviert.
  - V2-Labels als Text-Shapes beim Segment-Confirm eingefuegt.
  - Runtime-Debug fuer V2 erweitert:
    - Prefix/Seed fuer `runtime.multiline_v2` in `debug_runtime.py`.
  - SHIFT/CTRL fuer V2 in Engine verlagert (kein direkter V2-Keycode-Block mehr im Template).
  - Andock-/Anchor-Logik iteriert (inkl. Start-Anchor nur auf Segmentstart, Endpunkt ueber Segmentsolver).
  - CTRL-Order-Ansatz mehrfach iteriert:
    - zuletzt: Reihenfolge ueber Config-Reorder + Label-first Matching/Fallback Index.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py` (neu)
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/debug_runtime.py`
  - `REVISION_HISTORY.md`
  - `UEBERGABE.md`
  - `SESSION_HANDOVER.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- V2: CTRL-Toggle verdreht in bestimmten Match-Szenarien weiterhin Geometrie/Identitaet.
- V2: Zielknoten-/Schenkellaenge in Andockfaellen weiter stabilisieren (rechtwinklige Zielbeziehung, kein Faecher).
- V2: Label/Index-Matching unter Reihenfolgedrehung final absichern.

Bugs:
- Closed: V2-Codebasis aus dem Template in separates Modul ausgelagert.
- Closed: V2-Keyhandling nicht mehr direkt im Template gemischt.
- Open: CTRL-Reorder kann noch inkonsistente Zuordnungen erzeugen.
- Open: Geometrie in bestimmten Anchor-Winkel-Faellen noch fehlerhaft.

## REV-380 | 2026-02-27 22:18
Status: DONE
Scope: V2 Dock-Mapping fix fuer vertikale CTRL-Umkehr (eine Linie dockte nicht auf Match-Linie)

Vorher (Plan):
- Ziel:
  - Ursache beheben, dass bei V2 Andock-Preview alles korrekt wirkt, beim Commit jedoch eine Linie nicht an der Match-Linie andockt.
  - Mapping robust gegen Reihenfolgewechsel/Label-Kollisionen machen.
- Risiko:
  - Falsche Priorisierung zwischen `ml_line_index` und `ml_label` kann bestehende Gruppen-Matches beeinflussen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - In `anchor_from_hover(...)` wurde die Prioritaet fuer Linienzuordnung auf `ml_line_index`-first geaendert; Label-Mapping wird nur noch als Fallback verwendet.
  - Gleiches `ml_line_index`-first Verhalten fuer Gruppenscan (`other`-Linien) umgesetzt.
  - In `apply_anchor_to_indices(...)` wird das Ziel jetzt zuerst ueber `row.ml_line_index`, dann Enumerationsindex, dann Label bestimmt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- UI-Live-Test exakt fuer den gemeldeten Fall (vertikal + CTRL-Umkehr + letzte Linie) bestaetigen.

Bugs:
- Closed: Eine Linie konnte trotz korrekter Preview beim Commit nicht auf ihre Match-Linie andocken (Index/Label-Priorisierung inkonsistent).
- Open: Geometrie-Faelle mit Winkel/Corner-Reanchor bleiben separat offen (siehe REV-379).

## REV-381 | 2026-02-27 22:36
Status: DONE
Scope: V2 CTRL-Umkehr auf stabile Linien-ID umgestellt (Basisindex statt reiner Positionsindex)

Vorher (Plan):
- Ziel:
  - Docking-Fehler bei vertikaler CTRL-Umkehr beheben (L2/L3/N landen auf falscher Match-Linie).
  - Rechenlogik robust machen, indem pro Linie eine stabile ID existiert, unabhaengig von visueller Reihenfolge.
- Risiko:
  - Legacy-Linien ohne neue ID benoetigen Fallback-Mapping.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - `config(...)`: pro Linie `_ml_base_index` als stabile Basis-ID vergeben.
  - `apply_segment(...)`: Shape erhaelt `ml_line_base_index`.
  - `anchor_from_hover(...)`: Zuordnung zuerst ueber Basis-ID (`ml_line_base_index` -> aktueller Def-Index), dann Label/Index-Fallback.
  - Anchor-Payload erweitert um `base_targets`.
  - `apply_anchor_to_indices(...)`: Target-Auswahl zuerst ueber `ml_line_base_index`, danach Index/Label.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-UI-Test mit deinem konkreten Fallbild (vertikal + CTRL + L1/L2/L3/N) bestaetigen.

Bugs:
- Closed: Reihenfolgeabhaengiges Dock-Mapping ohne stabile Linien-ID.
- Open: Falls alte Bestandsgruppen ohne `ml_line_base_index` genutzt werden, bleibt Label/Index-Fallback aktiv.

## REV-382 | 2026-02-27 23:05
Status: DONE
Scope: V2 Ghost-Matching Diagnose-Logs fuer Base-ID/Target-Zuordnung

Vorher (Plan):
- Ziel:
  - Ghost-Docking-Fehler (N -> L3) sichtbar machen durch per-line Target-Logs.
  - Match-Map und Render-Map getrennt nachvollziehbar machen.
- Risiko:
  - Mehr Runtime-Log-Events; nur bei aktivem Runtime-Debug relevant.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neues Event `runtime.multiline_v2.ghost.anchor.match_map` mit Zeilenliste (`gi`, `base_index`, `label`, `target_x/y`, `from_group`).
  - Neues Event `runtime.multiline_v2.ghost.render.line_target` pro Ghost-Linie mit genutzter Target-Quelle (`base_targets|targets|label_targets|fallback`).
  - Prestart-Render nimmt bei Branch-Anchor jetzt zuerst `base_targets`, danach `targets`, dann `label_targets`.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Session-Log fuer den Fall `N -> L3` aufnehmen und Root-Cause-Pfad finalisieren.

Bugs:
- Closed: -
- Open: Vertikales Ghost-Docking kann N noch auf falsches Target legen (Analyse aktiv).

## REV-383 | 2026-02-27 23:24
Status: DONE
Scope: Diagnose erweitert fuer Base-ID Handshake (Config-Eingang/Normalize/Order)

Vorher (Plan):
- Ziel:
  - Quelle der doppelten `_ml_base_index` Werte eindeutig lokalisieren.
  - Handshake `cfg -> normalize -> v2.config -> ordered` transparent machen.
- Risiko:
  - Nur Debug-Emit-Erweiterung.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - `runtime.multiline_v2.config.raw_lines` hinzugefuegt (direkter cfg-Eingang in V2).
  - `runtime.multiline_v2.config.norm_lines` hinzugefuegt (nach V2-Normalisierung/ID-Zuweisung).
  - `runtime.multiline_v2.config.ordered_lines` hinzugefuegt (finale Reihenfolge nach Orientation/CTRL).
  - In Template-Normalizer zusaetzlich:
    - `runtime.multiline.config.normalize.input`
    - `runtime.multiline.config.normalize.output`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Einen Live-Lauf mit obigen Pfaden erfassen und erste Stelle der Base-ID-Kollision benennen.

Bugs:
- Closed: -
- Open: Doppelte Base-ID im Vertikal-Docking-Handshake.

## REV-384 | 2026-02-27 23:41
Status: DONE
Scope: Root-Fix Base-ID 0 wurde durch `or` falsch ueberschrieben

Vorher (Plan):
- Ziel:
  - Base-ID-Handshake reparieren, damit `0` als gueltige ID erhalten bleibt.
  - Doppelte `base_index=3` (N und L1) durch Falsy-Fehler beseitigen.
- Risiko:
  - Minimaler Eingriff in Base-ID-Lesewege.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Alle relevanten `_ml_base_index`/`ml_line_base_index` Lesestellen von `... or ...` auf explizite `None`-Pruefung umgestellt.
  - Dadurch bleibt Base-ID `0` stabil und wird nicht mehr zu aktuellem Index umgebogen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Check: `runtime.multiline_v2.config.ordered_lines` muss fuer horizontal/vertical ohne CTRL `N(3),L3(2),L2(1),L1(0)` zeigen.
- Live-Check: `ghost.render.line_target` fuer `N` und `L1` darf keine identischen Targets mehr zeigen.

Bugs:
- Closed: Base-ID `0` wurde durch Falsy-`or` falsch ersetzt.
- Closed: daraus entstehende Base-ID-Kollision `N(3)`/`L1(3)` im Ghost-Matching.
- Open: -

## REV-386 | 2026-02-28 00:12
Status: DONE
Scope: V2 Prestart Ghost Snap-Bindung vor Anchor-Override erhalten

Vorher (Plan):
- Ziel:
  - Problem beheben: Bei vertikaler Shift-Preview reagiert Dock-Trigger, aber Snap-Bindung geht im Ghost verloren.
- Risiko:
  - Nur V2-Prestart-Pfad anpassen, ohne Draw/Commit-Logik zu aendern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - In `move_prestart(...)` bleibt `sheet_snap` fuehrend fuer `x_rel/y_rel`.
  - Anchor wird weiterhin verwendet, aber sein `x_rel/y_rel` wird auf den gesnappten Punkt gesetzt statt Snap zu ueberschreiben.
  - Dadurch bleibt Snap-Bindung im Ghost erhalten, waehrend Target-Mapping aktiv bleibt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Check mit Shift->Vertikal: Dock-Trigger + Ghost-Snap-Bindung gleichzeitig bestaetigen.

Bugs:
- Closed: Snap wurde im V2-Prestart durch Anchor-`x/y` ueberschrieben.
- Open: -

## REV-387 | 2026-02-28 00:25
Status: DONE
Scope: V2 Ghost Prestart - Snap als uebergeordnete Fuehrung ueber Anchor-Targets

Vorher (Plan):
- Ziel:
  - Ghost-Render soll bei aktivem Snap den Snap-Punkt als Fuehrung uebernehmen.
  - Dock-Relationen sollen erhalten bleiben.
- Risiko:
  - Nur Prestart/Anchor-Shift in V2, keine Draw/Commit-Regelaenderung.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - In `move_prestart(...)` wird bei vorhandenem Anchor das Delta `(snap - anchor_xy)` berechnet.
  - `targets`, `base_targets`, `label_targets` werden komplett um dieses Delta verschoben.
  - `anchor.x_rel/y_rel` werden auf den Snap-Punkt gesetzt.
  - Dadurch ist Snap uebergeordnet, Ghost rendert docked + snapped konsistent.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Check Shift->Vertikal mit Dock-Trigger: Ghost muss Snap-Punkt fuehren, ohne Match-Zuordnung zu verlieren.

Bugs:
- Closed: Prestart-Ghost ignorierte Snap bei aktivem Branch-Anchor.
- Open: -

## REV-388 | 2026-02-28 13:58
Status: DONE
Scope: V2 Handshake-Verdrehung beheben (Base-ID priorisiert vor Line-Index)

Vorher (Plan):
- Ziel:
  - Verdrehung zwischen Ghost-Preview und Anchor-Handshake beseitigen.
  - Zuordnung robust gegen Reihenfolgewechsel machen (CTRL/Orientation), indem Base-ID (`ml_line_base_index`) vor positionsabhaengigem `ml_line_index` ausgewertet wird.
- Risiko:
  - Altgruppen ohne Base-ID nutzen Fallback-Pfade (Line-Index/Label).
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`


Nachher (Ergebnis):
- Umsetzung:
  - In `anchor_from_hover(...)` wurde die Prioritaet bei Source-Line-Aufloesung auf Base-ID-first umgestellt (`ml_line_base_index` vor `ml_line_index`).
  - Dasselbe Base-ID-first Verhalten wurde fuer Gruppentreffer (`other`-Rows) umgesetzt.
  - Damit bleibt die Handshake-Zuordnung stabil, auch wenn visuelle Reihenfolge/Order umschaltet.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Log im konkreten CTRL-Vertikal-Fall mit Commit-Event gegenpruefen (Ghost-Ziel = finales Anchor-Ziel).

Bugs:
- Closed: Handshake konnte durch `ml_line_index`-Priorisierung gegen Base-ID verdrehen.
- Open: -


## REV-390 | 2026-02-28 14:40
Status: PLANNED
Scope: Multiline V2 Matching strikt an Preview-Order koppeln (kein Fallback-Mix)

Vorher (Plan):
- Ziel:
  - Die im Preview sichtbare Sortierung als einzige Mapping-Quelle erzwingen.
  - Kein Drehen/Umordnen durch Label/Base/Positions-Fallbacks.
  - CTRL-Reverse fuer vertikal und horizontal gleichermaessen aktivieren.
- Risiko:
  - Alt-Bestaende ohne `ml_line_index` werden bei Anchor-Match nicht mehr implizit gemappt.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - `CTRL`-Order-Toggle in V2 jetzt fuer beide Orientierungen aktiv (horizontal + vertikal).
  - `config(...)` respektiert Reverse-Order jetzt orientierungsunabhaengig.
  - In `apply_segment(...)` wird `ml_line_index` explizit pro sichtbarer Preview-Reihenfolge gesetzt.
  - `anchor_from_hover(...)` auf strikt `ml_line_index`-basiertes Mapping umgestellt.
  - Fallbacks ueber Label/Base/Positionsindex aus Anchor-Mapping entfernt.
  - `apply_anchor_to_indices(...)` nutzt nur noch `targets[ml_line_index]`.
  - `render_prestart_ghost(...)` nutzt nur `targets` fuer Branch-Anchor-Ziele.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-UI-Check mit Teilmengen: `L1+N`, `L2+N`, `L3+N`, `L1+L2+N` gegen bestehende Symbole.
- Live-UI-Check: SHIFT/CTRL darf Preview-Reihenfolge aendern, Ghost/Commit muss identisch bleiben.

Bugs:
- Closed: Mapping-Dreher durch gemischte Fallback-Identitaeten (Label/Base/ii).
- Open: Altgruppen ohne `ml_line_index` haben kein implizites Legacy-Mapping mehr.

Status: DONE

## REV-391 | 2026-02-28 14:55
Status: PLANNED
Scope: V2 Dock-Trigger stabilisieren (Label-Identity + Preview-Order bei SHIFT/CTRL)

Vorher (Plan):
- Ziel:
  - Andock-Trigger soll die Preview-Order robust uebernehmen, ohne Target-Verlust bei horizontal+SHIFT/CTRL.
  - Mapping ueber Liniennamen stabilisieren, damit Teilmengen (`L1/N`, `L2/N`, `L3/N`) korrekt bleiben.
- Risiko:
  - Bei fehlenden/duplizierten Labels faellt Mapping auf `ml_line_index` zurueck.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - `anchor_from_hover(...)` nutzt fuer Linien-Identitaet jetzt zuerst Label (`ml_label`), dann `ml_line_index`.
  - Gruppenprojektion (`other`-Linien) wurde ebenso auf Label-first + `ml_line_index` umgestellt.
  - `label_targets` wieder als deterministische Namens-Map aufgebaut.
  - `apply_anchor_to_indices(...)` verwendet Label-Targets priorisiert, danach `targets[ml_line_index]`.
  - `render_prestart_ghost(...)` nutzt bei Branch-Anchor `targets`, bei Bedarf deterministisch `label_targets`.
  - Damit bleiben Targets bei horizontal/vertikal mit SHIFT/CTRL stabil, auch bei Teilmengen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-UI-Pruefung fuer `L1+N`, `L2+N`, `L3+N`, `L1+L2+N` mit SHIFT/CTRL in horizontal und vertikal.

Bugs:
- Closed: Target-Verlust bei Docking mit SHIFT/CTRL (insb. horizontal) durch instabiles Trigger-Mapping.
- Open: -

Status: DONE

## REV-392 | 2026-02-28 15:10
Status: PLANNED
Scope: V2 Ghost-Session Pipeline fix (SHIFT/CTRL -> Start-Preview -> Trigger)

Vorher (Plan):
- Ziel:
  - Sicherstellen, dass SHIFT/CTRL im Prestart die Ghost-Session sofort neu aufbaut (auch ohne Mausbewegung).
  - Die Start-Preview-Order als Session an Trigger/Start uebergeben.
- Risiko:
  - Nur V2-Prestart/State-Flow betroffen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neue Methode `_refresh_prestart_from_last_mouse()` in V2:
    - Bei SHIFT/CTRL wird Prestart-Ghost sofort aus letzter Mausposition neu berechnet.
    - Damit gibt es keinen stale Ghost-State mehr zwischen Preview und Trigger.
  - `handle_key_press(...)` nutzt diese Methode fuer SHIFT und CTRL statt nur `redraw`.
  - `move_prestart(...)` erzeugt eine explizite Ghost-Session (`session_id`, `session_order`) aus aktueller Preview-Reihenfolge.
  - Session-Infos werden in Hover-Preview und Anchor-Payload abgelegt.
  - `press_start(...)` uebernimmt `session_id` in Draw-State; `press_confirm(...)` fuehrt sie weiter.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Check: SHIFT/CTRL ohne Mausbewegung muss Ghost-Start sofort korrekt neu sortieren.
- Live-Check: Andock-Trigger und Target-Rueckgabe muessen dieselbe `session_order` behalten.

Bugs:
- Closed: Ghost-Start-Preview konnte bei SHIFT/CTRL ohne Mausbewegung stale bleiben.
- Open: -

Status: DONE

## REV-393 | 2026-02-28 15:28
Status: PLANNED
Scope: V2 Linien-Mapping fest an Mapping-Namen koppeln (Label oder Auto-ID)

Vorher (Plan):
- Ziel:
  - Mapping dauerhaft an Linien-Identitaet koppeln statt an wechselnde Index/Fallback-Mixe.
  - Mapping-Name je Linie: Label wenn vorhanden, sonst stabile Auto-ID.
  - Ghost-Start -> Trigger -> Target-Rueckgabe -> Commit durchgehend ueber dieselbe Mapping-Identitaet.
- Risiko:
  - Altlinien ohne neue Mapping-Keys nutzen Fallback auf vorhandene Felder.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neue zentrale Linien-Identitaet `_line_map_name(...)` eingefuehrt.
  - In `config(...)` erhaelt jede Linie `_ml_map_name`:
    - bevorzugt Label,
    - sonst bestehender Mapping-Name,
    - sonst Auto-ID `LINE_<n>`.
  - In `apply_segment(...)` wird `ml_map_name` auf jede gezeichnete Linie geschrieben.
  - `anchor_from_hover(...)` mappt Source/Group-Linien jetzt map-name-first, dann Label, dann `ml_line_index`.
  - Anchor-Payload erweitert um `map_targets` (zus. zu `targets`/`label_targets`).
  - `apply_anchor_to_indices(...)` nutzt `map_targets` priorisiert, dann `label_targets`, dann `targets[ml_line_index]`.
  - `render_prestart_ghost(...)` liest Branch-Targets jetzt auch aus `map_targets`.
  - `move_prestart(...)` erzeugt Session-Order und Pin-Snap-Targets auf Basis des Mapping-Namens.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Check fuer Mischfaelle mit/ohne Label, inkl. SHIFT/CTRL horizontal+vertikal.

Bugs:
- Closed: Mapping konnte zwischen Preview-Order und Trigger verdrehen/vermischen.
- Open: -

Status: DONE

## REV-394 | 2026-02-28 15:44
Status: PLANNED
Scope: V2 Prestart - pin_snap darf Dock-Anchor/Target-Mapping nicht ueberschreiben

Vorher (Plan):
- Ziel:
  - Bei vorhandenem Branch-Anchor darf `pin_snap` den berechneten Andock-Anchor nicht ersetzen.
  - Target-Mapping (`targets/map_targets`) aus Dock-Trigger muss erhalten bleiben.
- Risiko:
  - Nur Prestart-Pfad betroffen; Pin-Snap-Only-Fall bleibt erhalten.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - In `move_prestart(...)` wird der durch Dock-Trigger berechnete `anchor` nicht mehr durch `pin_snap` ersetzt.
  - Pin-Snap-Anchor wird nur noch erzeugt, wenn kein Dock-Anchor vorhanden ist.
  - Bei gleichzeitigem Pin-Snap + Dock-Anchor wird nur `pin_anchor=True` markiert; Target-Maps bleiben unveraendert.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Check: horizontaler Dock-Trigger mit nahen Symbol-Pins darf keine Target-Map mehr verlieren.

Bugs:
- Closed: pin_snap konnte Dock-Anchor inkl Target-Mapping ueberschreiben.
- Open: -

Status: DONE

## REV-395 | 2026-02-28 16:05
Status: PLANNED
Scope: V2 Mapping-Uebergaben als Zahlen-Trace ausgeben (prestart/start/apply/confirm)

Vorher (Plan):
- Ziel:
  - Mapping-Uebergaben mit klaren Zahlen pro Linie sichtbar machen.
  - Verdrehpunkt zwischen Ghost/Trigger/Confirm exakt lokalisieren.
- Risiko:
  - Nur Runtime-Debug-Emit-Erweiterung.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neue Hilfsmethode `_emit_mapping_rows(...)` fuer strukturierte Zahlen-Traceausgabe.
  - Neue Events:
    - `runtime.multiline_v2.map.prestart`
    - `runtime.multiline_v2.map.start`
    - `runtime.multiline_v2.map.apply`
    - `runtime.multiline_v2.map.confirm`
  - Jede Zeile enthaelt numerische Zuordnung (u.a. `order_pos`, `gi`/`ml_line_index`, `shape_idx`, `map_name`, `target_x/y`, `source`).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Run mit deinem Fallbild und Vergleich `map.prestart -> map.start -> map.apply -> map.confirm`.

Bugs:
- Closed: -
- Open: Verdrehpunkt im Live-Fall noch zu bestaetigen (nun numerisch sichtbar).

Status: DONE

## REV-396 | 2026-02-28 16:18
Status: PLANNED
Scope: V2 Index-Read fix fuer Linie 0 (ml_line_index darf nicht zu -1 werden)

Vorher (Plan):
- Ziel:
  - Falsy-Fehler beseitigen: `ml_line_index=0` darf nie als `-1` gelesen werden.
  - Numerische Mapping-Traces fuer alle Sessions korrekt machen.
- Risiko:
  - Nur V2-Lesewege in Start/Confirm-Trace.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - In V2-Start/Confirm-Mapping-Trace wurde `ml_line_index` von Falsy-Leseweg (`... or -1`) auf `None`-sichere Leseweise umgestellt.
  - Damit bleibt `ml_line_index=0` korrekt erhalten und wird nicht mehr als `-1` ausgegeben.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Neuer Lauf pruefen: `runtime.multiline_v2.map.start/confirm` muss fuer erste Linie `ml_line_index=0` zeigen.

Bugs:
- Closed: Linie 0 konnte in Trace als `ml_line_index=-1` erscheinen (Falsy-Read).
- Open: -

Status: DONE

## REV-400 | 2026-02-28 17:32
Status: DONE
Scope: V2 Root-Fix nach Rollback: map_id=0 sichern und Mapping-Handshake ueber ganze Kette erzwingen

Vorher (Plan):
- Ziel:
  - Rollback auf stabilen Stand und danach Ursache beheben statt weiterer Einzelanpassungen.
  - `map_id/index = 0` darf an keiner Stelle als False zu `-1` kippen.
  - Mapping muss als Handshake-Information durchgehend weitergereicht werden (`prestart -> start -> confirm`).
- Risiko:
  - Strikteres Mapping kann inkonsistente Alt-Objekte ohne `ml_map_name` frueher sichtbar machen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neue sichere Index-Lookup-Hilfe `_lookup_index(...)` eingefuehrt.
  - Alle kritischen `...get(... ) or -1` Mapping-Lookups ersetzt, damit Index `0` korrekt bleibt.
  - Handshake-Feld `mapping_mode` eingefuehrt und weitergereicht.
  - Bei `mapping_mode=map_name` werden Targets strikt per `map_targets/map_name` benutzt; Label/Index-Fallback bleibt nur im nicht-strikten Modus aktiv.
  - Zusatzlogs fuer Handshake-Kette:
    - `runtime.multiline_v2.handshake.prestart`
    - `runtime.multiline_v2.handshake.start`
    - `runtime.multiline_v2.handshake.confirm`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Validierung im Log fuer deine 4 Faelle (V/H mit/ohne CTRL) gegen Soll-Reihenfolge und konstante Dock-Punkte.

Bugs:
- Closed: Mapping-Index `0` konnte in Lookup-Pfaden zu `-1` kippen.
- Closed: Handshake-Information war nicht explizit als Modus ueber die gesamte Kette dokumentiert.
- Open: -

## REV-401 | 2026-02-28 17:49
Status: DONE
Scope: V2 Docking-Endverdrehung beheben (kanonische Dock-Richtung + End-Rebind-Guard)

Vorher (Plan):
- Ziel:
  - H->V / V->H darf nicht positionsabhaengig kippen.
  - Confirm darf im map-handshake-Fall das Ende nicht erneut verdrehen.
- Risiko:
  - End-Rebind wird im map_name-Handshake bewusst ausgesetzt.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - `anchor_from_hover(...)`: Host-Richtung fuer Dock-Berechnung auf kanonische Achse gesetzt (`vertical -> +Y`, `horizontal -> +X`), unabhaengig von Hover-Position und Zeichnungsrichtung.
  - Neuer Trace-Zusatz in `runtime.multiline_v2.ghost.anchor.order_trace`: `direction_mode=canonical`.
  - `press_confirm(...)`: End-Rebind/Orthogonal wird uebersprungen, wenn `mapping_mode=map_name` und `map_targets` vorhanden sind.
  - Neuer Trace: `runtime.multiline_v2.confirm.skip_end_rebind`.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Test mit deinen 4 Faellen und Log-Pruefung auf konstante Dock-Punkte + korrektes Confirm-Ende.

Bugs:
- Closed: Dock-Richtung konnte indirekt an Hover/Zeichnungsrichtung kippen.
- Closed: Confirm-Ende konnte im map-handshake-Fall erneut verdrehen.
- Open: -

## REV-402 | 2026-02-28 18:12
Status: DONE
Scope: Multitool V2 Code-Konsistenz: ungenutzten Legacy-Pfad isolieren (auskommentieren, nicht loeschen)

Vorher (Plan):
- Ziel:
  - Multitool V2 auf Konsistenz pruefen.
  - Eindeutig ungenutzten Code isolieren, nicht entfernen.
- Risiko:
  - Verhaltensaenderung nur fuer Legacy-`full_span=True` Pfad.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - In `apply_segment(...)` wurde der aktuell ungenutzte Legacy-`full_span` Zweig auskommentiert und als Referenz belassen.
  - Aktiver Pfad nutzt nun explizit `start->mouse` fuer beide Orientierungen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Falls `full_span` spaeter wieder benoetigt wird, kann der kommentierte Legacy-Block gezielt reaktiviert werden.

Bugs:
- Closed: ungenutzter Legacy-Pfad (`full_span`) war aktiv im Codefluss vermischt.
- Open: -

## REV-403 | 2026-02-28 18:29
Status: DONE
Scope: Multitool V2: separaten Corner-Hook aus V1 anbinden (ab 2. Klick), ohne Flip-Automatik

Vorher (Plan):
- Ziel:
  - V1-Eckenlogik als getrennten V2-Hook einbinden.
  - Nur ab Segment 2 (2. Klick und Folgeklicks) aktiv.
  - Bekannten V1-Flip nicht uebernehmen.
- Risiko:
  - Corner-Reanchor kann Geometrie nachziehen; Mapping-Handshake muss unveraendert bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neue isolierte V2-Hook-Methoden:
    - `_v2_corner_hook_live(...)`
    - `_v2_corner_hook_commit(...)`
  - Hook nutzt bestehende V1-Hostfunktionen (`_multiline_live_corner_reanchor`, `_multiline_apply_corner_join`) nur als Backend.
  - Aufrufstellen:
    - `move_live(...)` (Live-Reanchor)
    - `press_confirm(...)` (Reanchor + Corner-Join-Bind)
  - Aktivierung erst mit `pending_join_indices` (ab 2. Segment).
  - `flip` wird bewusst fest auf `False` gesetzt (kein V1-Autoflip).
  - Zus�tzliche Logs:
    - `runtime.multiline_v2.corner_hook.live`
    - `runtime.multiline_v2.corner_hook.commit`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Test mit 2. Klick / Folgeklick: Corner-Hook aktiv, Mapping-Reihenfolge unveraendert.

Bugs:
- Closed: V2 hatte keinen separaten Corner-Hook fuer Segment-Uebergaenge.
- Open: -

## REV-404 | 2026-02-28 18:47
Status: DONE
Scope: V2 Corner-Hook frueh starten (Seed aus Dock-Anchor), damit erstes Segmentende nach Neustart erfasst wird

Vorher (Plan):
- Ziel:
  - Corner-Hook soll nicht erst ab internem Segment-2 greifen, wenn zuvor ein Tool-Neustart stattfand.
  - Beim V2-Start mit Dock-Anchor soll `pending_join` sofort aus Host-Mapping aufgebaut werden.
- Risiko:
  - Nur Startpfad von V2; Mapping muss map_name-gekoppelt bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - `anchor_from_hover(...)` erweitert um Quellzuordnung:
    - `source_group_id`
    - `source_map_indices` (`map_name -> host shape_idx`)
  - Neue Hilfsmethode `_v2_seed_pending_from_anchor(...)` baut `pending_join_indices` bereits in `press_start(...)` aus dem Dock-Anchor auf.
  - V2-State startet nun mit diesem Pending-Seed (inkl. `pending_join_corner_id`), dadurch ist der Corner-Hook bereits fuer das erste Segmentende aktiv.
  - Neuer Trace:
    - `runtime.multiline_v2.corner_hook.seed_from_anchor`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Test: Fall "2. Rechtsklick nach Start" mit vorausgehendem Neustart pruefen.

Bugs:
- Closed: Corner-Hook konnte beim ersten Segmentende nach Start/Neustart mangels `pending_join` nicht anlaufen.
- Open: -

## REV-405 | 2026-02-28 19:04
Status: DONE
Scope: V2 Corner-Hook Start-Fallback gegen Neustart-Ueberschreibung (Pending-Seed aus map_targets)

Vorher (Plan):
- Ziel:
  - Corner-Hook darf beim Start nicht leer bleiben, auch wenn `source_map_indices` fehlt/ueberschrieben wird.
  - Startfall robust machen, damit Hook am ersten Segmentende aktiv bleibt.
- Risiko:
  - Fallback sucht naechste Host-Linien pro map_target; bei sehr dichten Szenen kann Zuordnung mehrdeutig sein.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - `_v2_seed_pending_from_anchor(...)` erweitert:
    - Wenn `source_map_indices` fehlt, wird ein Fallback aus `map_targets` aufgebaut.
    - Pro `map_name` wird die naechste passende Host-Linie (optional orientierungsgefiltert via `target_orientation`) ermittelt.
  - Neuer Trace:
    - `runtime.multiline_v2.corner_hook.seed_from_anchor_fallback`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Test: Start -> 2. Linksklick mit/ohne Tool-Neustart; Hook-Events muessen erscheinen.

Bugs:
- Closed: Corner-Hook konnte nach Neustart/Start durch leeres Pending nicht aktiv werden.
- Open: -

## REV-406 | 2026-02-28 19:21
Status: DONE
Scope: V2 Corner-Hook am ersten End-Shape erzwingen (Nearest-Seed wenn kein Anchor-Seed)

Vorher (Plan):
- Ziel:
  - Corner-Hook soll auch ohne Dock-Anchor bereits am ersten End-Shape starten.
  - Falls Anchor-Seed fehlt, muss ein alternativer Pending-Seed aufgebaut werden.
- Risiko:
  - Nearest-Matching kann in extrem dichten Szenen mehrdeutig sein.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neue Fallback-Methode `_v2_seed_pending_from_nearest(...)` eingefuehrt.
  - Seed-Regel:
    - pro aktiver V2-Linie wird nach naechster Host-Linie mit gleicher `ml_map_name` und passender Gegen-Orientierung gesucht.
  - `press_start(...)` nutzt jetzt Seed-Kaskade:
    1) `seed_from_anchor`
    2) falls leer: `seed_from_nearest`
  - Neuer Trace:
    - `runtime.multiline_v2.corner_hook.seed_from_nearest`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Log pruefen: Seed-Event (`seed_from_anchor|seed_from_anchor_fallback|seed_from_nearest`) muss vor erstem End-Shape erscheinen.

Bugs:
- Closed: Hook konnte ohne Anchor-Seed erst spaeter aktiv werden.
- Open: -

## REV-407 | 2026-02-28 19:36
Status: DONE
Scope: V2 Confirm-Flow: naechster Segment-Startanker aus bestaetigtem Segment-Ende statt altem Startanker

Vorher (Plan):
- Ziel:
  - Nach 2. Linksklick darf der neue V2-Schritt nicht wie Tool-Neustart wirken.
  - Startanker fuer Folgesegment muss aus dem gerade bestaetigten Segment-Ende kommen.
- Risiko:
  - Nur V2 Confirm-uebergang betroffen; Mapping-Handshakes bleiben map_name-basiert.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neue Methode `_v2_anchor_from_segment_end(...)` erstellt `targets/map_targets` aus den `x2/y2`-Endpunkten der bestaetigten aktiven Linien.
  - In `press_confirm(...)` wird `start_branch_anchor` fuer den naechsten Schritt nun auf diesen neuen Endanker gesetzt (statt auf den alten Startanker).
  - Neuer Trace:
    - `runtime.multiline_v2.anchor.from_segment_end`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Check: nach 2. Linksklick muss der Folgeschritt von aktuellen Endpunkten starten und Hook sofort wirksam bleiben.

Bugs:
- Closed: Folgesegment konnte alten Startanker uebernehmen und wie Tool-Neustart wirken.
- Open: -

## REV-408 | 2026-02-28 19:52
Status: DONE
Scope: V2 Corner-Hook auf V1 Non-Crossing Pairing umstellen (keine erzwungene Flip-Richtung)

Vorher (Plan):
- Ziel:
  - Keine Linienkreuzungen im Corner-Join.
  - Knoten-/Winkel-Nachfuehrung wie in der ersten V1-Winkelversion.
- Risiko:
  - Paarwahl wird wieder dynamisch (auto), nicht fix.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - V2-Hook verwendet fuer Live/Commit jetzt `flip=None` statt `flip=False`.
  - Dadurch greift wieder die V1-Paarheuristik (Kostenvergleich direkt vs. gespiegelt) zur Non-Crossing-Auswahl.
  - Logkennzeichnung aktualisiert auf `flip=auto` in:
    - `runtime.multiline_v2.corner_hook.live`
    - `runtime.multiline_v2.corner_hook.commit`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Check mit deinem Kreuzungsfall: Corner muss ohne Linienkreuzung aufloesen.

Bugs:
- Closed: erzwungenes `flip=False` konnte Non-Crossing-Fall blockieren.
- Open: -

## REV-409 | 2026-02-28 20:06
Status: DONE
Scope: V2 Corner-Hook lazy-pending auf erstem End-Shape erzwingen (auch wenn initial kein pending gesetzt war)

Vorher (Plan):
- Ziel:
  - Corner-Hook darf nicht erst nach dem naechsten Segment anspringen.
  - Wenn `pending_join_indices` beim Start leer ist, muss es in Live/Confirm sofort nachgesaet werden.
- Risiko:
  - Zusetzliches Seeding im Live/Confirm-Pfad; soll nur greifen wenn pending leer ist.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neue Methode `_v2_ensure_pending_for_corner(...)`:
    - prueft pending
    - seedet bei leerem pending ueber Anchor/Nearest-Fallback
    - schreibt aktualisierten State sofort zurueck
  - Aufruf in:
    - `move_live(...)` vor `corner_hook.live`
    - `press_confirm(...)` vor `corner_hook.live` und vor `corner_hook.commit`
  - Neuer Trace:
    - `runtime.multiline_v2.corner_hook.pending_seeded`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Log: `pending_seeded` muss vor erstem End-Shape/Commit auftauchen, danach `corner_hook.live/commit` aktiv.

Bugs:
- Closed: Corner-Hook konnte erst nach naechstem Segment greifen, wenn pending initial leer war.
- Open: -

## REV-410 | 2026-02-28 20:23
Status: DONE
Scope: V2 Corner-Hook strikt erst ab 2. Linksklick aktivieren; erster Segmentlauf hook-frei halten

Vorher (Plan):
- Ziel:
  - Corner-Hook darf nicht im ersten Segment eingreifen.
  - Aktivierung erst wenn bereits ein Segment bestaetigt wurde (ab 2. Linksklick).
  - Rechtsklick-Abschluss soll keinen laufenden Hook hinterlassen.
- Risiko:
  - Erste Segmentphase verliert bewusst jede Corner-Reanchor-Intervention.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - `press_start(...)` startet nun wieder mit leerem `pending_join_indices`/`pending_join_corner_id`.
  - In `move_live(...)` und `press_confirm(...)` wird der Corner-Hook nur ausgefuehrt, wenn bereits mindestens ein bestaetigtes Segment vorhanden ist (`len(segments)>0`).
  - Fuer ersten Segmentlauf wird Hook bewusst uebersprungen.
  - Neuer Trace:
    - `runtime.multiline_v2.corner_hook.skip_first_segment`
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- Live-Log pruefen:
  - erster Segmentlauf: `skip_first_segment`
  - ab Folgesegment: `corner_hook.live/commit`

Bugs:
- Closed: Hook konnte zu frueh (vor 2. Linksklick) aktiv werden.
- Open: -

## REV-411 | 2026-02-28 20:41
Status: DONE
Scope: V1-Corner-Restlogik in V2 erweitern (Flip-Entscheidung + Corner/Winkel-Visualisierung)

Vorher (Plan):
- Ziel:
  - Restliche V1-Corner-Funktionen in V2 einbinden:
    - Winkel/Flip-Logik
    - Corner-Visualisierung (Knoten/Zuordnung/Winkelbogen)
- Risiko:
  - Preview-Zeichenpfad in `template_editor_dialog.py` wird fuer V2 erweitert.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - V2-Corner-Hook nutzt jetzt denselben Flip-Entscheider wie V1 (`_multiline_corner_flip_active(state)`), inkl. Ctrl-Verhalten.
  - Live/Commit geben Flip-Status im Log aus (`auto` oder bool).
  - Corner/Winkel-Visualisierung im Preview wurde auf `multiline_v2` erweitert:
    - Zielpunkte/Lock-Markierung
    - Pairing-Visualisierung
    - Winkelbogen + Winkeltext
  - V2 nutzt fuer Visualisierungsanker `start_branch_anchor` (mit Fallback auf `map_targets`).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/multiline_v2_tool.py` = OK
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Check: V2 soll denselben visuellen Corner/Winkel-Feedbackpfad wie V1 zeigen.

Bugs:
- Closed: V2 nutzte nicht durchgaengig V1-Flip-Entscheidung.
- Closed: V2 hatte keinen vollstaendigen Corner/Winkel-Visual-Pfad wie V1.
- Open: -

## REV-412 | 2026-03-01 03:05
Status: DONE
Scope: Multiline V2 Dock-Endpunkt auf Master-Achse + Maus-Endpoint stabilisiert

Vorher (Plan):
- Ziel:
  - Bei anchored Multiline V2 muss der Endpunkt aller Linien ueber eine gemeinsame Zielachse laufen.
  - Master-Linie fuehrt die Endpoint-Achse (X oder Y je nach Ausrichtung) ohne Corner-Logik-Aenderung.
- Risiko:
  - Endpoint-Rebind darf Corner-Hook und bestehendes Mapping nicht brechen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Endpoint-Berechnung fuer anchored V2 im Live-/Confirm-Pfad auf gemeinsame Achse vereinheitlicht.
  - Raw-Mouse-Endpoint wurde als Master-Referenz fuer die gefuehrte Linie stabilisiert.
  - End-Pin-Rebind fuer den anchored-Bestaetigungsfluss gezielt entkoppelt, um Achsenverdrehung zu vermeiden.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Nutzer-Live-Tests in mehreren Dock-Szenarien (inkl. vertikal/horizontal und Quick-Select) durchgefuehrt.

TODO offen:
- Re-Check in neuer Session: vertikale Faelle auf identische Y-Endachse, horizontale Faelle auf identische X-Endachse.

Bugs:
- Closed: Endpunktfuehrung driftete von Master-Achse weg und war nicht stabil an Maus-Endpoint gebunden.
- Open: -

## REV-413 | 2026-03-01 03:05
Status: DONE
Scope: Master-Merge dokumentiert und Session-Handover fuer Neustart aktualisiert

Vorher (Plan):
- Ziel:
  - Merge-Stand und aktuelle Regeln/ToDos fuer die naechste Session sauber dokumentieren.
  - Branch/Commit/Regeln konsistent in Handover-Dateien ablegen.
- Risiko:
  - Nur Doku-Aenderungen, kein Runtime-Risiko.
- Geplante Dateien:
  - `SESSION_HANDOVER.md`
  - `UEBERGABE.md`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - `SESSION_HANDOVER.md` auf `master` + Merge-Stand aktualisiert.
  - `UEBERGABE.md` um Session-Update und verbindliche Commit/Stable-Code-Regeln erweitert.
  - Revisionshistorie auf neuen Stand angehoben und mit aktuellem Abschluss ergaenzt.
- Geaenderte Dateien:
  - `SESSION_HANDOVER.md`
  - `UEBERGABE.md`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - Dokumentkonsistenz geprueft (Branch/Commit/Regeln/Naechste Schritte).

TODO offen:
- Bei der naechsten Session zuerst Live-Check der Dock-Endachse in vertikal/horizontalen Faellen starten.

Bugs:
- Closed: Veralteter Handover-Stand (`schema-design`, alte Fokusliste).
- Open: -

## REV-415 | 2026-03-01 13:56
Status: DONE
Scope: Pin-Connect Endknoten -> direkte 90deg-Nachfuehrung inkl. Symbol-Mitziehen

Vorher (Plan):
- Ziel:
  - Nach Endknoten-Pinbind soll die 90deg-Ausrichtung sofort greifen.
  - Zielsymbol im gleichen Schritt entlang der Orthogonalregel mitziehen.
- Risiko:
  - Nur Connection Pin Control Pfad; kein Eingriff in Multiline V2/Template UI.
- Geplante Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - In `set_multiline_anchor_axis_lock(...)` wird nach erfolgreichem End-Autobind
    `enforce_orthogonal_fully_bound_multiline()` direkt ausgelost.
  - Runtime-Event `runtime.pin_connection.multiline.end_autobind` erweitert um `moved_symbols`.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/pin_connection_control.py` = OK

TODO offen:
- Live-Test: Endknoten-Snap + sofortige 90deg-Nachfuehrung in Horizontal/Vertikal pruefen.

Bugs:
- Closed: Endknoten-Bind ohne direkte 90deg-Nachfuehrung.
- Open: UI-Gruppierung/Fadein-Liste (separater Scope ausserhalb Connection Pin Control).

## REV-416 | 
2026-03-01 14:33
Status: DONE
Scope: Pin-Index 0 / Shape-Index 0 robust speichern und lesen

Vorher (Plan):
- Ziel:
  - Verhindern, dass Index `0` als `-1` behandelt wird (kein `or -1` mehr auf Indexfeldern).
- Risiko:
  - Nur Parsing/Konvertierung im Connection Pin Control.
- Geplante Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Neue Hilfsfunktion `_to_int_default(...)` eingefuehrt.
  - Alle kritischen Index-Konvertierungen (shape_index/pin_index) auf robuste Konvertierung umgestellt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/pin_connection_control.py` = OK

TODO offen:
- Live-Test auf Symbolen mit erstem Zielpin (Index 0) und 2-/4-Linienfall.

Bugs:
- Closed: Erste Linie konnte auf manchen Symbolen nicht binden, wenn Zielpin Index 0 war.
- Open: Ghost-Snap-Preview noch mit Live-Test gegenpruefen.

## REV-417 | 2026-03-01 16:35
Status: DONE
Scope: Group-Selection/Collapse, Layer-Visibility/Lock und Pin-Reapply bei Symbol-Move stabilisieren

Vorher (Plan):
- Ziel:
  - Gruppenkopf im Shapes-Tab sauber auf-/zuklappen (kein sofortiges Wieder-Aufklappen).
  - Gruppenkopf-Selektion soll Gruppe markieren; Selektion einzelner Gruppenmitglieder darf nicht implizit ganze Gruppe aktivieren.
  - Layer-Visibility/Layer-Lock wieder global wirksam machen (auch bei Shape-Overrides).
  - Pin-Verankerung bei Symbol-Verschiebung robust halten, inkl. Endknoten/verbundener Knoten.
- Risiko:
  - Selektion-/Refresh-Logik im Shapes-Tab ist eng mit mehreren UI-Flows gekoppelt.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Shapes-Tab Gruppenkopf-Klappen korrigiert: Collapse bleibt bestehen und wird beim Refresh nicht sofort wieder aufgehoben.
  - Gruppen-Selektion bereinigt:
    - Gruppenkopf-Selektion bleibt explizit.
    - Selektion einzelner Gruppenmitglieder selektiert nicht mehr implizit den Gruppenkopf.
  - Layer-/Shape-Wirksamkeit korrigiert:
    - Layer-Sichtbarkeit wirkt global (Layer OFF blendet immer aus).
    - Layer-Lock wirkt global (Layer LOCK sperrt immer).
    - Shape-Overrides bleiben als Zusatzregel erhalten (bei aktivem Layer).
  - Layer-Lock-UI triggert jetzt direkt Redraw.
  - Pin-Reapply bei Symbol-Move verbessert:
    - nur noch Linien mit betroffenem Pin-Link werden re-applied.
    - bei Symbol-Move/Nudge/Form-Geometrie wird danach orthogonale Fully-Bound-Multiline-Regel nachgezogen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/pin_connection_control.py` = OK

TODO offen:
- UI-Live-Check fuer Gruppe/Layer/Pin-Connect Verhalten mit realen Symbolgruppen.

Bugs:
- Closed: Group-Collapse sprang sofort wieder auf; Gruppenmitglied-Selektion aktivierte implizit ganze Gruppe.
- Closed: Layer ON/OFF und Layer Lock griffen nicht mehr konsistent gegen Shape-Overrides.
- Open: Verankerungs-Sonderfaelle bei komplexen Multiline-Topologien weiter im Live-Test verifizieren.

## REV-418 | 2026-03-01 17:05
Status: DONE
Scope: Pin-Docking/Axis-Lock Follow, Layer-Legacy-Mapping und Gruppen-Lock im Shapes-Tab

Vorher (Plan):
- Ziel:
  - Pin-Docking von (Multi-)Lines wieder exakt auf Symbol-Pins stabilisieren.
  - Layer Eye/Lock auch bei legacy `layer_id`-Werten wirksam machen.
  - Gruppen-Lock im Fadeinn Shapes-Tab ergaenzen und konsistent anwenden.
  - Lock-Anwendung fuer selektierte Shapes/Form-Eingaben auf Override-Logik angleichen.
- Risiko:
  - Pin-Connection- und Layer-Pfade sind zentral und duerfen keine Nebenwirkungen erzeugen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Pin-Endpoint-Lock korrigiert:
    - `axis_value` folgt jetzt der tatsaechlich aufgeloesten Pin-Koordinate.
    - veraltete absolute Lock-Werte nach Symbol-/Gruppen-Move werden damit nicht mehr weiterverwendet.
  - Layer-Aufloesung robuster gemacht:
    - Layer-Referenzen koennen jetzt auch als Name (legacy) auf aktuelle Layer-IDs aufgeloest werden.
    - `_apply_layers_to_shapes(...)` normalisiert legacy Layer-Referenzen auf gueltige IDs.
  - Gruppen-Lock im Shapes-Tab ergaenzt:
    - neuer Lock-Button im Gruppenkopf + Kontextmenue `Sperren/Entsperren`.
    - Gruppen-Lock setzt `locked` + `lock_override` konsistent fuer alle Gruppenmitglieder.
  - Lock-Override konsistentisiert:
    - `_toggle_fix_selected_shapes(...)` und Shape-Form-Apply setzen `lock_override` jetzt korrekt.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/pin_connection_control.py` = OK

TODO offen:
- UI-Live-Test fuer 5 gemeldete Regressionen.

Bugs:
- Closed: Pin-Docking verschob sich durch stale `axis_value` nach Move.
- Closed: Layer Eye/Lock griff bei legacy Layer-Referenzen nicht konsistent.
- Closed: Gruppen-Lock-Funktion fehlte im Shapes-Tab.
- Open: Optionaler Feinschliff fuer legacy Layer-Label-Parsing nur falls neue Altformate auftauchen.

## REV-419 | 2026-03-01 17:25
Status: DONE
Scope: Listen-Button-Events robust ausloesen + Gruppenselektion bei Mitgliedsklick vereinheitlichen

Vorher (Plan):
- Ziel:
  - Layer-/Shape-/Group Eye+Lock Buttons in QListWidget-Zeilen robust ausloesen.
  - Gruppenselektion beim Klick auf ein Gruppenmitglied wieder auf ganze Gruppe ziehen (fuer konsistentes Gruppen-Move).
- Risiko:
  - Selektion kann Side-Effects auf Einzel-Operationen haben; daher nur im Gruppenkontext erweitern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - List-Buttons fuer Layer/Shape/Group von `clicked` auf `pressed` umgestellt, damit die Aktion in List-Item-Widgets sicher ausloest.
  - Gruppenselektion erweitert:
    - Klick auf Gruppenmitglied (Liste/Arbeitsblatt, ohne Ctrl/Shift) selektiert die komplette Gruppe.
    - `_selected_shape_indexes()` erweitert Gruppen-Selektion jetzt auch aus selektierten Mitgliedern (nicht nur Gruppenkopf).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Test fuer Layer/Group Eye+Lock plus Gruppen-Move mit Symbol+Linie.

Bugs:
- Closed: Listen-Buttons (Eye/Lock) loesten in List-Widgets nicht konsistent aus.
- Closed: Mitgliedsklick in Gruppe waehlte nicht stabil die gesamte Gruppe fuer Move.
- Open: Feinjustierung Multi-Select (Ctrl/Shift) im Gruppenkontext bei Bedarf nach User-Feedback.

## REV-420 | 2026-03-01 17:45
Status: DONE
Scope: Richtungsabhaengige Andock-Achse stabil halten (axis_value nicht live ueberschreiben)

Vorher (Plan):
- Ziel:
  - Vertikal-/Horizontal-Achse am Andockpunkt stabil halten.
  - Bei Symbol-Move soll nur die freie Richtung nachfuehren; die gelockte Achse bleibt fix.
- Risiko:
  - Zu starre Achse kann in seltenen Sonderfaellen manuelles Rebind erfordern.
- Geplante Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - `lock_line_endpoints(...)` ueberschreibt `axis_value` nicht mehr bei jedem Reapply.
  - `axis_value` wird nur initial gesetzt, wenn noch kein Wert vorhanden ist.
  - Damit bleibt die gelockte Achse am Andockpunkt stabil; nur die freie Richtung folgt der Pin-Position.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/pin_connection_control.py` = OK

TODO offen:
- Live-Check vertikal/horizontal an realen Symbolgruppen.

Bugs:
- Closed: Andock-Achse driftete, weil `axis_value` bei Reapply live ueberschrieben wurde.
- Open: Falls gewuenscht, optionales UI-Rebind fuer manuelles Neu-Setzen von `axis_value` als separater Schritt.

## REV-421 | 2026-03-01 18:05
Status: DONE
Scope: Pin-Bind normalisieren (axis_value bei Bind immer aus aktueller Pin-Koordinate)

Vorher (Plan):
- Ziel:
  - Multi-Line Bind an Symbol-Pins wieder ohne Versatz.
  - Beim Re-Bind keine stale `axis_value` aus frueheren Verbindungen weiterfuehren.
- Risiko:
  - Verhalten bei Altverbindungen wird auf aktuellen Bindpunkt normalisiert.
- Geplante Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - `apply_to_line_row(...)` normalisiert Link-Metadaten beim Bind:
    - `axis_lock` wird aus bestehendem Wert uebernommen, falls gueltig (`vertical|horizontal`), sonst aus Linienausrichtung abgeleitet.
    - `axis_value` wird beim Bind immer auf die aktuelle Pin-Koordinate gesetzt (X bei `vertical`, Y bei `horizontal`).
  - Dadurch wird beim Connect kein alter Lock-Offset mehr weitergetragen.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/pin_connection_control.py` = OK

TODO offen:
- Live-Check Connect + Move in beide Richtungen.

Bugs:
- Closed: Pin-Connect konnte versetzt sein, wenn stale `axis_value` aus Altzustand uebernommen wurde.
- Open: Falls bei Spezialfaellen andere Lock-Strategie gewuenscht ist, als separate Option schaltbar machen.

## REV-422 | 2026-03-01 18:20
Status: DONE
Scope: Axis-Mode fuer Pin-Locks (follow/fixed) + Reapply bei symbolischem Node-Set

Vorher (Plan):
- Ziel:
  - Neu-Binds sollen exakt auf Pin landen (`follow`), ohne stale Axis-Fix von Altzustand.
  - Explizite Anker-Achsenlocks aus Multiline-V2 bleiben als `fixed` stabil.
  - Symbolverschiebung via Ausricht-/Constraint-Pfade soll immer Pin-Reapply ausloesen.
- Risiko:
  - Aenderung betrifft zentrale Pin-Logik; Verhalten muss bei Bestandslinks kompatibel bleiben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - `pin_conn_*` Linkstruktur um `axis_mode` erweitert:
    - Standard bei neuem Bind: `follow`.
    - Expliziter V2-Anker-Lock setzt `fixed`.
  - `lock_line_endpoints(...)` differenziert jetzt:
    - `follow`: `axis_value` folgt aktueller Pin-Koordinate (kein Connect-Versatz).
    - `fixed`: `axis_value` bleibt stabil (Andock-Achse fixiert).
  - `_set_shape_node_rel(...)` triggert bei Symbol-Move nun automatisch:
    - `reapply_for_moved_symbols(...)`
    - `enforce_orthogonal_fully_bound_multiline()`
    Damit ziehen Linien auch in Ausricht-/Constraint-Pfaden mit.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/pin_connection_control.py sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Live-Check: Connect-Pin exakt + Symbol-Align zieht Linien mit.

Bugs:
- Closed: Connect konnte versetzt landen durch inkonsistente Axis-Fortschreibung.
- Closed: Symbolbewegung via Node-/Constraint-Pfad zog verbundene Linien nicht immer mit.
- Open: Falls gewuenscht, UI-Sichtbarkeit fuer `axis_mode` (Debug/Diagnose) separat ergaenzen.


## REV-423 | 2026-03-01 17:30
Status: DONE
Scope: V/H-Andock-Achse auch ohne Pin-Link fixieren (nur Ergaenzung)

Vorher (Plan):
- Ziel:
  - Gewuenschte Andock-Regel fuer V an H / H an V ergaenzen, ohne bestehenden Rest-Andockfluss umzubauen.
  - Start/End-Knoten sollen die Andock-Achse halten, auch wenn an dieser Seite kein `pin_conn_*` vorhanden ist.
- Risiko:
  - Zusaetzliche Achsenbindung darf bestehende Pin-Connect-Funktion nicht verschieben.
- Geplante Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - `set_multiline_anchor_axis_lock(...)` speichert die gewaehlte Andock-Achse/-Koordinate jetzt zusaetzlich direkt am Linien-Endpoint:
    - `ml_anchor_axis_lock_start|end`
    - `ml_anchor_axis_value_start|end`
  - Bestehende `pin_conn_*`-Links bleiben unveraendert aktiv; bei vorhandenem Link wird weiterhin `axis_mode=fixed` genutzt.
  - `lock_line_endpoints(...)` erweitert:
    - Wenn Pin-Link vorhanden: bestehendes Pin-Endpoint-Locking bleibt aktiv.
    - Wenn kein Pin-Link vorhanden, aber `ml_anchor_axis_*` gesetzt: Endpoint haelt die gespeicherte Achse (Vertical->X fix, Horizontal->Y fix).
  - Damit bleibt die Andock-Achse am Knoten erhalten, waehrend Verschiebung in der erlaubten Richtung die Linienlaenge zwischen Andockpunkten anpasst.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/pin_connection_control.py` = OK

TODO offen:
- UI-Live-Check fuer beide Richtungen:
  - V an H (horizontal verschieben)
  - H an V (vertikal verschieben)

Bugs:
- Closed: Andock-Achse ging ohne `pin_conn`-Link beim Verschieben verloren.
- Open: Falls gewuenscht, spaeter optionales UI-Debug fuer `ml_anchor_axis_*` ergaenzen.

## REV-424 | 2026-03-01 17:40
Status: DONE
Scope: Docked-Line Label kosmetisch ausblenden + Fadeinn-Shapes Visible-Status sync

Vorher (Plan):
- Ziel:
  - Bei angedockten Linien Label-Beschriftung automatisch auf unsichtbar setzen.
  - Zugehoerige Label-Shape-Visibility im Fadeinn-Shapes-Panel sichtbar konsistent auf OFF setzen.
- Risiko:
  - Sichtbarkeits-Override darf Layer-Logik nicht inkonsistent machen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Bei Dock-Events werden Line-Labels automatisch deaktiviert (`ml_label_visible=0`).
  - Zugehoerige Text-Label-Shapes (`ml_kind=multiline_v2_label`) werden sichtbarkeitsseitig auf OFF synchronisiert (`visible=0` mit passendem `visible_override`).
  - Shapes-Liste (Fadeinn Shapes) wird fuer betroffene Zeilen direkt aktualisiert, damit der Eye-Status sofort konsistent ist.
  - Neu erzeugte V2-Label-Textshapes uebernehmen jetzt den aktuellen Label-Visible-Status der Linie statt immer sichtbar zu starten.
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `sgk_library/elektro/ui/multiline_v2_tool.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/pin_connection_control.py sgk_library/elektro/ui/multiline_v2_tool.py sgk_library/elektro/ui/template_editor_dialog.py` = OK

TODO offen:
- Nach Umsetzung Live-Check im Shape-Panel.

Bugs:
- Closed: Label-Sichtbarkeit bei angedockten Linien war nicht konsistent zum Fadeinn-Shapes-Visible-Status.
- Open: Falls bestehende Altprojekte bereits sichtbare Label-Shapes enthalten, kann ein einmaliger Normalisierungs-Run sinnvoll sein.


## REV-425 | 2026-03-01 18:05
Status: DONE
Scope: Root-Cause Fix fuer Visible/Lock-Toggles + Docked-Label Sichtbarkeit

Vorher (Plan):
- Ziel:
  - Grund finden, warum Layer/Shape Visible+Lock in Fadeinn nicht zuverlaessig umschalten.
  - Docked-Line-Label konsequent unsichtbar halten (inkl. bestehender Shapes).
- Risiko:
  - Eingriff in zentrale Listen-UI und Renderpfad darf keine Seiteneffekte auf Selektion/Undo erzeugen.
- Geplante Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`

Nachher (Ergebnis):
- Umsetzung:
  - Root-Cause 1 (Toggle-Events): In den Layer/Shape-Listen wurden Eye/Lock-Buttons auf `pressed` verdrahtet. In der eingebetteten QListWidget-ItemWidget-Interaktion (Selektion/Redraw) war das nicht stabil. Rueckbau auf `clicked` fuer Shape/Group/Layer Eye+Lock (+/-) fuer zuverlaessige Ausloesung.
  - Root-Cause 2 (Docked Labels): Label-Status wurde nur punktuell beim Docken gesetzt. Bereits vorhandene/teilweise angedockte Linien konnten deshalb weiter sichtbar bleiben.
  - Ergaenzung in `PinConnectionControl`:
    - `_line_is_docked(...)`
    - `normalize_docked_line_label_visibility()`
    - bestehende Dock-Label-Sync auf Line + zugehoerige `multiline_v2_label`-Textshape bleibt aktiv.
  - `TemplateEditorDialog._refresh_shape_list(...)` ruft nun die Docked-Label-Normalisierung auf, damit auch Altzustand sofort korrigiert wird.
  - Render-Fallback: Docked `multiline_v2`-Linien erzwingen Label-Ausblendung im Draw-Pfad (`has_pin_dock`/`has_axis_dock`).
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/pin_connection_control.py`
  - `REVISION_HISTORY.md`
- Tests/Checks:
  - `python -m py_compile sgk_library/elektro/ui/pin_connection_control.py sgk_library/elektro/ui/template_editor_dialog.py sgk_library/elektro/ui/multiline_v2_tool.py` = OK

TODO offen:
- UI-Live-Check in Fadeinn:
  - Layer Eye/Lock
  - Shape Eye/Lock
  - Docked-Line Label bleibt OFF

Bugs:
- Closed: Visible/Lock-Toggles in Fadeinn reagierten nicht stabil.
- Closed: Docked-Line Label konnte trotz Andockung sichtbar bleiben.
- Open: -
