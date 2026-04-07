"""Converter for audio files using OpenAI Whisper (runs locally, no API key)."""

from pathlib import Path


def convert(file_path: Path) -> str:
    try:
        import whisper
    except ImportError:
        raise ImportError(
            "Install Whisper: pip install openai-whisper\n"
            "Also requires ffmpeg: https://ffmpeg.org/download.html"
        )

    model = whisper.load_model("base")
    result = model.transcribe(str(file_path))

    lines: list[str] = ["## Audio Transcription\n"]

    # Include timestamped segments if available
    segments = result.get("segments", [])
    if segments:
        for seg in segments:
            start = _format_time(seg["start"])
            end = _format_time(seg["end"])
            text = seg["text"].strip()
            lines.append(f"**[{start} → {end}]** {text}")
    else:
        lines.append(result.get("text", "").strip())

    language = result.get("language", "unknown")
    lines.insert(1, f"*Detected language: {language}*\n")

    return "\n\n".join(lines)


def _format_time(seconds: float) -> str:
    mins = int(seconds) // 60
    secs = int(seconds) % 60
    return f"{mins:02d}:{secs:02d}"
