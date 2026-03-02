SGK_Library v1.4.19.0 – ELEKTRO MDI Schema View (Bootstrap)

What changed
- New 2D schema workspace as its own MDI subwindow (no 3D view interaction):
  sgk_library/elektro/ui/schema_mdi_view.py
- New command:
  SGK_ELEKTRO_SchemaView (toolbar button)
- Panel auto-opens the schema MDI view (bootstrap)

Notes
- Current MDI view is a placeholder renderer:
  - A4 page rect (mm units)
  - Origin (0,0) bottom-left via Y-flip transform
  - Page title text
- Next steps: bind page list, load page content, symbol placement, refs, titleblock templates.

