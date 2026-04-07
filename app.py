"""
doc2ai — Web UI (Streamlit)

Run with:
    streamlit run app.py
"""

import tempfile
from pathlib import Path

import streamlit as st

from src.converters import SUPPORTED_EXTENSIONS
from src.processor import process_file, ConversionError

st.set_page_config(
    page_title="doc2ai — File Converter",
    page_icon="📄",
    layout="centered",
)

st.title("📄 doc2ai")
st.subheader("Convert any document to AI-readable Markdown")
st.caption(
    "Supports: Word, Excel, PowerPoint, PDF, HTML, images (OCR), "
    "audio & video (Whisper transcription), CSV, JSON, XML, EPUB, and more."
)

st.divider()

# ── Upload ──────────────────────────────────────────────────────────────────
uploaded_files = st.file_uploader(
    "Drop files here or click to upload",
    accept_multiple_files=True,
    type=[ext.lstrip(".") for ext in SUPPORTED_EXTENSIONS],
)

col1, col2 = st.columns(2)
with col1:
    output_format = st.radio("Output format", ["Markdown (.md)", "Plain text (.txt)"])
fmt = "md" if output_format.startswith("Markdown") else "txt"

st.divider()

if uploaded_files and st.button("Convert", type="primary", use_container_width=True):
    for uploaded in uploaded_files:
        st.write(f"### `{uploaded.name}`")

        suffix = Path(uploaded.name).suffix.lower()
        if suffix not in SUPPORTED_EXTENSIONS:
            st.error(f"Unsupported file type: {suffix}")
            continue

        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir) / uploaded.name
            tmp_path.write_bytes(uploaded.read())
            out_dir = Path(tmp_dir) / "output"

            with st.spinner(f"Converting {uploaded.name}…"):
                try:
                    out_path = process_file(
                        tmp_path, out_dir, output_format=fmt, overwrite=True
                    )
                    content = out_path.read_text(encoding="utf-8")

                    st.success(f"Converted successfully ({len(content):,} characters)")

                    # Preview
                    with st.expander("Preview (first 3000 characters)", expanded=True):
                        preview = content[:3000]
                        if len(content) > 3000:
                            preview += "\n\n…*(truncated — download for full content)*"
                        st.markdown(preview)

                    # Download button
                    out_name = Path(uploaded.name).stem + f".{fmt}"
                    st.download_button(
                        label=f"⬇ Download {out_name}",
                        data=content,
                        file_name=out_name,
                        mime="text/markdown" if fmt == "md" else "text/plain",
                        use_container_width=True,
                    )

                except ConversionError as e:
                    st.error(f"Conversion failed: {e}")

        st.divider()

# ── Footer info ─────────────────────────────────────────────────────────────
with st.expander("Supported formats"):
    cols = st.columns(3)
    groups = {
        "Documents": [".docx", ".odt"],
        "Spreadsheets": [".xlsx", ".xls", ".ods", ".csv"],
        "Presentations": [".pptx"],
        "PDF": [".pdf"],
        "Web": [".html", ".htm"],
        "Images (OCR)": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp"],
        "Audio (Whisper)": [".mp3", ".wav", ".m4a", ".flac", ".ogg"],
        "Video (Whisper)": [".mp4", ".mov", ".avi", ".mkv", ".webm"],
        "Text / Data": [".txt", ".md", ".json", ".xml", ".yaml", ".yml"],
        "E-books": [".epub"],
    }
    for i, (group, exts) in enumerate(groups.items()):
        with cols[i % 3]:
            st.markdown(f"**{group}**")
            st.markdown(", ".join(f"`{e}`" for e in exts))
