# sgk_library package
# Auto-load local DB settings on import (startup-safe)
try:
    from . import db_settings
    db_settings.ensure_loaded()
except Exception:
    pass
