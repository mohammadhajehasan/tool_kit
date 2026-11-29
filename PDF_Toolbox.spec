# -*- mode: python ; coding: utf-8 -*-
EXCLUDES = [
    # Heavy ML stacks not used by this app (prevent env leakage into bundle)
    'torch', 'torchvision', 'torchaudio', 'transformers', 'accelerate',
    'bitsandbytes', 'triton', 'safetensors', 'tensorboard', 'tensorflow',
    'keras', 'jax', 'flax', 'onnx', 'onnxruntime', 'sklearn', 'scipy',
    'pandas', 'matplotlib', 'sympy', 'networkx', 'numba', 'llvmlite',
    'cv2', 'opencv_python', 'IPython', 'jupyter', 'notebook', 'pytest',
    'sphinx', 'tkinter', 'test', 'unittest',
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('resources', 'resources')],
    hiddenimports=[
        'pikepdf', 'PIL', 'PIL.Image', 'pypdf', 'img2pdf', 'pikepdf._core',
        'fitz', 'PySide6.QtSvg', 'pytesseract', 'pdf2docx', 'pdfplumber',
        'openpyxl', 'reportlab', 'reportlab.pdfbase.ttfonts',
        'reportlab.pdfgen.canvas', 'bidi', 'bidi.algorithm',
        'docx', 'lxml', 'lxml.etree', 'lxml._elementpath',
        'cv2', 'numpy', 'fontTools', 'fontTools.ttLib',
        'fire',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=EXCLUDES,
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='PDF_Toolbox',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # UPX compression inflates exe for GUI/large DLL apps
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['resources\\icons\\app.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='PDF_Toolbox',
    doorstop=False,
)