# WebP2png

指定したフォルダ内の WebP 画像を PNG に一括変換するツールです。
出力ファイル名は元の WebP と同じ名前(拡張子のみ `.png`)になります。

- GUI 版(フォルダはダイアログで選択)とコマンドライン版があります
- 透過(アルファチャンネル)を保持します
- サブフォルダ内の画像もまとめて変換できます(フォルダ構成は出力先でも維持)
- 拡張子の大文字・小文字は区別しません(`.webp` / `.WEBP`)
- アニメーション WebP は先頭フレームのみを変換します

![GUI 版の画面](image/screenshot.png)

## ファイル構成

| ファイル | 内容 |
| --- | --- |
| `webp2png.py` | 変換処理本体 + コマンドライン版 |
| `webp2png_gui.py` | GUI 版(tkinter) |
| `webp2png_gui.spec` | exe 化用の PyInstaller 設定(容量最小化) |
| `build_exe.ps1` | exe ビルド用スクリプト |
| `make_icon.py` | アイコン生成用スクリプト |
| `image/icon.ico` | アプリのアイコン(`icon.png` は同じ絵柄の PNG 版) |
| `image/screenshot.png` | README 用のスクリーンショット |

## 使い方

### exe 版(Python 不要)

`dist\webp2png.exe` を実行します。

1. 「入力フォルダ」の「参照...」で WebP 画像のあるフォルダを選択
2. 必要なら「出力フォルダ」を選択(空欄なら入力フォルダと同じ場所に出力)
3. オプションを設定
   - **サブフォルダも含める**: サブフォルダ内の WebP も変換
   - **既存の PNG を上書き**: オフの場合、同名の PNG があればスキップ
4. 「変換開始」をクリック

進捗はプログレスバーとログ欄に表示され、完了すると成功・スキップ・失敗の件数が表示されます。

### Python から実行

Python 3.10 以上と Pillow が必要です。

```bash
pip install pillow
```

GUI 版:

```bash
python webp2png_gui.py
```

コマンドライン版:

```bash
python webp2png.py <入力フォルダ> [-o 出力フォルダ] [-r] [--overwrite]
```

| オプション | 内容 |
| --- | --- |
| `-o`, `--output-dir` | 出力先フォルダ(省略時は入力フォルダと同じ場所) |
| `-r`, `--recursive` | サブフォルダも対象にする |
| `--overwrite` | 既存の PNG を上書きする |

終了コードは、成功時 `0`、入力フォルダが見つからない場合 `1`、変換に失敗したファイルがある場合 `2` です。

## exe のビルド

PowerShell で以下を実行すると `dist\webp2png.exe` が生成されます。

```bash
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1
```

初回はビルド専用の仮想環境 `.venv-build` を作成し、Pillow と PyInstaller をインストールします。

### 容量削減の工夫

exe は単一ファイル・約 9.5 MB です。容量を抑えるため、`webp2png_gui.spec` で次のことを行っています。

- 専用の仮想環境でビルドし、不要なパッケージの混入を防止
- Pillow から WebP 読み込み・PNG 書き出し以外の機能を除外(AVIF、FreeType、カラーマネジメントなど)
- 使用しない標準ライブラリ(通信、メール、XML、データベース、テスト関連など)を除外
- docstring を除去(`optimize=2`)

モジュールを追加で除外する場合は、ビルド後に exe で実際に変換できるか確認してください。除外しすぎると実行時にエラーになります(例: `tkinter.simpledialog` は `filedialog` が内部で使用するため除外不可)。
