"""Parses a pasted script into ordered speakers + segments.

Supports multi-speaker dialogue lines like:
    David: Hello, Sarah.
    Sarah - I'm fine, thank you.
    Narrator — The sun was setting.

A line with no recognizable "Name:" / "Name -" prefix is treated as a continuation
of the previous speaker's line (so multi-line paragraphs per speaker still work).

If the pasted text has no "Name:" style lines at all, it's treated as plain narration
(no speakers) and chunked into subtitle-sized segments under a single synthetic
"Narration" speaker, same as a regular TTS + subtitle tool.

Every segment (speaker turn or narration chunk) is capped to a subtitle-friendly
length — long monologues and paragraphs are split on sentence/clause boundaries (or
hard-wrapped on whitespace as a last resort) so no single subtitle cue runs longer
than comfortably fits on screen.
"""

import re
from dataclasses import dataclass, field

_SPEAKER_LINE = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9 .'\-]{0,39})\s*[:\-–—]\s*(.+)$")
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")
_CLAUSE_SPLIT = re.compile(r"(?<=[,;:])\s+")
_MAX_CHUNK_CHARS = 90  # roughly two on-screen subtitle lines
NARRATION_SPEAKER = "Narration"


@dataclass
class ParsedSegment:
    speaker_name: str
    text: str
    order_index: int


@dataclass
class ParsedDialogue:
    speaker_names: list[str] = field(default_factory=list)
    segments: list[ParsedSegment] = field(default_factory=list)
    has_explicit_speakers: bool = True


def _hard_wrap(text: str, limit: int) -> list[str]:
    words = text.split()
    chunks: list[str] = []
    buffer = ""
    for word in words:
        candidate = f"{buffer} {word}".strip()
        if buffer and len(candidate) > limit:
            chunks.append(buffer)
            buffer = word
        else:
            buffer = candidate
    if buffer:
        chunks.append(buffer)
    return chunks


def _split_oversized(unit: str) -> list[str]:
    """Break a single sentence that's still too long on clause boundaries,
    falling back to a plain word-wrap if it has no commas/semicolons either."""
    if len(unit) <= _MAX_CHUNK_CHARS:
        return [unit]

    clauses = [c for c in _CLAUSE_SPLIT.split(unit) if c]
    if len(clauses) > 1:
        pieces: list[str] = []
        for clause in clauses:
            pieces.extend(_split_oversized(clause))
        return pieces

    return _hard_wrap(unit, _MAX_CHUNK_CHARS)


def _chunk_text(text: str) -> list[str]:
    """Split arbitrary text into subtitle-sized chunks: merge consecutive short
    sentences up to the length cap, and break up any sentence that alone exceeds it."""
    text = " ".join(text.split())
    if not text:
        return []

    units: list[str] = []
    for sentence in _SENTENCE_SPLIT.split(text):
        units.extend(_split_oversized(sentence))

    chunks: list[str] = []
    buffer = ""
    for unit in units:
        candidate = f"{buffer} {unit}".strip()
        if buffer and len(candidate) > _MAX_CHUNK_CHARS:
            chunks.append(buffer)
            buffer = unit
        else:
            buffer = candidate
    if buffer:
        chunks.append(buffer)

    return chunks


def _parse_speaker_dialogue(script: str) -> ParsedDialogue:
    speaker_names: list[str] = []
    seen = set()
    segments: list[ParsedSegment] = []

    current_speaker: str | None = None
    current_text_parts: list[str] = []

    def flush() -> None:
        if current_speaker is not None:
            text = " ".join(part.strip() for part in current_text_parts if part.strip())
            for chunk in _chunk_text(text):
                segments.append(ParsedSegment(current_speaker, chunk, len(segments)))

    for raw_line in script.splitlines():
        line = raw_line.strip()
        if not line:
            flush()
            current_text_parts.clear()
            current_speaker = None
            continue

        match = _SPEAKER_LINE.match(line)
        if match:
            flush()
            current_text_parts.clear()
            name = match.group(1).strip()
            current_speaker = name
            current_text_parts = [match.group(2)]
            if name not in seen:
                seen.add(name)
                speaker_names.append(name)
        elif current_speaker is not None:
            current_text_parts.append(line)
        # else: a leading line with no speaker yet is dropped (nothing to attach it to)

    flush()

    return ParsedDialogue(speaker_names=speaker_names, segments=segments)


def _parse_narration(script: str) -> ParsedDialogue:
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", script) if p.strip()] or [script.strip()]

    chunks: list[str] = []
    for paragraph in paragraphs:
        chunks.extend(_chunk_text(paragraph))

    segments = [ParsedSegment(NARRATION_SPEAKER, chunk, i) for i, chunk in enumerate(chunks)]
    return ParsedDialogue(
        speaker_names=[NARRATION_SPEAKER] if segments else [],
        segments=segments,
        has_explicit_speakers=False,
    )


def parse_dialogue(script: str) -> ParsedDialogue:
    dialogue_result = _parse_speaker_dialogue(script)
    if dialogue_result.segments:
        return dialogue_result
    return _parse_narration(script)
