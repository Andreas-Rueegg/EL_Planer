# -*- coding: utf-8 -*-
"""Hover popup used by the SGK Library Browser (extracted from legacy V4.10)."""

# Qt Import (PySide2/PySide6 fallback)
try:
    from PySide2 import QtCore, QtGui, QtWidgets
except Exception:
    try:
        from PySide6 import QtCore, QtGui, QtWidgets
    except Exception:
        from PySide import QtCore, QtGui, QtWidgets


class AssetHoverPopup(QtWidgets.QFrame):
    def __init__(self, parent=None):
        super().__init__(parent, QtCore.Qt.ToolTip | QtCore.Qt.FramelessWindowHint)
        self.setAttribute(QtCore.Qt.WA_ShowWithoutActivating, True)
        self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)
        self.setStyleSheet(
            "QFrame{background:#fff7c2; border:1px solid #c9b24a; border-radius:6px;}"
            "QLabel{color:#111;}"
        )
        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(6)

        self.img = QtWidgets.QLabel()
        self.img.setAlignment(QtCore.Qt.AlignCenter)
        self.txt = QtWidgets.QLabel()
        self.txt.setWordWrap(True)
        self.txt.setTextFormat(QtCore.Qt.PlainText)

        lay.addWidget(self.img)
        lay.addWidget(self.txt)

        self._last_key = None

        self._show_text = True
        self._font_pt = 10
        try:
            f = self.txt.font()
            f.setPointSize(int(self._font_pt))
            self.txt.setFont(f)
        except Exception:
            pass

    def set_text_font_pt(self, pt: int):
        try:
            self._font_pt = int(pt)
            f = self.txt.font()
            f.setPointSize(int(self._font_pt))
            self.txt.setFont(f)
        except Exception:
            pass
        try:
            self.adjustSize()
        except Exception:
            pass

    def set_show_text(self, v: bool):
        try:
            self._show_text = bool(v)
            self.txt.setVisible(bool(self._show_text))
        except Exception:
            pass
        try:
            self.adjustSize()
        except Exception:
            pass

    def show_asset(self, pixmap: QtGui.QPixmap, text: str, global_pos: QtCore.QPoint):
        if pixmap and not pixmap.isNull():
            self.img.setPixmap(pixmap)
            self.img.setVisible(True)
        else:
            self.img.setVisible(False)
        if getattr(self, "_show_text", True):
            self.txt.setText(text or "")
            self.txt.setVisible(True)
        else:
            self.txt.setText("")
            self.txt.setVisible(False)
        self.adjustSize()
        # offset so it doesn't cover cursor
        p = QtCore.QPoint(global_pos.x() + 18, global_pos.y() + 18)
        self.move(p)
        self.show()

    def hide_popup(self):
        self.hide()

