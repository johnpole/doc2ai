# doc2ai

`doc2ai` turns local files into clean Markdown or plain text so another tool can read them faster and more reliably.

It is designed for two simple workflows:

1. Upload a file in the local web UI and download the converted `.md` file.
2. Call the Python utility directly from your terminal or another CLI, including Gemini CLI.

Everything runs locally on your machine.

---

## What It Does

`doc2ai` converts common file types into AI-ready text:

| Type | Formats |
|---|---|
| Documents | `.docx`, `.odt` |
| Spreadsheets | `.xlsx`, `.xls`, `.ods`, `.csv` |
| Presentations | `.pptx` |
| PDFs | `.pdf` |
| Web pages | `.html`, `.htm` |
| Images | `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.tiff`, `.tif`, `.webp` |
| Audio | `.mp3`, `.wav`, `.m4a`, `.flac`, `.ogg` |
| Video | `.mp4`, `.mov`, `.avi`, `.mkv`, `.webm` |
| Text / data | `.txt`, `.md`, `.json`, `.xml`, `.yaml`, `.yml` |
| E-books | `.epub` |

The output includes:

- a metadata header
- extracted content
- a lightweight local analysis section with keywords and summary

For images, the OCR path is local and uses:

- screen / slide region detection
- OpenCV preprocessing
- multi-pass Tesseract OCR

---

## Why Use It

This is useful when your main AI tool is slower or more expensive at reading raw files directly.

Examples:

- preprocess a PDF into Markdown before pasting it into Gemini CLI
- extract text from a slide photo before asking an LLM to summarize it
- turn an Excel file into readable tables before asking for analysis
- convert a folder of documents into `.md` files for later automation

---

## Install

### 1. Create the environment

```bash
cd /Users/johnpole/Development/Utilities/file-reading-utilities
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Install system tools

For image OCR:

```bash
brew install tesseract
```

For audio and video:

```bash
brew install ffmpeg
```

Optional for scanned PDFs:

```bash
pip install ocrmypdf
```

---

## Quick Start

### Convert one file

```bash
python main.py /path/to/file.pdf
```

This writes the result to:

```bash
./output/file.md
```

### Convert to plain text

```bash
python main.py /path/to/file.pdf --format txt
```

### Convert a whole folder

```bash
python main.py ./documents --recursive
```

### Print directly to stdout

This is the easiest mode for CLI workflows:

```bash
python main.py /path/to/file.pdf --stdout
```

### List supported formats

```bash
python main.py --list-formats dummy
```

If you want a cleaner command, use a real file path or alias the script.

---

## Use It Directly With Gemini CLI

This is the part most people want.

Instead of opening the UI, convert the file in the terminal and hand the result to Gemini CLI.

### Option 1. Convert first, then paste or attach

```bash
python main.py "/Users/johnpole/Downloads/report.pdf"
```

Then use:

```bash
output/report.md
```

### Option 2. Send converted text straight into another command

```bash
python main.py "/Users/johnpole/Downloads/report.pdf" --stdout
```

That prints the converted Markdown directly.

### Option 3. Pipe into Gemini CLI

If your Gemini CLI accepts stdin, use:

```bash
python main.py "/Users/johnpole/Downloads/report.pdf" --stdout | gemini
```

If your Gemini CLI supports prompts like `-p` or similar, use the converted output inside the prompt flow you already use.

Example pattern:

```bash
CONTENT="$(python main.py '/Users/johnpole/Downloads/report.pdf' --stdout)"
gemini "Summarize this document and list the top risks:\n\n$CONTENT"
```

### Option 4. Ask Gemini CLI to call this utility first

A practical prompt pattern is:

```text
Before analyzing the file, run:
python /Users/johnpole/Development/Utilities/file-reading-utilities/main.py "<FILE_PATH>" --stdout

