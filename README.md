# doc2ai — Convert Any File to AI-Readable Markdown

Convert Word docs, Excel sheets, PowerPoints, PDFs, images, audio, video, HTML, and more into clean Markdown (or plain text) that any AI tool can analyze instantly.

---

## Why This Exists

Pasting a scanned PDF or video recording into an AI chat is impossible. `doc2ai` pre-processes your files into clean Markdown so you can copy-paste (or attach) the result to any AI tool — ChatGPT, Claude, Gemini, Perplexity, or your own scripts.

---

## Supported Formats

| Category | Formats | How it works |
|---|---|---|
| Word Documents | `.docx`, `.odt` | Extracts text + tables, preserves heading hierarchy |
| Spreadsheets | `.xlsx`, `.xls`, `.ods`, `.csv` | Renders each sheet as Markdown table |
| Presentations | `.pptx` | Slide-by-slide extraction with titles |
| PDF | `.pdf` | Page-by-page text + table extraction |
| Web pages | `.html`, `.htm` | Strips scripts/styles, extracts readable content |
| Images | `.jpg`, `.png`, `.gif`, `.bmp`, `.tiff`, `.webp` | OCR via Tesseract + image metadata |
| Audio | `.mp3`, `.wav`, `.m4a`, `.flac`, `.ogg` | Timestamped transcription via Whisper (local) |
| Video | `.mp4`, `.mov`, `.avi`, `.mkv`, `.webm` | Extracts audio → Whisper transcription |
| Text / Data | `.txt`, `.md`, `.json`, `.xml`, `.yaml` | Formatted output with syntax hints |
| E-books | `.epub` | Chapter-by-chapter extraction |

---

## Quick Start

### 1. Clone and set up

```bash
git clone <your-repo-url>
cd file-reading-utilities

python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Install system dependencies

**Tesseract** (required for image OCR):
```bash
# macOS
brew install tesseract

# Ubuntu/Debian
sudo apt install tesseract-ocr

# Windows — download installer from:
# https://github.com/UB-Mannheim/tesseract/wiki
```

**ffmpeg** (required for audio/video transcription):
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# Windows — download from https://ffmpeg.org/download.html
# and add to PATH
```

> **Note:** If you don't need audio/video or OCR, you can skip these and still convert documents, PDFs, spreadsheets, HTML, and more.

---

## Usage

### Command Line

**Convert a single file:**
```bash
python main.py report.pdf
```

**Convert a folder of files:**
```bash
python main.py ./documents/
```

**Convert multiple files at once:**
```bash
python main.py notes.docx data.xlsx slides.pptx
```

**Save to a specific output folder:**
```bash
python main.py ./docs/ --output-dir ./ai-ready/
```

**Output plain text instead of Markdown:**
```bash
python main.py report.pdf --format txt
```

**Recursively process subdirectories:**
```bash
python main.py ./project/ --recursive
```

**Overwrite existing output files:**
```bash
python main.py report.pdf --overwrite
```

**List all supported formats:**
```bash
python main.py --list-formats
```

Output files are saved to `./output/` by default, named `<original-filename>.md`.

---

### Web UI (Streamlit)

For a drag-and-drop interface — great for sharing with teammates who don't use the terminal:

```bash
streamlit run app.py
```

Then open `http://localhost:8501` in your browser. Upload files, preview the result, and download the converted Markdown.

---

## Output Format

Every converted file starts with a metadata header:

```markdown
# quarterly-report.pdf

| Field | Value |
|---|---|
| **Source file** | `quarterly-report.pdf` |
| **Format** | PDF |
| **Size** | 842.3 KB |
| **Modified** | 2026-03-15 10:22:01 |
| **Converted** | 2026-04-07 09:14:55 |

---

## Page 1

[extracted content...]

---

## Page 2

[extracted content...]
```

Tables in source documents become Markdown tables. Slides are separated by `---`. Audio/video includes timestamps like `**[01:23 → 01:45]** spoken text here`.

---

## Using the Output with AI Tools

**Claude / ChatGPT / Gemini:**
- Paste the `.md` file content directly into the chat
- Or attach the file if the tool supports file uploads

**For large documents**, split by pages/sections. The Markdown structure (`##`, `---`) makes it easy to extract just the sections you need.

**Batch analysis tip:** Convert an entire folder then feed the files to your AI workflow one by one, or concatenate related files:
```bash
cat output/chapter1.md output/chapter2.md > full-book.md
```

---

## Project Structure

```
file-reading-utilities/
├── main.py                  # CLI entry point
├── app.py                   # Streamlit web UI
├── requirements.txt
├── README.md
└── src/
    ├── processor.py         # Core conversion logic + metadata header
    └── converters/
        ├── registry.py      # Extension → converter mapping
        ├── document.py      # .docx, .odt
        ├── spreadsheet.py   # .xlsx, .xls, .ods, .csv
        ├── presentation.py  # .pptx
        ├── pdf.py           # .pdf
        ├── web.py           # .html, .htm
        ├── image.py         # OCR + metadata
        ├── audio.py         # Whisper transcription
        ├── video.py         # ffmpeg + Whisper
        ├── text.py          # .txt, .md, .json, .xml, .yaml
        └── epub.py          # .epub
```

---

## Adding a New Format

1. Create `src/converters/myformat.py` with a `convert(file_path: Path) -> str` function
2. Register it in `src/converters/registry.py`:
   ```python
   ".xyz": (myformat.convert, "My Format"),
   ```
3. Add any new dependency to `requirements.txt`

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `pytesseract` error | Install Tesseract binary (`brew install tesseract`) |
| `ffmpeg` not found | Install ffmpeg binary and ensure it's on your PATH |
| Whisper is slow | Use a smaller model by editing `audio.py`/`video.py`: change `"base"` to `"tiny"` |
| PDF extracts no text | The PDF may be scanned — convert to image first, then use OCR |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` in your virtual environment |

---

## License

MIT — free to use, modify, and share.
