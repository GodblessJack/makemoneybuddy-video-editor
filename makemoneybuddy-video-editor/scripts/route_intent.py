#!/usr/bin/env python3
"""Route a video request to the user-facing workflow that should handle it."""

from __future__ import annotations

import argparse
import json
import re
import sys


MOTION = re.compile(
    r"(动效|动画|动态片|motion|mograph|kinetic|运动文字|运动图形|数据卡|信息图|"
    r"图形段|片头|转场|b[- ]?roll|花字|字幕动画|可编辑工程|studio)",
    re.I,
)
NEGATED_MOTION = re.compile(r"(不要|不需要|去掉|不加|别加)[^，。；;,.!?！？]{0,8}(动效|动画|b[- ]?roll|图形|片头)", re.I)
STRONG_CLEAN = re.compile(
    r"(剪.{0,6}口播|口播.{0,8}(剪|精剪|出片)|口误|重复|重说|口头禅|停顿|废话|"
    r"精简|节奏拖|剪短|剪干净|talking[- ]?head|filler|repeat|retake|pause)",
    re.I,
)
WEAK_CLEAN = re.compile(r"(对字幕|做字幕|加字幕|字幕|9[:：]16|竖屏)", re.I)
ADVANCED = re.compile(
    r"(苍述|3[:：]4.{0,8}(知识口播|口播动效|真人.{0,3}图形)|真人段?.{0,4}图形段|"
    r"plan\.json|remotion|毛玻璃数据卡)",
    re.I,
)
OPENFILM_PROJECT = re.compile(r"(openfilm|film\.html|openfilm studio)", re.I)


def route(text: str) -> dict:
    """Return a deterministic first-pass route; the skill may correct it from context."""
    raw = text.strip()
    if not raw:
        return result("needs_clarification", [], [], "low", ["没有可判断的需求文本。"])

    motion_text = NEGATED_MOTION.sub("", raw)
    motion = bool(MOTION.search(motion_text))
    strong_clean = bool(STRONG_CLEAN.search(raw))
    weak_clean = bool(WEAK_CLEAN.search(raw))
    advanced = bool(ADVANCED.search(motion_text))
    openfilm_project = bool(OPENFILM_PROJECT.search(raw))

    if advanced:
        return result(
            "cangshu_motion",
            ["motion"],
            ["cangshu-koubo-motion-edit"],
            "high",
            ["用户明确要求苍述 3:4 视觉体系或已有 Remotion/plan 工程。"],
        )

    if openfilm_project:
        return result(
            "openfilm_edit",
            ["motion"],
            ["openfilm"],
            "high",
            ["请求指向现有 OpenFilm 工程或 Studio。"],
        )

    if strong_clean and motion:
        return result(
            "composite",
            ["clean_cut", "motion"],
            ["cangshu-koubo-wudongxiao", "openfilm"],
            "high",
            ["同时要求自动口播清理和动效，按两段式单向交接。"],
        )

    if strong_clean:
        return result(
            "clean_cut",
            ["clean_cut"],
            ["cangshu-koubo-wudongxiao"],
            "high",
            ["核心诉求是口误、重复、停顿或口播精简。"],
        )

    if motion:
        return result(
            "motion",
            ["motion"],
            ["openfilm"],
            "high" if weak_clean else "medium",
            ["核心诉求是动效、图形、文字动画或可编辑画面。"],
        )

    if weak_clean:
        return result(
            "clean_cut",
            ["clean_cut"],
            ["cangshu-koubo-wudongxiao"],
            "medium",
            ["出现了字幕或竖屏口播信号，但没有明确动效。"],
        )

    return result(
        "needs_clarification",
        [],
        [],
        "low",
        ["还不能判断是要口播精剪、动效成片还是两者组合。"],
    )


def result(primary: str, stages: list[str], engines: list[str], confidence: str, reasons: list[str]) -> dict:
    return {
        "primary": primary,
        "stages": stages,
        "engines": engines,
        "confidence": confidence,
        "reasons": reasons,
        "show_engine_names_to_user": False,
    }


def self_test() -> None:
    cases = {
        "帮我把这段口播的口误和重复剪掉": ("clean_cut", ["clean_cut"]),
        "视频太拖了，精简一下再出字幕": ("clean_cut", ["clean_cut"]),
        "给这段加数据卡和 B-roll": ("motion", ["motion"]),
        "做成一个 motion graphics 视频": ("motion", ["motion"]),
        "先剪掉重复再接一个动态片头": ("composite", ["clean_cut", "motion"]),
        "口播精简后加动画字幕": ("composite", ["clean_cut", "motion"]),
        "不要动效，只剪干净": ("clean_cut", ["clean_cut"]),
        "不要 B-roll，但加数据卡": ("motion", ["motion"]),
        "把现有 OpenFilm 工程改一下": ("openfilm_edit", ["motion"]),
        "按苍述 3:4 真人图形交替风格做": ("cangshu_motion", ["motion"]),
        "帮我做个视频": ("needs_clarification", []),
    }
    failures = []
    for text, expected in cases.items():
        got = route(text)
        actual = (got["primary"], got["stages"])
        if actual != expected:
            failures.append({"text": text, "expected": expected, "actual": actual})
    if failures:
        print(json.dumps({"ok": False, "failures": failures}, ensure_ascii=False, indent=2))
        raise SystemExit(1)
    print(json.dumps({"ok": True, "cases": len(cases)}, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("text", nargs="?", default="")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    print(json.dumps(route(args.text), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
