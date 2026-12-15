#!/usr/bin/env python3
"""
Build & validate the Russian ЙЦУКЕН vocabulary dataset.

Reads curated TSV source files in data/sources/ (plus optional user TSV/CSV or
Kaikki/Wiktionary Russian JSONL dumps), validates Cyrillic-only characters and
stress alignment, automatically assigns cumulative ЙЦУКЕН curriculum stages
(1..5), generates fallback Korean pronunciation hints when missing, and writes:
  - data/words.json  (structured JSON for tooling/inspection)
  - data/words.js    (zero-CORS browser bundle for GitHub Pages & file://)

Usage:
  python3 scripts/build_words.py
  python3 scripts/build_words.py --add-tsv my_extra.tsv
  python3 scripts/build_words.py --kaikki kaikki-ru.jsonl --kaikki-limit 500
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any

# Standard ЙЦУКЕН cumulative stage letter sets
STAGE_ADDITIONS: list[tuple[int, str]] = [
    (1, "фывапролдж"),
    (2, "укенгз"),
    (3, "ячсмит"),
    (4, "йцшщхъ"),
    (5, "ьбюэё"),
]

STAGE_SETS: list[tuple[int, set[str]]] = []
_acc: set[str] = set()
for _stage_num, _chars in STAGE_ADDITIONS:
    _acc |= set(_chars)
    STAGE_SETS.append((_stage_num, set(_acc)))

ALL_CYRILLIC_LOWER = set("абвгдеёжзийклмнопрстуфхцчшщъыьэюя")
ALLOWED_WORD_CHARS = ALL_CYRILLIC_LOWER | {" ", "-"}
ALLOWED_SENTENCE_CHARS = ALLOWED_WORD_CHARS | {".", ",", "?", "!", ":", ";", '"', "(", ")"}
COMBINING_ACUTE = "\u0301"
VOWELS = set("аеёиоуыэюя")
LATIN_RE = re.compile(r"[A-Za-z]")


def compute_min_stage(word: str) -> int:
    """Return the lowest curriculum stage (1..5) that unlocks every letter in word."""
    letters = {ch for ch in word.lower() if ch in ALL_CYRILLIC_LOWER}
    for stage_num, unlocked in STAGE_SETS:
        if letters.issubset(unlocked):
            return stage_num
    return 5


def validate_stress(ru: str, stress: str) -> tuple[str, int]:
    """
    Validate stress string against plain ru word and return (clean_stress, stress_idx).
    stress_idx is the 0-based index of the stressed vowel in ru, or -1 if unmarked.
    """
    stress = (stress or "").strip()
    if not stress:
        # ё is always stressed in Russian
        yo_idx = ru.lower().find("ё")
        return (ru, yo_idx)

    # Normalize NFC then decompose combining acute cleanly
    stripped = stress.replace(COMBINING_ACUTE, "")
    if stripped != ru:
        raise ValueError(f"Stress mismatch: ru={ru!r}, stress={stress!r} (stripped={stripped!r})")

    stress_idx = -1
    plain_pos = 0
    for ch in stress:
        if ch == COMBINING_ACUTE:
            stress_idx = plain_pos - 1
        else:
            plain_pos += 1

    if stress_idx == -1:
        yo_idx = ru.lower().find("ё")
        if yo_idx != -1:
            stress_idx = yo_idx

    return (stress, stress_idx)


def russian_to_korean_pron(ru: str, stress_idx: int = -1) -> str:
    """
    Generate an approximate Korean phonetic reading guide for Russian words.
    Used as an automatic fallback when imported TSV/CSV/Kaikki entries omit pron.
    """
    words = ru.strip().split()
    if len(words) > 1:
        return " ".join(russian_to_korean_pron(w, -1) for w in words)

    w = ru.lower().strip()
    if not w:
        return ""

    # Locate stressed vowel if not specified
    if stress_idx < 0:
        yo = w.find("ё")
        if yo != -1:
            stress_idx = yo
        else:
            vowel_positions = [i for i, c in enumerate(w) if c in VOWELS]
            if len(vowel_positions) == 1:
                stress_idx = vowel_positions[0]

    # Simple syllable-oriented Hangul transcription
    # Maps (consonant, vowel) or standalone letters cleanly for learners
    CONS_INITIAL = {
        "б": "ㅂ", "в": "ㅂ", "г": "ㄱ", "д": "ㄷ", "ж": "ㅈ", "з": "ㅈ",
        "к": "ㄲ", "л": "ㄹ", "м": "ㅁ", "н": "ㄴ", "п": "ㅃ", "р": "ㄹ",
        "с": "ㅅ", "т": "ㄸ", "ф": "ㅍ", "х": "ㅎ", "ц": "ㅉ", "ч": "ㅊ",
        "ш": "ㅅ", "щ": "ㅅ",
    }
    VOWEL_SOLO = {
        "а": "아", "е": "예", "ё": "요", "и": "이", "о": "오",
        "у": "우", "ы": "으이", "э": "에", "ю": "유", "я": "야",
    }
    VOWEL_JUNG = {
        "а": 0,   # ㅏ
        "е": 5,   # ㅔ
        "ё": 12,  # ㅛ
        "и": 20,  # ㅣ
        "о": 8,   # ㅗ
        "у": 13,  # ㅜ
        "ы": 18,  # ㅡ
        "э": 5,   # ㅔ
        "ю": 17,  # ㅠ
        "я": 2,   # ㅑ
    }
    CHOSEONG_LIST = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
    CHOSEONG_IDX = {c: i for i, c in enumerate(CHOSEONG_LIST)}

    def compose(cho: str, jung_idx: int, jong_idx: int = 0) -> str:
        return chr(0xAC00 + CHOSEONG_IDX[cho] * 588 + jung_idx * 28 + jong_idx)

    CONS_SOLO_FINAL = {
        "б": "쁘", "в": "프", "г": "끄", "д": "뜨", "ж": "쉬", "з": "스",
        "й": "이", "к": "끄", "л": "ㄹ", "м": "ㅁ", "н": "ㄴ", "п": "쁘",
        "р": "르", "с": "스", "т": "뜨", "ф": "프", "х": "흐", "ц": "쯔",
        "ч": "치", "ш": "쉬", "щ": "쉬",
    }
    CONS_SOLO_MID = {
        "б": "브", "в": "브", "г": "그", "д": "드", "ж": "즈", "з": "즈",
        "й": "이", "к": "끄", "л": "ㄹ", "м": "ㅁ", "н": "ㄴ", "п": "쁘",
        "р": "르", "с": "스", "т": "뜨", "ф": "프", "х": "흐", "ц": "쯔",
        "ч": "치", "ш": "쉬", "щ": "쉬",
    }
    JONG_MAP = {"ㄴ": 4, "ㄹ": 8, "ㅁ": 16}

    out: list[str] = []
    i = 0
    n = len(w)
    while i < n:
        ch = w[i]
        if ch in {"-", "ъ", "ь"}:
            i += 1
            continue

        if ch in VOWELS:
            v = ch
            if v == "о" and stress_idx != -1 and i != stress_idx:
                v = "а"
            out.append(VOWEL_SOLO[v])
            i += 1
            continue

        if ch == "й":
            out.append("이")
            i += 1
            continue

        # Consonant followed by vowel
        if ch in CONS_INITIAL and i + 1 < n and w[i + 1] in VOWELS:
            v = w[i + 1]
            v_idx = i + 1
            if v == "о" and stress_idx != -1 and v_idx != stress_idx:
                v = "а"
            cho = CONS_INITIAL[ch]
            if ch in {"ш", "щ"} and v == "и":
                out.append("쉬")
            elif ch in {"ж", "ш"} and v == "е":
                out.append(compose(cho, 5))
            else:
                out.append(compose(cho, VOWEL_JUNG[v]))
            i += 2
            continue

        # Standalone consonant (coda or cluster)
        is_end = i == n - 1 or (i == n - 2 and w[i + 1] in {"ь", "ъ"})
        # Attach н/л/м as Hangul batchim to preceding open syllable when clean
        if ch in {"н", "л", "м"} and out:
            prev = out[-1]
            code = ord(prev[-1])
            if 0xAC00 <= code <= 0xD7A3 and (code - 0xAC00) % 28 == 0:
                jong = JONG_MAP[CONS_INITIAL[ch]]
                out[-1] = prev[:-1] + chr(code + jong)
                i += 1
                continue

        solo_map = CONS_SOLO_FINAL if is_end else CONS_SOLO_MID
        sym = solo_map.get(ch, "")
        if sym in {"ㄹ", "ㅁ", "ㄴ"}:
            sym = {"ㄹ": "르", "ㅁ": "므", "ㄴ": "느"}[sym]
        if sym:
            out.append(sym)
        i += 1

    return "".join(out)


def load_tsv_file(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for line_no, raw in enumerate(reader, start=2):
            if not raw:
                continue
            ru = (raw.get("ru") or "").strip()
            if not ru or ru.startswith("#"):
                continue
            if LATIN_RE.search(ru):
                raise ValueError(f"{path.name}:{line_no} contains Latin character in Russian word: {ru!r}")

            lower = ru.lower()
            bad = [c for c in lower if c not in ALLOWED_WORD_CHARS]
            if bad:
                raise ValueError(f"{path.name}:{line_no} invalid char {bad!r} in word {ru!r}")

            stress_raw = (raw.get("stress") or "").strip()
            stress, stress_idx = validate_stress(ru, stress_raw)
            ko = (raw.get("ko") or "").strip()
            if not ko:
                raise ValueError(f"{path.name}:{line_no} missing Korean meaning for {ru!r}")

            pron = (raw.get("pron") or "").strip()
            if not pron:
                pron = russian_to_korean_pron(ru, stress_idx)

            pos = (raw.get("pos") or "명사").strip()
            level = (raw.get("level") or "A1").strip().upper()
            if level not in {"A1", "A2", "B1", "B2"}:
                level = "A2"

            raw_tags = (raw.get("tags") or "").strip()
            tags = [t.strip() for t in raw_tags.split(",") if t.strip()]

            rows.append(
                {
                    "ru": ru,
                    "stress": stress,
                    "stressIdx": stress_idx,
                    "ko": ko,
                    "pron": pron,
                    "pos": pos,
                    "level": level,
                    "tags": tags,
                    "stage": compute_min_stage(ru),
                }
            )
    return rows


def load_sentences_tsv(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for line_no, raw in enumerate(reader, start=2):
            if not raw:
                continue
            ru = (raw.get("ru") or "").strip()
            if not ru or ru.startswith("#"):
                continue
            if LATIN_RE.search(ru):
                raise ValueError(f"{path.name}:{line_no} contains Latin char in sentence: {ru!r}")
            bad = [c for c in ru.lower() if c not in ALLOWED_SENTENCE_CHARS]
            if bad:
                raise ValueError(f"{path.name}:{line_no} invalid char {bad!r} in sentence {ru!r}")
            ko = (raw.get("ko") or "").strip()
            pron = (raw.get("pron") or "").strip() or russian_to_korean_pron(ru)
            rows.append({"ru": ru, "ko": ko, "pron": pron})
    return rows


def load_kaikki_jsonl(
    path: Path,
    limit: int = 500,
    only_stages: set[int] | None = None,
) -> list[dict[str, Any]]:
    """
    Optional open-corpus ingestion for kaikki.org Russian Wiktionary JSONL dumps.
    Extracts canonical stressed forms, POS, and English/Korean glosses.
    """
    pos_map = {
        "noun": "명사",
        "verb": "동사",
        "adj": "형용사",
        "adv": "부사",
        "pron": "대명사",
        "num": "수사",
        "prep": "전치사",
        "conj": "접속사",
        "intj": "표현",
    }
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if len(rows) >= limit:
                break
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            word = (obj.get("word") or "").strip().lower()
            if not word or len(word) < 2 or len(word) > 16:
                continue
            if word in seen or any(c not in ALL_CYRILLIC_LOWER for c in word):
                continue

            stage = compute_min_stage(word)
            if only_stages and stage not in only_stages:
                continue

            # Find stressed canonical form if present
            stress = word
            for form in obj.get("forms") or []:
                if "canonical" in (form.get("tags") or []):
                    cand = (form.get("form") or "").strip().lower()
                    if cand.replace(COMBINING_ACUTE, "") == word:
                        stress = cand
                        break

            # Extract first short gloss
            gloss = ""
            for sense in obj.get("senses") or []:
                glosses = sense.get("glosses") or []
                if glosses:
                    gloss = glosses[0].strip()
                    break
            if not gloss:
                continue

            stress, stress_idx = validate_stress(word, stress)
            pos = pos_map.get(obj.get("pos", ""), "명사")
            seen.add(word)
            rows.append(
                {
                    "ru": word,
                    "stress": stress,
                    "stressIdx": stress_idx,
                    "ko": gloss[:60],
                    "pron": russian_to_korean_pron(word, stress_idx),
                    "pos": pos,
                    "level": "B1",
                    "tags": ["corpus"],
                    "stage": stage,
                }
            )
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Russian ЙЦУКЕН vocabulary data files.")
    parser.add_argument("--sources-dir", type=Path, default=Path("data/sources"))
    parser.add_argument("--sentences-tsv", type=Path, default=Path("data/sentences.tsv"))
    parser.add_argument("--add-tsv", type=Path, action="append", default=[])
    parser.add_argument("--kaikki", type=Path, default=None)
    parser.add_argument("--kaikki-limit", type=int, default=500)
    parser.add_argument("--kaikki-stages", type=str, default="", help="Comma-separated stages, e.g. 1,2")
    parser.add_argument("--out-json", type=Path, default=Path("data/words.json"))
    parser.add_argument("--out-js", type=Path, default=Path("data/words.js"))
    args = parser.parse_args()

    all_raw: list[dict[str, Any]] = []
    if args.sources_dir.exists():
        for tsv in sorted(args.sources_dir.glob("*.tsv")):
            all_raw.extend(load_tsv_file(tsv))

    for extra in args.add_tsv:
        all_raw.extend(load_tsv_file(extra))

    if args.kaikki:
        stage_filter = {int(s) for s in args.kaikki_stages.split(",") if s.strip()} if args.kaikki_stages else None
        all_raw.extend(load_kaikki_jsonl(args.kaikki, limit=args.kaikki_limit, only_stages=stage_filter))

    # Deduplicate by lowercase ru while merging tags
    deduped: list[dict[str, Any]] = []
    by_ru: dict[str, dict[str, Any]] = {}
    level_rank = {"A1": 0, "A2": 1, "B1": 2, "B2": 3}

    for entry in all_raw:
        key = entry["ru"].lower()
        if key in by_ru:
            existing = by_ru[key]
            for tag in entry["tags"]:
                if tag not in existing["tags"]:
                    existing["tags"].append(tag)
            if level_rank[entry["level"]] < level_rank[existing["level"]]:
                existing["level"] = entry["level"]
            if existing["stressIdx"] == -1 and entry["stressIdx"] != -1:
                existing["stress"] = entry["stress"]
                existing["stressIdx"] = entry["stressIdx"]
            continue
        by_ru[key] = entry
        deduped.append(entry)

    # Sort primarily by CEFR level (A1 -> A2 -> B1), preserving curated priority order inside each level
    deduped.sort(key=lambda x: level_rank.get(x["level"], 9))
    for idx, entry in enumerate(deduped, start=1):
        entry["freq"] = idx

    sentences = load_sentences_tsv(args.sentences_tsv)

    # Write JSON & browser JS bundle
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "meta": {
            "totalWords": len(deduped),
            "totalSentences": len(sentences),
        },
        "words": deduped,
        "sentences": sentences,
    }
    args.out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    js_content = (
        "// Auto-generated by scripts/build_words.py — do not edit by hand.\n"
        f"window.RUSSIAN_WORD_BANK = {json.dumps(deduped, ensure_ascii=False, separators=(',', ':'))};\n"
        f"window.RUSSIAN_SENTENCES = {json.dumps(sentences, ensure_ascii=False, separators=(',', ':'))};\n"
    )
    args.out_js.write_text(js_content, encoding="utf-8")

    # Summary stats
    stage_counts = Counter(w["stage"] for w in deduped)
    level_counts = Counter(w["level"] for w in deduped)
    pos_counts = Counter(w["pos"] for w in deduped)
    tag_counts = Counter(t for w in deduped for t in w["tags"])

    print(f"Built {len(deduped)} unique words and {len(sentences)} sentences.")
    print("  By stage (exact minStage):", dict(sorted(stage_counts.items())))
    cum = 0
    for st in range(1, 6):
        cum += stage_counts[st]
        print(f"    Stage {st} cumulative available: {cum}")
    print("  By level:", dict(sorted(level_counts.items())))
    print("  By POS:", dict(pos_counts.most_common()))
    print("  By tag:", dict(tag_counts.most_common()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
