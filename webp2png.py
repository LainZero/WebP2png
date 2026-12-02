"""指定ディレクトリ内の WebP 画像を PNG に変換するスクリプト。

使い方:
    python webp2png.py <入力ディレクトリ> [-o 出力ディレクトリ] [-r] [--overwrite]

出力ファイル名は元の WebP と同じ名前(拡張子のみ .png)になります。
必要ライブラリ: Pillow  (pip install pillow)
"""

import argparse
import sys
from pathlib import Path

from PIL import Image


def convert_file(src: Path, dst: Path) -> None:
    with Image.open(src) as img:
        # アニメーション WebP は先頭フレームのみ変換
        img.seek(0)
        # 透過を保持しつつ PNG で扱えるモードに変換
        if img.mode not in ("RGB", "RGBA", "L", "LA", "P"):
            img = img.convert("RGBA")
        img.save(dst, "PNG")


def main() -> int:
    parser = argparse.ArgumentParser(description="WebP 画像を PNG に変換します")
    parser.add_argument("input_dir", type=Path, help="WebP 画像があるディレクトリ")
    parser.add_argument("-o", "--output-dir", type=Path,
                        help="出力先ディレクトリ(省略時は入力と同じ場所)")
    parser.add_argument("-r", "--recursive", action="store_true",
                        help="サブディレクトリも対象にする")
    parser.add_argument("--overwrite", action="store_true",
                        help="既存の PNG を上書きする")
    args = parser.parse_args()

    input_dir: Path = args.input_dir.resolve()
    if not input_dir.is_dir():
        print(f"エラー: ディレクトリが見つかりません: {input_dir}", file=sys.stderr)
        return 1

    output_dir: Path = (args.output_dir or input_dir).resolve()

    pattern = "**/*" if args.recursive else "*"
    files = [p for p in input_dir.glob(pattern)
             if p.is_file() and p.suffix.lower() == ".webp"]

    if not files:
        print("WebP ファイルが見つかりませんでした。")
        return 0

    ok = skipped = failed = 0
    for src in files:
        # サブディレクトリ構造を出力先でも維持
        dst = (output_dir / src.relative_to(input_dir)).with_suffix(".png")
        if dst.exists() and not args.overwrite:
            print(f"スキップ(既存): {dst}")
            skipped += 1
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            convert_file(src, dst)
            print(f"変換: {src.name} -> {dst}")
            ok += 1
        except Exception as e:  # noqa: BLE001
            print(f"失敗: {src} ({e})", file=sys.stderr)
            failed += 1

    print(f"\n完了: 成功 {ok} / スキップ {skipped} / 失敗 {failed}")
    return 0 if failed == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
