import io

import pydub.utils
from pydub import AudioSegment

from app.core.config import settings

AudioSegment.converter = settings.ffmpeg_binary
# This pydub version only locates ffprobe via PATH lookup with no override hook,
# so point it straight at our known binary instead of relying on PATH.
pydub.utils.get_prober_name = lambda: settings.ffprobe_binary


def load_segment(path: str) -> AudioSegment:
    return AudioSegment.from_file(path, format="mp3")


def get_duration_ms(path: str) -> int:
    return len(load_segment(path))


def combine_with_pauses(segment_paths: list[str], pause_ms: int) -> AudioSegment:
    combined = AudioSegment.empty()
    silence = AudioSegment.silent(duration=pause_ms)
    for i, path in enumerate(segment_paths):
        if i > 0:
            combined += silence
        combined += load_segment(path)
    return combined


def export_mp3_bytes(audio: AudioSegment) -> bytes:
    buffer = io.BytesIO()
    audio.export(buffer, format="mp3")
    return buffer.getvalue()


def export_wav_bytes(audio: AudioSegment) -> bytes:
    buffer = io.BytesIO()
    audio.export(buffer, format="wav")
    return buffer.getvalue()
