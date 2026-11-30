"""نظام قفل الميزات بكلمة مرور ثابتة — يحمي التبويبات والميزات الحساسة.

كلمة المرور ثابتة: abfahmad123، ولا يمكن تغييرها من داخل التطبيق.
تُحفظ محاولات الفشل في الذاكرة فقط (تُمسح عند إغلاق التطبيق).
"""
from __future__ import annotations

import hmac
import threading
from dataclasses import dataclass

DEFAULT_PASSWORD = "abfahmad123"
MAX_ATTEMPTS = 3

# الميزات التي يمكن قفلها
LOCKED_FEATURES = {
    "ocr": "تبويب OCR",
    "ai": "المساعد الذكي",
    "gs": "ضغط Ghostscript",
}

_lock_state: dict[str, bool] = {}
_lock_lock = threading.Lock()
_failed_attempts: dict[str, int] = {}


def verify_password(password: str) -> bool:
    """يتحقق من كلمة المرور الثابتة فقط."""
    return hmac.compare_digest(
        (password or "").encode("utf-8"), DEFAULT_PASSWORD.encode("utf-8"))


# ---------- حالة القفل ----------

def set_locked(feature: str, locked: bool) -> None:
    with _lock_lock:
        _lock_state[feature] = bool(locked)


def is_locked(feature: str) -> bool:
    with _lock_lock:
        return _lock_state.get(feature, False)


def is_feature_locked(feature: str) -> bool:
    """معرف بديل لنفس الدالة."""
    return is_locked(feature)


def record_failed_attempt(feature: str) -> int:
    """يُسجل محاولة فشل ويعيد عدد المحاولات الحالية."""
    with _lock_lock:
        _failed_attempts[feature] = _failed_attempts.get(feature, 0) + 1
        return _failed_attempts[feature]


def reset_attempts(feature: str) -> None:
    with _lock_lock:
        _failed_attempts.pop(feature, None)


def get_attempts(feature: str) -> int:
    with _lock_lock:
        return _failed_attempts.get(feature, 0)


@dataclass
class LockResult:
    allowed: bool
    message: str
    attempts_remaining: int = 0
    locked: bool = False


def try_unlock(feature: str, password: str) -> LockResult:
    """محاولة فتح القفل لميزة معينة."""
    if not is_locked(feature):
        return LockResult(allowed=True, message="الميزة غير مقفلة", locked=False)

    if verify_password(password):
        reset_attempts(feature)
        set_locked(feature, False)  # فتح القفل لهذه الجلسة
        return LockResult(allowed=True, message="تم فتح القفل بنجاح", locked=False)

    attempts = record_failed_attempt(feature)
    remaining = MAX_ATTEMPTS - attempts
    if attempts >= MAX_ATTEMPTS:
        return LockResult(
            allowed=False,
            message="لقد نفدت المحاولات المسموحة. سيتم إعادتك إلى صفحة ضغط الملفات.",
            attempts_remaining=0,
            locked=True,
        )
    return LockResult(
        allowed=False,
        message=f"كلمة مرور غير صحيحة. المحاولات المتبقية: {remaining}",
        attempts_remaining=remaining,
        locked=True,
    )
