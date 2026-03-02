# -*- coding: utf-8 -*-
import FreeCAD as App

def run():
    try:
        QtWidgets = None
        try:
            from PySide6 import QtWidgets as _QtW
            QtWidgets = _QtW
        except Exception:
            from PySide2 import QtWidgets as _QtW
            QtWidgets = _QtW

        QtWidgets.QMessageBox.information(
            None,
            "SGK Library",
            "SGK Library Addon v0.5 loaded.\n\nWorkbench is registered.\nNext step: integrate your V4.09 panel."
        )
    except Exception as e:
        App.Console.PrintError("SGK Library: run() failed: %s\n" % e)
