SGK_Library v1.4.19.1 – ELEKTRO MDI Schema View (navigation + reopen)

Fixes / Improvements
- MDI subwindow is maximized on open (no tiny window on the left)
- Re-open works reliably:
  - registry key = (doc.Name, active_schema_guid)
  - close/hide events remove the registry entry
- Standard navigation in the 2D workspace:
  - Mouse wheel zoom (default ON, toggle in mini toolbar)
  - Pan with Middle mouse or Right mouse drag
  - Fit / 1:1 / Zoom in/out buttons
- Panel Pages list selection opens/focuses MDI view and loads chosen page
- Placeholder Pages: Page001..Page005 until real schema page objects are wired

Next
- Bind Pages list to actual page objects in schema container
- Persist per-page objects (symbols/wires/refs)
