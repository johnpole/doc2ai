"""Converter for video files — extracts audio then transcribes with Whisper."""

import tempfile
from pathlib import Path


def convert(file_path: Path) -> str:
    # Extract audio to a temp WAV file, then transcribe
    try:
        import ffmpeg
    except ImportError:
        raise ImportError(
            "Install ffmpeg-python: pip install ffmpeg-python\n"
            "Also requires ffmpeg binary: https://ffmpeg.org/download.html"
        )

    try:
        import whisper
    except ImportError:
        raise ImportError("Install Whisper: pip install openai-whisper")

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = Path(tmp.name)

    try:
        # Extract mono 16kHz audio (optimal for Whisper)
        (
            ffmpeg.input(str(file_path))
            .output(str(tmp_path), ac=1, ar=16000, acodec="pcm_s16le")
            .overwrite_output()
            .run(quiet=True)
        )

        model = whisper.load_model("base")
        result = model.transcribe(str(tmp_path))
    finally:
        tmp_path.unlink(missing_ok=True)

    lines: list[str] = ["## Video Transcription\n"]
    language = result.get("language", "unknown")
    lines.append(f"*Detected language: {language}*\n")

    segments = result.get("segments", [])
    if segments:
        for seg in segments:
            start = _format_time(seg["start"])
            end = _format_time(seg["end"])
            text = seg["text"].strip()
            lines.append(f"**[{start} → {end}]** {text}")
    else:
        lines.append(result.get("text", "").strip())

    return "\n\n".join(lines)


def _format_time(seconds: float) -> str:
    mins = int(seconds) // 60
    secs = int(seconds) % 60
    return f"{mins:02d}:{secs:02d}"
