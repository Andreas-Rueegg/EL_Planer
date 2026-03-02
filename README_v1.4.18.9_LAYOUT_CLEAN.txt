SGK_Library v1.4.18.9 – ELEKTRO two-column layout (clean root-cause fix)
Date: 2026-02-02

Changes:
- Left panel is now a vertical splitter:
  - top: Pages list
  - bottom: Library splitter (Categories | Symbols)
- Removed the old "auto-hide library" logic entirely:
  - eventFilter simplified (no references to libPanel/tabsLib/btnLibToggle)
  - collapse_library/expand_library/on_library_toggle are no-ops
This fixes the root cause of missing attribute crashes when UI layout changes.
