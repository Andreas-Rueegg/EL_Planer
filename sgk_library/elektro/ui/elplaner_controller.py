# -*- coding: utf-8 -*-
"""ELPlaner controller for toolbar rules and filtering."""

from sgk_library.elektro.commands.schema_pages import get_active_doc


class ELPlanerController:
    def __init__(self, doc=None):
        self.doc = doc or get_active_doc()

    def set_doc(self, doc):
        self.doc = doc

    def apply_start_toolbar(self, toolbar):
        try:
            from sgk_library.elektro.ui.elplaner_start_rules import apply_start_rules
        except Exception:
            return
        apply_start_rules(toolbar, self)
        return

    def apply_property_bar(self, bar):
        try:
            from sgk_library.elektro.ui.elplaner_property_rules import apply_property_rules
        except Exception:
            return
        apply_property_rules(bar, self)
