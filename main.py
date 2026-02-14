import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

import fitz  # PyMuPDF


def pdf_to_jpg(pdf_path: str, progress_callback=None) -> str:
    """将 PDF 每一页转为 JPG，返回结果信息。"""
    pdf = Path(pdf_path).resolve()
    if not pdf.exists() or pdf.suffix.lower() != ".pdf":
        return f"无效的 PDF 文件: {pdf}"

    output_dir = pdf.parent / pdf.stem
    output_dir.mkdir(exist_ok=True)

    doc = fitz.open(str(pdf))
    total = len(doc)

    for i, page in enumerate(doc, start=1):
        pix = page.get_pixmap(dpi=300)
        out_file = output_dir / f"{i}.jpg"
        pix.save(str(out_file))
        if progress_callback:
            progress_callback(i, total, pdf.name)

    doc.close()
    return f"✅ {pdf.name}：共 {total} 页 -> {output_dir}"


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PDF 转 JPG")
        self.root.geometry("520x400")
        self.root.resizable(False, False)

        self.files: list[str] = []
        self._build_ui()

    def _build_ui(self):
        # 顶部按钮区
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(fill=tk.X, padx=12, pady=(12, 4))

        tk.Button(btn_frame, text="选择 PDF 文件", command=self._select_files,
                  width=14).pack(side=tk.LEFT)
        tk.Button(btn_frame, text="开始转换", command=self._start_convert,
                  width=14).pack(side=tk.RIGHT)

        # 文件列表
        list_frame = tk.Frame(self.root)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=4)

        self.file_listbox = tk.Listbox(list_frame, selectmode=tk.EXTENDED)
        self.file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar = tk.Scrollbar(list_frame, command=self.file_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.file_listbox.config(yscrollcommand=scrollbar.set)

        # 进度条
        self.progress = ttk.Progressbar(self.root, mode="determinate")
        self.progress.pack(fill=tk.X, padx=12, pady=4)

        # 状态标签
        self.status_var = tk.StringVar(value="请选择 PDF 文件")
        tk.Label(self.root, textvariable=self.status_var, anchor=tk.W).pack(
            fill=tk.X, padx=12, pady=(0, 12))

    def _select_files(self):
        paths = filedialog.askopenfilenames(
            title="选择 PDF 文件",
            filetypes=[("PDF 文件", "*.pdf"), ("所有文件", "*.*")],
        )
        if paths:
            self.files = list(paths)
            self.file_listbox.delete(0, tk.END)
            for p in self.files:
                self.file_listbox.insert(tk.END, Path(p).name)
            self.status_var.set(f"已选择 {len(self.files)} 个文件")

    def _start_convert(self):
        if not self.files:
            messagebox.showwarning("提示", "请先选择 PDF 文件")
            return
        # 在后台线程执行，避免界面卡死
        threading.Thread(target=self._convert_worker, daemon=True).start()

    def _convert_worker(self):
        self.root.after(0, lambda: self.status_var.set("正在转换…"))
        results = []
        for idx, f in enumerate(self.files):
            def update_progress(current, total, name, _idx=idx):
                overall = (_idx * 100 + current / total * 100) / len(self.files)
                self.root.after(0, lambda v=overall, n=name, c=current, t=total:
                                (self.progress.configure(value=v),
                                 self.status_var.set(f"{n}  {c}/{t} 页")))
            result = pdf_to_jpg(f, progress_callback=update_progress)
            results.append(result)

        self.root.after(0, lambda: (
            self.progress.configure(value=100),
            self.status_var.set("全部完成！"),
            messagebox.showinfo("完成", "\n".join(results)),
        ))

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    # 仍支持命令行用法
    if len(sys.argv) > 1:
        for path in sys.argv[1:]:
            print(pdf_to_jpg(path, progress_callback=lambda c, t, n: print(f"  {n} {c}/{t}")))
    else:
        App().run()
