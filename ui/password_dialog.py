"""نافذة إدخال كلمة المرور لفتح الميزات المقفلة (كلمة المرور ثابتة)."""
from __future__ import annotations

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton,
    QHBoxLayout, QMessageBox, QFrame,
)
from PySide6.QtCore import Qt

from core.password_lock import try_unlock
from ui import i18n
from ui.i18n import tr_text


class PasswordDialog(QDialog):
    """نافذة طلب كلمة مرور لفتح ميزة مقفلة."""

    def __init__(self, feature: str, parent=None, feature_name: str = ""):
        super().__init__(parent)
        self.feature = feature
        self.feature_name = feature_name or feature
        self.unlocked = False
        self._build_ui()

    def _build_ui(self):
        self.setWindowTitle(tr_text("طلب كلمة مرور"))
        self.setModal(True)
        self.setFixedWidth(420)
        self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        # تحذير القفل
        warn_frame = QFrame()
        warn_frame.setObjectName("lockWarnFrame")
        wlayout = QVBoxLayout(warn_frame)
        wlayout.setContentsMargins(12, 10, 12, 10)
        wlayout.setSpacing(6)

        title = QLabel(tr_text("🔒 ميزة مقفلة"))
        title.setObjectName("lockTitle")
        wlayout.addWidget(title)

        if i18n.lang() == "en":
            text = (f"The <b>{self.feature_name}</b> feature is locked with a password.\n"
                    "Enter the password to continue.")
        else:
            text = (f"ميزة <b>{self.feature_name}</b> مقفلة بكلمة مرور.\n"
                    "يُرجى إدخال كلمة المرور للمتابعة.")
        msg = QLabel(text)
        msg.setObjectName("lockMsg")
        msg.setWordWrap(True)
        wlayout.addWidget(msg)
        layout.addWidget(warn_frame)

        # حقل الإدخال
        self.input = QLineEdit()
        self.input.setEchoMode(QLineEdit.Password)
        self.input.setPlaceholderText(tr_text("أدخل كلمة المرور هنا…"))
        self.input.returnPressed.connect(self._try_unlock)
        layout.addWidget(self.input)

        # زر التأكيد فقط (كلمة المرور ثابتة)
        btn_row = QHBoxLayout()
        self.btn_unlock = QPushButton(tr_text("تأكيد"))
        self.btn_unlock.setObjectName("lockUnlockBtn")
        self.btn_unlock.clicked.connect(self._try_unlock)
        btn_row.addStretch(1)
        btn_row.addWidget(self.btn_unlock)
        layout.addLayout(btn_row)

        # رسالة الحالة
        self.status = QLabel("")
        self.status.setObjectName("lockStatus")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)

    def _try_unlock(self):
        password = self.input.text().strip()
        if not password:
            self.status.setText(tr_text("يُرجى إدخال كلمة المرور."))
            self.status.setObjectName("lockError")
            self.status.style().unpolish(self.status)
            self.status.style().polish(self.status)
            return

        result = try_unlock(self.feature, password)
        if result.allowed:
            self.unlocked = True
            self.accept()
        else:
            self.input.clear()
            self.input.setFocus()
            attempts = result.attempts_remaining
            if result.locked and attempts <= 0:
                self.status.setText(tr_text(result.message))
                self.status.setObjectName("lockError")
                self.status.style().unpolish(self.status)
                self.status.style().polish(self.status)
                # إغلاق تلقائي بعد إشعار المستخدم
                QMessageBox.warning(
                    self, tr_text("فشل القفل"),
                    tr_text(result.message) + "\n" + tr_text("سيتم إرجاعك إلى الصفحة الرئيسية."),
                )
                self.reject_with_lockout = True
                self.done(2)  # رمز خاص للإغلاق بسبب نفاد المحاولات
            else:
                self.status.setText(tr_text(result.message))
                self.status.setObjectName("lockError")
                self.status.style().unpolish(self.status)
                self.status.style().polish(self.status)


def request_unlock(feature: str, feature_name: str = "", parent=None):
    """يُظهر نافذة كلمة مرور ويعيد True إن تم الفتح، False إن رُفض/ألغي،
    أو "locked_out" عند نفاد المحاولات."""
    dlg = PasswordDialog(feature, parent=parent, feature_name=feature_name)
    result = dlg.exec()
    if result == 2:
        # نفاد المحاولات — caller يتعامل مع التوجيه
        return "locked_out"
    return dlg.unlocked
