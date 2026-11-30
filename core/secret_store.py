"""تخزين أسرار محلي — تشفير مفاتيح API قبل حفظها في settings.json.

على Windows يستخدم DPAPI (CryptProtectData) فتكون القيمة مشفّرة بمفتاح
حساب المستخدم ولا يمكن قراءتها من ملف الإعدادات. على الأنظمة الأخرى
يُعاد النص كما هو (توافق احتياطي).
"""
from __future__ import annotations

import base64
import ctypes
import sys

_PREFIX = "dpapi:"
_wintypes = None
if sys.platform == "win32":
    try:
        from ctypes import wintypes as _wintypes
    except Exception:
        _wintypes = None


class _DataBlob(ctypes.Structure if _wintypes else object):
    pass


if _wintypes:
    class _DataBlob(ctypes.Structure):  # type: ignore[no-redef]
        _fields_ = [
            ("cbData", _wintypes.DWORD),
            ("pbData", ctypes.POINTER(ctypes.c_char)),
        ]


def _blob(data: bytes):
    buf = ctypes.create_string_buffer(data, len(data))
    blob = _DataBlob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    return blob, buf


def _dpapi(data: bytes, protect: bool) -> bytes | None:
    if sys.platform != "win32" or not _wintypes:
        return None
    try:
        crypt32 = ctypes.windll.crypt32
        kernel32 = ctypes.windll.kernel32
        fn = crypt32.CryptProtectData if protect else crypt32.CryptUnprotectData
        fn.argtypes = [
            ctypes.POINTER(_DataBlob), _wintypes.LPCWSTR, ctypes.POINTER(_DataBlob),
            ctypes.c_void_p, ctypes.c_void_p, _wintypes.DWORD,
            ctypes.POINTER(_DataBlob),
        ]
        fn.restype = _wintypes.BOOL
        blob_in, _keep = _blob(data)
        blob_out = _DataBlob()
        ok = fn(ctypes.byref(blob_in), None, None, None, None, 0x1,
                ctypes.byref(blob_out))
        if not ok:
            return None
        try:
            return ctypes.string_at(blob_out.pbData, blob_out.cbData)
        finally:
            kernel32.LocalFree(blob_out.pbData)
    except Exception:
        return None


def is_protected(value: str) -> bool:
    return isinstance(value, str) and value.startswith(_PREFIX)


def protect(value: str) -> str:
    """يشفّر السر قبل الحفظ. يعيد النص كما هو إذا تعذّر التشفير."""
    if not value:
        return ""
    if is_protected(value):
        return value
    token = _dpapi(value.encode("utf-8"), protect=True)
    if token is None:
        return value
    return _PREFIX + base64.b64encode(token).decode("ascii")


def unprotect(value: str) -> str:
    """يفك تشفير سر محفوظ. يعيد النص كما هو إن لم يكن مشفّراً."""
    if not value:
        return ""
    if not is_protected(value):
        return value
    try:
        token = base64.b64decode(value[len(_PREFIX):].encode("ascii"))
        raw = _dpapi(token, protect=False)
        return raw.decode("utf-8") if raw is not None else ""
    except Exception:
        return ""
