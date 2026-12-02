# webp2png.exe をビルドする。
# 余計なパッケージを巻き込まないよう、専用の仮想環境 (.venv-build) を使う。
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path .venv-build)) {
    python -m venv .venv-build
    .\.venv-build\Scripts\python -m pip install -q pillow pyinstaller
}

.\.venv-build\Scripts\python -m PyInstaller --clean --noconfirm webp2png_gui.spec

$exe = Get-Item dist\webp2png.exe
"{0}  {1:N2} MB" -f $exe.FullName, ($exe.Length / 1MB)
