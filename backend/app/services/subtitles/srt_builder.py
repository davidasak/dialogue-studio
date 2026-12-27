from dataclasses import dataclass


@dataclass
class SrtEntry:
    start_ms: int
    end_ms: int
    speaker_name: str
    text: str


def _format_timestamp(ms: int) -> str:
    hours, rem = divmod(max(ms, 0), 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    seconds, millis = divmod(rem, 1_000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def build_entries(
    segments: list[tuple[str, str, int]],  # (speaker_name, text, duration_ms), in order
    pause_ms: int,
) -> list[SrtEntry]:
    entries: list[SrtEntry] = []
    cursor_ms = 0
    for i, (speaker_name, text, duration_ms) in enumerate(segments):
        if i > 0:
            cursor_ms += pause_ms
        start_ms = cursor_ms
        end_ms = cursor_ms + max(duration_ms, 0)
        entries.append(SrtEntry(start_ms, end_ms, speaker_name, text))
        cursor_ms = end_ms
    return entries


def build_srt(entries: list[SrtEntry], include_speaker_names: bool) -> str:
    blocks = []
    for i, entry in enumerate(entries, start=1):
        text = f"{entry.speaker_name}: {entry.text}" if include_speaker_names else entry.text
        blocks.append(
            f"{i}\n{_format_timestamp(entry.start_ms)} --> {_format_timestamp(entry.end_ms)}\n{text}\n"
        )
    return "\n".join(blocks)
