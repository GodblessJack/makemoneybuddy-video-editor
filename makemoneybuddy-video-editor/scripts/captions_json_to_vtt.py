#!/usr/bin/env python3
"""Convert Cangshu captions.json or SRT-like JSON into WebVTT."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def timestamp(value: float) -> str:
    value = max(0.0, float(value))
    hours = int(value // 3600)
    minutes = int(value % 3600 // 60)
    seconds = int(value % 60)
    millis = int(round((value - int(value)) * 1000)) % 1000
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{millis:03d}"


def load_cues(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("captions") or data.get("segments") or []
    if not isinstance(data, list):
        raise ValueError("字幕 JSON 必须是数组，或含 captions/segments 数组。")
    cues = []
    for item in data:
        if not isinstance(item, dict) or "start" not in item or "end" not in item or "text" not in item:
            raise ValueError(f"字幕项字段不完整：{item!r}")
        text = str(item["text"]).strip()
        if not text:
            continue
        for word in item.get("hl", []):
            text = text.replace(str(word), f"<b>{word}</b>")
        cues.append({"start": float(item["start"]), "end": float(item["end"]), "text": text})
    return cues


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("-o", "--output")
    parser.add_argument("--shift", type=float, default=0.0)
    args = parser.parse_args()
    source = Path(args.source).expanduser().resolve()
    output = Path(args.output).expanduser().resolve() if args.output else source.with_suffix(".vtt")
    cues = load_cues(source)
    lines = ["WEBVTT", ""]
    for index, cue in enumerate(cues, 1):
        start = timestamp(cue["start"] + args.shift)
        end = timestamp(cue["end"] + args.shift)
        lines.extend([str(index), f"{start} --> {end}", cue["text"], ""])
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