Use that converted Markdown as the document input instead of reading the binary file directly.
```

That keeps Gemini focused on the extracted text instead of the raw file.

---

## Local Web UI

If you prefer drag-and-drop:

```bash
./start.sh
```

Then open:

```text
http://localhost:4200
```

The UI uploads files to the local FastAPI backend on `http://localhost:8000`.

To verify you are using the latest backend:

```bash
curl http://localhost:8000/health
```

Expected response includes:

```json
{
  "status": "ok",
  "version": "2026-04-07-ocr-ui-sync"
}
```

---

## Recommended CLI Patterns

### Read a PDF into Markdown

```bash
python main.py "/Users/johnpole/Downloads/file.pdf"
```

### Read a PowerPoint into Markdown

```bash
python main.py "/Users/johnpole/Downloads/slides.pptx"
```

### Read an Excel file into Markdown

```bash
python main.py "/Users/johnpole/Downloads/model.xlsx"
```

### Get only terminal output for another tool

```bash
python main.py "/Users/johnpole/Downloads/model.xlsx" --stdout
```

### Convert into plain text instead of Markdown

```bash
python main.py "/Users/johnpole/Downloads/model.xlsx" --format txt --stdout
```

---

## Output Shape

A typical output file looks like this:

```md
# file.pdf

| Field | Value |
|---|---|
| **Source file** | `file.pdf` |
| **Format** | PDF |
| **Size** | 1024.0 KB |
| **Modified** | 2026-04-07 13:00:00 |
| **Converted** | 2026-04-07 13:05:00 |

---

## AI-Ready Analysis
- **Detected format:** PDF
- **Estimated words:** 3120
- **Key topics:** `revenue`, `forecast`, `operations`

### Summary
- Revenue increased year over year.
- Operating costs remained elevated in Q2.

---

## Page 1

...
```

---

## Format Notes

### PDF

- page-by-page text extraction
- table extraction when possible
- cleaner empty-page handling

### PowerPoint

- slide-by-slide extraction
- title detection
- main points formatted as bullets
- table extraction
- speaker notes when available

### Excel / CSV

- sheet-by-sheet output
- row and column counts
- Markdown tables with safer cell formatting

### Images

- best effort OCR from local preprocessing
- improved handling for slide photos and projected screens

---

## Project Structure

```text
file-reading-utilities/
├── api.py
├── app.py
├── main.py
├── README.md
├── requirements.txt
├── start.sh
├── launch.sh
├── client/
│   ├── public/
│   └── src/
└── src/
    ├── analysis.py
    ├── processor.py
    ├── ocr/
    └── converters/
```

Important files:

- [main.py](/Users/johnpole/Development/Utilities/file-reading-utilities/main.py)
- [api.py](/Users/johnpole/Development/Utilities/file-reading-utilities/api.py)
- [src/processor.py](/Users/johnpole/Development/Utilities/file-reading-utilities/src/processor.py)
- [src/ocr/pipeline.py](/Users/johnpole/Development/Utilities/file-reading-utilities/src/ocr/pipeline.py)

---

## Troubleshooting

### `curl http://localhost:8000/health` returns `Not Found`

You are still talking to an old backend process. Restart:

```bash
pkill -f "python3 api.py" || true
pkill -f "uvicorn" || true
pkill -f "ng serve" || true
./start.sh
```

### OCR is messy on a slide photo

That usually means the image is angled, blurry, or includes a lot of branding / room context around the actual text. A tighter crop will help a lot.

### A scanned PDF extracts very little text

Use OCR on the PDF first, then convert it.

### Whisper is slow

Change the Whisper model in the audio/video converter from `base` to `tiny` if speed matters more than accuracy.

---

## Keep It Simple

If you only want one workflow, use this:

```bash
python /Users/johnpole/Development/Utilities/file-reading-utilities/main.py "<FILE_PATH>" --stdout
```

That gives you a clean local text version of the file, ready to hand to Gemini CLI or any other tool.
