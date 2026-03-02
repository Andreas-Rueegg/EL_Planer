SGK_Library v1.4.16 – ELEKTRO One-Button Schema Init
Date: 2026-02-02

Changes:
- SGK_ELEKTRO_SchemaInit now always creates NEXT schema: Schema001, Schema002, ...
- Sets Doc.SGK_active_schema to the newly created schema.
- Creates a visible A4 page plane inside the new schema group.
- Uses filesystem icon path Resources/icons/sgk_schema.svg (no :/icons dependency).

Test:
import FreeCADGui as Gui
Gui.runCommand("SGK_ELEKTRO_SchemaInit", 0)
