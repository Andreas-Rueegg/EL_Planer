SGK_Library v1.4.19.2 – ELEKTRO fixes

Fix 1: Panel open error
- Connect Library Manager button to _open_library_manager_dialog()
- Added _open_library_manager_dialog() that opens LibraryManagerDialog

Fix 2: Icon path
- Command SGK_ELEKTRO_SchemaView now resolves icon as real file path:
  Resources/icons/sgk_schema.svg
  (instead of Qt resource path :/icons/...)

