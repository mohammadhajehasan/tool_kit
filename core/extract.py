"""استخراج النصوص والصور من ملفات PDF — عبر PyMuPDF + pdfminer للنص العربي."""

import os


class ExtractError(Exception):
    pass


def pdfminer_page_texts(path: str) -> list[str] | None:
    """يستخرج نص كل صفحة بالترتيب المنطقي (يدعم العربية بشكل صحيح).

    يعيد None إن لم تكن pdfminer متاحة أو فشل الاستخراج.
    """
    try:
        from pdfminer.high_level import extract_text as _pm_extract
        raw = _pm_extract(path)
    except Exception:
        return None
    pages = raw.split("\f")
    # pdfminer يضيف صفحة فارغة أخيرة بعد آخر \f
    while pages and not pages[-1].strip():
        pages.pop()
    return pages


def _pymupdf_page_texts(path: str) -> list[str]:
    import fitz

    doc = fitz.open(path)
    try:
        return [(p.get_text("text") or "") for p in doc]
    finally:
        doc.close()


def extract_text(src_path: str, out_txt: str, pages: list[int] | None = None) -> dict:
    """
    يستخرج نص الصفحات إلى ملف txt بترميز UTF-8.
    pages: فهارس صفحات (من 0) — None يعني كل الصفحات.

    يُفضّل pdfminer لأنه يحافظ على الترتيب المنطقي للعربية، بينما PyMuPDF
    يعيد ترتيب المقاطع العربية بصرياً (معكوسة) عند الاستخراج.
    """
    if not os.path.isfile(src_path):
        raise FileNotFoundError(f"الملف غير موجود: {src_path}")

    fallback = _pymupdf_page_texts(src_path)
    total = len(fallback)
    indices = list(range(total)) if pages is None else [p for p in pages if 0 <= p < total]
    if not indices:
        raise ExtractError("لا توجد صفحات صالحة")

    logical = pdfminer_page_texts(src_path)
    if logical is not None and len(logical) < total:
        logical = None

    parts = []
    for idx in indices:
        t = (logical[idx] if logical is not None else fallback[idx]).strip()
        parts.append(f"----- صفحة {idx + 1} -----\n{t}" if t else f"----- صفحة {idx + 1} -----\n(لا يوجد نص)")

    text = "\n\n".join(parts)
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write(text)
    return {"out": out_txt, "pages": len(indices), "chars": len(text)}


def extract_images(src_path: str, out_dir: str, min_bytes: int = 1024,
                   pages: list[int] | None = None) -> dict:
    """
    يستخرج الصور المضمّنة في الملف إلى مجلد (بصيغتها الأصلية وبجودتها الكاملة).
    pages: فهارس صفحات (من 0) — None يعني كل الصفحات.
    يتجاهل الصور الصغيرة جداً (زخارف/خطوط).
    """
    import fitz

    if not os.path.isfile(src_path):
        raise FileNotFoundError(f"الملف غير موجود: {src_path}")

    os.makedirs(out_dir, exist_ok=True)
    doc = fitz.open(src_path)
    stem = os.path.splitext(os.path.basename(src_path))[0]
    total = len(doc)
    indices = list(range(total)) if pages is None else [p for p in pages if 0 <= p < total]
    seen, count = set(), 0
    try:
        for pno in indices:
            for img in doc[pno].get_images(full=True):
                xref = img[0]
                if xref in seen:
                    continue
                seen.add(xref)
                try:
                    info = doc.extract_image(xref)
                except Exception:
                    continue
                data = info.get("image", b"")
                if len(data) < min_bytes:
                    continue
                count += 1
                out = os.path.join(out_dir, f"{stem}_صورة_{count:03d}.{info.get('ext', 'png')}")
                with open(out, "wb") as f:
                    f.write(data)
    finally:
        doc.close()
    return {"count": count, "dir": out_dir}
