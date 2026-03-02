# Session Handover (Copy/Paste)

Stand: 2026-03-01 15:37

Branch: `pin-connection-controller`
HEAD: `7261c00`

Bitte zuerst lesen:
- `UEBERGABE.md`
- `REVISION_HISTORY.md` (REV-250, REV-251)

## Aktueller Zustand
- Multiline V2 final (laut User-Feedback) ist bereits committed.
- Danach wurde WIP umgesetzt fuer folgende Punkte:
  - Gruppenkopf-Auswahl markiert Gruppenmitglieder.
  - Gruppen-Visibility per Eye am Gruppenkopf.
  - Kontextmenu-Regel bei Symbol-Einfuegen:
    - `Shape loeschen` nur auf eingefuegtem Symbol.
    - Rechtsklick auf leerer Flaeche beendet Insert-Tool.
  - Verschieben selektierter Shapes per Pfeiltasten.
  - Pin-Connection:
    - Auto-Gruppierung Linie+Symbol bei Connect.
    - Basis-Achsenlock (`axis_lock`) je nach Linienausrichtung.

## WICHTIG: Noch nicht committed (WIP)
- Geaenderte Dateien:
  - `sgk_library/elektro/ui/template_editor_dialog.py`
  - `sgk_library/elektro/ui/pin_connection_control.py`
- `python -m py_compile` fuer beide Dateien: OK
- Vor dem naechsten Schritt:
  1. Verhalten im UI verifizieren.
  2. Dann entweder committen oder gezielt rollbacken.

## Offene Verifikation (naechste Session)
1. Gruppenkopf-Klick markiert alle Gruppen-Elemente korrekt in Liste + Arbeitsflaeche.
2. Gruppen-Eye blendet komplette Gruppe konsistent ein/aus.
3. Rechtsklick bei aktivem Symbol-Insert:
   - auf Symbol: Loeschen verfuegbar
   - auf leer: Tool beendet
4. Pfeiltasten-Shift von selektierten Shapes:
   - Linie/Symbol bewegen sich
   - Pin-Reapply bleibt stabil
5. Auto-Gruppierung nach Pin-Connect:
   - einzelne Linie <-> Symbol
   - Multiline <-> Symbol
6. Verankerung horizontal/vertikal beim Symbolverschieben (kein Achsenkippen).

## Regeln (beibehalten)
- Stable Code nicht ohne Root-Cause anfassen.
- Keine ziellosen Neben-Refactors.
- Lokaler Commit nach jeder sinnvollen Aenderung.
- Logs vor weiteren Geometrie-Eingriffen sichern.
