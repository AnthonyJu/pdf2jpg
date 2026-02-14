# PDF 转 JPG 工具

将 PDF 的每一页转换为 JPG 图片，输出到 PDF 所在目录的同名文件夹中。

## 直接使用（无需 Python 环境）

打包好的应用位于 `dist/` 目录：

- **macOS**：双击 `dist/PDF转JPG.app` 即可运行
- **命令行**：`./dist/PDF转JPG`（也支持传参 `./dist/PDF转JPG file.pdf`）

双击打开后会弹出文件选择窗口，选好 PDF 点击"开始转换"即可。

> 如果 macOS 提示"无法打开"，右键 → 打开，或在系统设置 → 隐私与安全性中允许运行。

---

## 开发者指南

### 环境要求

- Python 3.8+

### 安装依赖

```bash
python -m venv .venv
source .venv/bin/activate
pip install PyMuPDF
```

### 运行

**GUI 模式**（双击或不带参数运行）：

```bash
python main.py
```

**命令行模式**：

```bash
python main.py /path/to/example.pdf
python main.py file1.pdf file2.pdf
```

### 打包为独立应用

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "PDF转JPG" main.py
```

产物在 `dist/` 目录下。

## 输出说明

转换后的图片保存在 **PDF 所在目录下的同名文件夹** 中，按页码命名。

例如，转换 `/Documents/报告.pdf`（共 3 页）后：

```
/Documents/
├── 报告.pdf
└── 报告/
    ├── 1.jpg
    ├── 2.jpg
    └── 3.jpg
```

## 输出质量

默认以 **300 DPI** 渲染，适合打印和高清查看。如需调整，可修改 `main.py` 中的 `dpi=300` 参数。
