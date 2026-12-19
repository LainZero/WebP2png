"""WebP → PNG 変換ツール(GUI 版)。

使い方:
    python webp2png_gui.py

入力ディレクトリ・出力ディレクトリはダイアログで選択します。
出力ファイル名は元の WebP と同じ名前(拡張子のみ .png)になります。
必要ライブラリ: Pillow  (pip install pillow)
"""

import queue
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from webp2png import convert_file

# exe 化した場合は、同梱ファイルの展開先 (sys._MEIPASS) から読み込む
BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
ICON_PATH = BASE_DIR / "image" / "icon.ico"


def find_webp(input_dir: Path, recursive: bool) -> list[Path]:
    pattern = "**/*" if recursive else "*"
    return sorted(p for p in input_dir.glob(pattern)
                  if p.is_file() and p.suffix.lower() == ".webp")


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("WebP → PNG 変換")
        self.geometry("640x440")
        self.minsize(480, 320)
        try:
            self.iconbitmap(default=str(ICON_PATH))
        except tk.TclError:
            pass  # アイコンが読めなくても変換機能には影響しない

        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.recursive_var = tk.BooleanVar(value=False)
        self.overwrite_var = tk.BooleanVar(value=False)
        self.messages: queue.Queue = queue.Queue()
        self.worker: threading.Thread | None = None

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ---------- UI ----------
    def _build_ui(self) -> None:
        frm = ttk.Frame(self, padding=10)
        frm.pack(fill=tk.BOTH, expand=True)
        frm.columnconfigure(1, weight=1)

        ttk.Label(frm, text="入力フォルダ:").grid(row=0, column=0, sticky="w", pady=3)
        ttk.Entry(frm, textvariable=self.input_var).grid(row=0, column=1, sticky="ew", padx=5)
        ttk.Button(frm, text="参照...", command=self._choose_input).grid(row=0, column=2)

        ttk.Label(frm, text="出力フォルダ:").grid(row=1, column=0, sticky="w", pady=3)
        ttk.Entry(frm, textvariable=self.output_var).grid(row=1, column=1, sticky="ew", padx=5)
        ttk.Button(frm, text="参照...", command=self._choose_output).grid(row=1, column=2)
        ttk.Label(frm, text="(空欄なら入力フォルダと同じ場所に出力)",
                  foreground="gray").grid(row=2, column=1, sticky="w", padx=5)

        opts = ttk.Frame(frm)
        opts.grid(row=3, column=0, columnspan=3, sticky="w", pady=6)
        ttk.Checkbutton(opts, text="サブフォルダも含める",
                        variable=self.recursive_var).pack(side=tk.LEFT, padx=(0, 15))
        ttk.Checkbutton(opts, text="既存の PNG を上書き",
                        variable=self.overwrite_var).pack(side=tk.LEFT)

        self.convert_btn = ttk.Button(frm, text="変換開始", command=self._start)
        self.convert_btn.grid(row=4, column=0, columnspan=3, pady=6)

        self.progress = ttk.Progressbar(frm, mode="determinate")
        self.progress.grid(row=5, column=0, columnspan=3, sticky="ew", pady=3)

        log_frm = ttk.Frame(frm)
        log_frm.grid(row=6, column=0, columnspan=3, sticky="nsew", pady=(6, 0))
        frm.rowconfigure(6, weight=1)
        self.log = tk.Text(log_frm, height=10, state=tk.DISABLED, wrap="none")
        sb = ttk.Scrollbar(log_frm, command=self.log.yview)
        self.log.configure(yscrollcommand=sb.set)
        self.log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        self.status_var = tk.StringVar(value="フォルダを選択してください")
        ttk.Label(self, textvariable=self.status_var, relief=tk.SUNKEN,
                  anchor="w", padding=(6, 2)).pack(fill=tk.X, side=tk.BOTTOM)

    def _choose_input(self) -> None:
        path = filedialog.askdirectory(title="WebP 画像のあるフォルダを選択",
                                       initialdir=self.input_var.get() or None)
        if path:
            self.input_var.set(str(Path(path)))
            count = len(find_webp(Path(path), self.recursive_var.get()))
            self.status_var.set(f"WebP ファイル: {count} 件")

    def _choose_output(self) -> None:
        path = filedialog.askdirectory(title="出力先フォルダを選択",
                                       initialdir=self.output_var.get()
                                       or self.input_var.get() or None)
        if path:
            self.output_var.set(str(Path(path)))

    def _write_log(self, text: str) -> None:
        self.log.configure(state=tk.NORMAL)
        self.log.insert(tk.END, text + "\n")
        self.log.see(tk.END)
        self.log.configure(state=tk.DISABLED)

    # ---------- 変換処理 ----------
    def _start(self) -> None:
        input_text = self.input_var.get().strip()
        if not input_text:
            messagebox.showwarning("入力フォルダ未指定", "入力フォルダを選択してください。")
            return
        input_dir = Path(input_text)
        if not input_dir.is_dir():
            messagebox.showerror("エラー", f"フォルダが見つかりません:\n{input_dir}")
            return
        output_text = self.output_var.get().strip()
        output_dir = Path(output_text) if output_text else input_dir

        files = find_webp(input_dir, self.recursive_var.get())
        if not files:
            messagebox.showinfo("結果", "WebP ファイルが見つかりませんでした。")
            return

        self.log.configure(state=tk.NORMAL)
        self.log.delete("1.0", tk.END)
        self.log.configure(state=tk.DISABLED)
        self.progress.configure(maximum=len(files), value=0)
        self.convert_btn.configure(state=tk.DISABLED)
        self.status_var.set("変換中...")

        self.worker = threading.Thread(
            target=self._run,
            args=(files, input_dir, output_dir, self.overwrite_var.get()),
            daemon=True)
        self.worker.start()
        self.after(100, self._poll)

    def _run(self, files: list[Path], input_dir: Path, output_dir: Path,
             overwrite: bool) -> None:
        """ワーカースレッド。UI は直接触らずキュー経由で通知する。"""
        ok = skipped = failed = 0
        for src in files:
            dst = (output_dir / src.relative_to(input_dir)).with_suffix(".png")
            if dst.exists() and not overwrite:
                self.messages.put(("log", f"スキップ(既存): {dst}"))
                skipped += 1
            else:
                try:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    convert_file(src, dst)
                    self.messages.put(("log", f"変換: {src.name} -> {dst}"))
                    ok += 1
                except Exception as e:  # noqa: BLE001
                    self.messages.put(("log", f"失敗: {src} ({e})"))
                    failed += 1
            self.messages.put(("progress", None))
        self.messages.put(("done", (ok, skipped, failed)))

    def _poll(self) -> None:
        try:
            while True:
                kind, data = self.messages.get_nowait()
                if kind == "log":
                    self._write_log(data)
                elif kind == "progress":
                    self.progress["value"] += 1
                elif kind == "done":
                    ok, skipped, failed = data
                    summary = f"完了: 成功 {ok} / スキップ {skipped} / 失敗 {failed}"
                    self._write_log("\n" + summary)
                    self.status_var.set(summary)
                    self.convert_btn.configure(state=tk.NORMAL)
                    (messagebox.showwarning if failed else messagebox.showinfo)(
                        "結果", summary)
                    return
        except queue.Empty:
            pass
        self.after(100, self._poll)

    def _on_close(self) -> None:
        if self.worker and self.worker.is_alive():
            if not messagebox.askokcancel("確認", "変換中です。終了しますか?"):
                return
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
