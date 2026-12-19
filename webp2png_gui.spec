# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec: WebP → PNG 変換 GUI を容量最小で単一 exe 化する。
# ビルド: build_exe.ps1 を実行(または pyinstaller --clean webp2png_gui.spec)

import os
import pkgutil

import PIL

# --- Pillow: WebP 読み込みと PNG 書き出しに必要な分だけ残す ---
KEEP_PLUGINS = {"WebPImagePlugin", "PngImagePlugin"}
pil_excludes = [
    f"PIL.{m.name}" for m in pkgutil.iter_modules(PIL.__path__)
    if m.name.endswith("ImagePlugin") and m.name not in KEEP_PLUGINS
]
pil_excludes += [
    "PIL._avif", "PIL.AvifImagePlugin",          # AVIF (約 7.7MB)
    "PIL._imagingft", "PIL.ImageFont",           # FreeType
    "PIL._imagingcms", "PIL.ImageCms",           # カラーマネジメント
    "PIL._imagingtk", "PIL.ImageTk",
    "PIL._imagingmath", "PIL.ImageMath",
    "PIL._imagingmorph", "PIL.ImageMorph",
    "PIL.ImageQt", "PIL.ImageShow", "PIL.ImageGrab",
    "PIL.ImageDraw", "PIL.ImageDraw2", "PIL.ImageFilter",
    "PIL.ImageEnhance", "PIL.ImageOps", "PIL.SpiderImagePlugin",
]

# --- 標準ライブラリ: 使わない大きめのモジュール ---
std_excludes = [
    "unittest", "doctest", "pydoc", "pdb", "email", "http", "xml",
    "xmlrpc", "html", "sqlite3", "asyncio", "multiprocessing",
    "concurrent", "ssl", "_ssl", "hashlib", "_hashlib", "lzma", "_lzma",
    "bz2", "_bz2", "decimal", "_decimal",
    "distutils", "setuptools", "pip", "lib2to3", "tomllib",
    "socket", "_socket", "unicodedata", "stringprep", "encodings.idna",
    "compression.zstd", "_zstd",
    "tkinter.tix", "tkinter.dnd", "tkinter.colorchooser",
    "turtle", "turtledemo", "idlelib", "test",
    "numpy", "olefile", "defusedxml",
]

a = Analysis(
    ["webp2png_gui.py"],
    datas=[("image/icon.ico", "image")],  # ウィンドウのアイコン用
    excludes=pil_excludes + std_excludes,
    optimize=2,  # docstring / assert を除去
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="webp2png",
    icon="image/icon.ico",  # exe ファイルのアイコン
    debug=False,
    strip=False,
    upx=True,               # UPX があれば使う(無ければ無視される)
    upx_exclude=["vcruntime140.dll", "python3*.dll", "tcl*.dll", "tk*.dll"],
    console=False,          # コンソール窓を出さない
    runtime_tmpdir=None,
)
