#!/usr/bin/env python3
"""
Multi-layout & multi-locale vocabulary builder and validator.

Builds separated language-neutral word cores and per-UI-locale translation/pronunciation
packs for zero-CORS static hosting (GitHub Pages & local file://):
  - data/<lang>/words.js      (window.TARGET_WORD_CORES[<lang>])
  - data/<lang>/loc.<ui>.js   (window.TARGET_LOCS['<lang>:<ui>'])
  - data/words.json           (consolidated Russian JSON export)

Supported target languages: ru (Russian), uk (Ukrainian), el (Modern Greek)
Supported UI locales: ko (Korean), en (English), ru (Russian)

Usage:
  python3 scripts/build_words.py --check
  python3 scripts/build_words.py --add-tsv my_ru_words.tsv
  python3 scripts/build_words.py --kaikki kaikki-ru.jsonl --kaikki-stages 1,2 --kaikki-limit 500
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

COMBINING_ACUTE = "\u0301"
LATIN_RE = re.compile(r"[A-Za-z]")

POS_NORMALIZE = {
    "명사": "noun", "noun": "noun",
    "동사": "verb", "verb": "verb",
    "형용사": "adj", "adj": "adj", "adjective": "adj",
    "부사": "adv", "adv": "adv", "adverb": "adv",
    "대명사": "pron", "pron": "pron", "pronoun": "pron",
    "수사": "num", "num": "num", "numeral": "num",
    "전치사": "prep", "prep": "prep", "preposition": "prep",
    "접속사": "conj", "conj": "conj", "conjunction": "conj",
    "표현": "phrase", "phrase": "phrase", "intj": "phrase",
}

TARGET_CONFIGS: dict[str, dict[str, Any]] = {
    "ru": {
        "alphabet": set("абвгдеёжзийклмнопрстуфхцчшщъыьэюя"),
        "extra_word_chars": {" ", "-"},
        "extra_sent_chars": {" ", "-", ".", ",", "?", "!", ":", ";", '"', "(", ")"},
        "stages": [
            (1, "фывапролдж"),
            (2, "укенгз"),
            (3, "ячсмит"),
            (4, "йцшщхъ"),
            (5, "ьбюэё"),
        ],
    },
    "uk": {
        "alphabet": set("абвгґдеєжзиіїйклмнопрстуфхцчшщьюя"),
        "extra_word_chars": {" ", "-", "'"},
        "extra_sent_chars": {" ", "-", "'", ".", ",", "?", "!", ":", ";", '"', "(", ")"},
        "stages": [
            (1, "фівапролдж"),
            (2, "укенгз"),
            (3, "ячсмит"),
            (4, "йцшщхї"),
            (5, "ьбюєґ'"),
        ],
    },
    "el": {
        "alphabet": set("αβγδεζηθικλμνξοπρσςτυφχψω"),
        "extra_word_chars": {" ", "-"},
        "extra_sent_chars": {" ", "-", ".", ",", ";", "?", "!", ":", '"', "(", ")"},
        "stages": [
            (1, "ασδφγηξκλ"),
            (2, "ερτιοπ"),
            (3, "νμυς"),
            (4, "θωβ"),
            (5, "ζχψ"),
        ],
    },
}

GREEK_STRIP_MAP = str.maketrans({
    "ά": "α", "έ": "ε", "ή": "η", "ί": "ι", "ό": "ο", "ύ": "υ", "ώ": "ω",
    "ϊ": "ι", "ϋ": "υ", "ΐ": "ι", "ΰ": "υ",
    "Ά": "Α", "Έ": "Ε", "Ή": "Η", "Ί": "Ι", "Ό": "Ο", "Ύ": "Υ", "Ώ": "Ω",
    "Ϊ": "Ι", "Ϋ": "Υ",
})


def strip_diacritics(text: str, lang: str) -> str:
    if lang == "el":
        return text.translate(GREEK_STRIP_MAP).replace(COMBINING_ACUTE, "")
    return text.replace(COMBINING_ACUTE, "")


def compute_min_stage(word: str, lang: str) -> int:
    cfg = TARGET_CONFIGS[lang]
    letters = {ch for ch in word.lower() if ch in cfg["alphabet"] or (lang == "uk" and ch == "'")}
    acc: set[str] = set()
    for stage_num, chars in cfg["stages"]:
        acc |= set(chars)
        if letters.issubset(acc):
            return stage_num
    return 5


def validate_stress(word: str, stress: str, lang: str) -> tuple[str, int]:
    stress = (stress or "").strip()
    if not stress:
        yo = word.lower().find("ё") if lang == "ru" else -1
        return (word, yo)

    stripped = strip_diacritics(stress, lang)
    if stripped != word:
        raise ValueError(f"[{lang}] Stress mismatch: word={word!r}, stress={stress!r}, stripped={stripped!r}")

    if lang == "el":
        stress_idx = -1
        for i, ch in enumerate(stress):
            if ch in "άέήίόύώΐΰΆΈΉΊΌΎΏ":
                stress_idx = i
        return (stress, stress_idx)

    stress_idx = -1
    plain_pos = 0
    for ch in stress:
        if ch == COMBINING_ACUTE:
            stress_idx = plain_pos - 1
        else:
            plain_pos += 1
    if stress_idx == -1 and lang == "ru":
        yo = word.lower().find("ё")
        if yo != -1:
            stress_idx = yo
    return (stress, stress_idx)


# ------------------------------------------------------------------
# Phonetic Helpers (Russian -> Korean, Russian -> Latin)
# ------------------------------------------------------------------
RU_VOWELS = set("аеёиоуыэюя")
RU_LATIN_IRREGULAR = {
    "что": "shto",
    "сегодня": "si-VOD-nya",
    "пожалуйста": "pa-ZHA-lu-sta",
    "здравствуйте": "ZDRA-stvuy-tye",
    "здравствуй": "ZDRA-stvuy",
    "конечно": "ka-NYESH-na",
    "солнце": "SON-tse",
    "сердце": "SYER-tse",
    "счастье": "SHCHA-stye",
    "счастливый": "shcha-SLI-vy",
    "чувство": "CHU-stva",
    "чувствовать": "CHU-stva-vat'",
    "мужчина": "mu-SHCHI-na",
    "дождь": "dosht'",
    "счёт": "shchyot",
    "его": "yi-VO",
    "её": "yi-YO",
    "всего": "fsi-VO",
    "ничего": "ni-chi-VO",
    "хорошо": "kha-ra-SHO",
    "спасибо": "spa-SI-ba",
    "привет": "pri-VYET",
    "поздно": "POZ-na",
    "праздник": "PRAZ-nik",
    "лестница": "LYES-ni-tsa",
    "честный": "CHES-ny",
    "известный": "iz-VYES-ny",
    "грустный": "GRUS-ny",
    "местный": "MYES-ny",
    "окрестность": "a-KRYE-snast'",
}


def russian_to_latin_pron(word: str, stress_idx: int = -1) -> str:
    parts = word.strip().split()
    if len(parts) > 1:
        return " ".join(russian_to_latin_pron(p, -1) for p in parts)
    w = word.lower().strip()
    if not w:
        return ""
    if w in RU_LATIN_IRREGULAR:
        return RU_LATIN_IRREGULAR[w]

    if stress_idx < 0:
        yo = w.find("ё")
        if yo != -1:
            stress_idx = yo
        else:
            vpos = [i for i, c in enumerate(w) if c in RU_VOWELS]
            if len(vpos) == 1:
                stress_idx = vpos[0]

    # Simple readable phonetic romanization highlighting stressed vowel
    mapping = {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "ye", "ё": "yo",
        "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
        "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
        "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
        "ъ": "", "ы": "y", "ь": "'", "э": "e", "ю": "yu", "я": "ya", "-": "-",
    }
    devoice = {"б": "p", "в": "f", "г": "k", "д": "t", "ж": "sh", "з": "s"}
    out: list[str] = []
    n = len(w)
    i = 0
    while i < n:
        ch = w[i]
        # Handle -ться / -тся -> -tsa
        if w[i:] in {"тся", "ться"}:
            out.append("tsa")
            break
        # Unstressed о -> a (akan'ye)
        if ch == "о" and stress_idx != -1 and i != stress_idx:
            piece = "a"
        elif ch == "е" and i > 0 and w[i - 1] not in RU_VOWELS and w[i - 1] not in {"ь", "ъ", "-"}:
            piece = "e" if w[i - 1] in {"ж", "ш", "ц"} else "ye"
        elif i == n - 1 and ch in devoice:
            piece = devoice[ch]
        else:
            piece = mapping.get(ch, ch)

        if i == stress_idx and piece:
            piece = piece.upper()
        out.append(piece)
        i += 1
    return "".join(out)


def russian_to_korean_pron(ru: str, stress_idx: int = -1) -> str:
    words = ru.strip().split()
    if len(words) > 1:
        return " ".join(russian_to_korean_pron(w, -1) for w in words)
    w = ru.lower().strip()
    if not w:
        return ""
    if stress_idx < 0:
        yo = w.find("ё")
        if yo != -1:
            stress_idx = yo
        else:
            vpos = [i for i, c in enumerate(w) if c in RU_VOWELS]
            if len(vpos) == 1:
                stress_idx = vpos[0]

    CONS_INITIAL = {
        "б": "ㅂ", "в": "ㅂ", "г": "ㄱ", "д": "ㄷ", "ж": "ㅈ", "з": "ㅈ",
        "к": "ㄲ", "л": "ㄹ", "м": "ㅁ", "н": "ㄴ", "п": "ㅃ", "р": "ㄹ",
        "с": "ㅅ", "т": "ㄸ", "ф": "ㅍ", "х": "ㅎ", "ц": "ㅉ", "ч": "ㅊ",
        "ш": "ㅅ", "щ": "ㅅ",
    }
    VOWEL_SOLO = {"а": "아", "е": "예", "ё": "요", "и": "이", "о": "오", "у": "우", "ы": "으이", "э": "에", "ю": "유", "я": "야"}
    VOWEL_JUNG = {"а": 0, "е": 5, "ё": 12, "и": 20, "о": 8, "у": 13, "ы": 18, "э": 5, "ю": 17, "я": 2}
    CHOSEONG_IDX = {c: i for i, c in enumerate("ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ")}
    compose = lambda cho, jung: chr(0xAC00 + CHOSEONG_IDX[cho] * 588 + jung * 28)
    SOLO_FINAL = {"б": "쁘", "в": "프", "г": "끄", "д": "뜨", "ж": "쉬", "з": "스", "й": "이", "к": "끄", "л": "르", "м": "므", "н": "느", "п": "쁘", "р": "르", "с": "스", "т": "뜨", "ф": "프", "х": "흐", "ц": "쯔", "ч": "치", "ш": "쉬", "щ": "쉬"}
    SOLO_MID = {"б": "브", "в": "브", "г": "그", "д": "드", "ж": "즈", "з": "즈", "й": "이", "к": "끄", "л": "르", "м": "므", "н": "느", "п": "쁘", "р": "르", "с": "스", "т": "뜨", "ф": "프", "х": "흐", "ц": "쯔", "ч": "치", "ш": "쉬", "щ": "쉬"}
    JONG_MAP = {"ㄴ": 4, "ㄹ": 8, "ㅁ": 16}

    out: list[str] = []
    i = 0
    n = len(w)
    while i < n:
        ch = w[i]
        if ch in {"-", "ъ", "ь"}:
            i += 1
            continue
        if ch in RU_VOWELS:
            v = "а" if (ch == "о" and stress_idx != -1 and i != stress_idx) else ch
            out.append(VOWEL_SOLO[v])
            i += 1
            continue
        if ch == "й":
            out.append("이")
            i += 1
            continue
        if ch in CONS_INITIAL and i + 1 < n and w[i + 1] in RU_VOWELS:
            v_idx = i + 1
            v = "а" if (w[v_idx] == "о" and stress_idx != -1 and v_idx != stress_idx) else w[v_idx]
            if ch in {"ш", "щ"} and v == "и":
                out.append("쉬")
            else:
                out.append(compose(CONS_INITIAL[ch], VOWEL_JUNG[v]))
            i += 2
            continue
        is_end = i == n - 1 or (i == n - 2 and w[i + 1] in {"ь", "ъ"})
        if ch in {"н", "л", "м"} and out:
            prev = out[-1]
            code = ord(prev[-1])
            if 0xAC00 <= code <= 0xD7A3 and (code - 0xAC00) % 28 == 0:
                out[-1] = prev[:-1] + chr(code + JONG_MAP[CONS_INITIAL[ch]])
                i += 1
                continue
        sym = (SOLO_FINAL if is_end else SOLO_MID).get(ch, "")
        if sym:
            out.append(sym)
        i += 1
    return "".join(out)


# ------------------------------------------------------------------
# Loaders
# ------------------------------------------------------------------
def load_ru_sources(sources_dir: Path, extra_tsvs: list[Path]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    files = sorted(sources_dir.glob("*.tsv")) if sources_dir.exists() else []
    files.extend(extra_tsvs)
    cfg = TARGET_CONFIGS["ru"]
    allowed = cfg["alphabet"] | cfg["extra_word_chars"]

    for path in files:
        with path.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter="\t")
            for line_no, raw in enumerate(reader, start=2):
                if not raw:
                    continue
                ru = (raw.get("ru") or "").strip()
                if not ru or ru.startswith("#"):
                    continue
                if LATIN_RE.search(ru):
                    raise ValueError(f"{path.name}:{line_no} Latin char in Russian word: {ru!r}")
                bad = [c for c in ru.lower() if c not in allowed]
                if bad:
                    raise ValueError(f"{path.name}:{line_no} invalid char {bad!r} in {ru!r}")

                stress, stress_idx = validate_stress(ru, raw.get("stress") or "", "ru")
                ko = (raw.get("ko") or "").strip()
                if not ko:
                    raise ValueError(f"{path.name}:{line_no} missing ko for {ru!r}")
                pron_ko = (raw.get("pron") or "").strip() or russian_to_korean_pron(ru, stress_idx)
                pos = POS_NORMALIZE.get((raw.get("pos") or "noun").strip(), "noun")
                level = (raw.get("level") or "A1").strip().upper()
                if level not in {"A1", "A2", "B1", "B2"}:
                    level = "A2"
                tags = [t.strip() for t in (raw.get("tags") or "").split(",") if t.strip()]

                rows.append({
                    "word": ru,
                    "stress": stress,
                    "stressIdx": stress_idx,
                    "pos": pos,
                    "level": level,
                    "tags": tags,
                    "stage": compute_min_stage(ru, "ru"),
                    "mean_ko": ko,
                    "pron_ko": pron_ko,
                })
    return rows


def load_key_value_tsv(path: Path, key_col: str, val_col: str, val2_col: str | None = None) -> dict[str, tuple[str, str]]:
    out: dict[str, tuple[str, str]] = {}
    if not path.exists():
        return out
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for raw in reader:
            if not raw:
                continue
            k = (raw.get(key_col) or "").strip().lower()
            if not k or k.startswith("#"):
                continue
            v1 = (raw.get(val_col) or "").strip()
            v2 = (raw.get(val2_col) or "").strip() if val2_col else ""
            if v1:
                out[k] = (v1, v2)
    return out


def load_multilang_tsv(path: Path, lang: str) -> list[dict[str, Any]]:
    """Load unified multilingual TSV (word, stress, ko, pron_ko, en, pron_en, ru, pos, level, tags)."""
    if not path.exists():
        return []
    cfg = TARGET_CONFIGS[lang]
    allowed = cfg["alphabet"] | cfg["extra_word_chars"]
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for line_no, raw in enumerate(reader, start=2):
            if not raw:
                continue
            word = (raw.get("word") or "").strip()
            if not word or word.startswith("#"):
                continue
            if LATIN_RE.search(word):
                raise ValueError(f"{path.name}:{line_no} Latin char in {lang} word: {word!r}")
            bad = [c for c in word.lower() if c not in allowed]
            if bad:
                raise ValueError(f"{path.name}:{line_no} invalid char {bad!r} in {word!r}")

            stress, stress_idx = validate_stress(word, raw.get("stress") or "", lang)
            pos = POS_NORMALIZE.get((raw.get("pos") or "noun").strip(), "noun")
            level = (raw.get("level") or "A1").strip().upper()
            tags = [t.strip() for t in (raw.get("tags") or "").split(",") if t.strip()]

            rows.append({
                "word": word,
                "stress": stress,
                "stressIdx": stress_idx,
                "pos": pos,
                "level": level,
                "tags": tags,
                "stage": compute_min_stage(word, lang),
                "mean_ko": (raw.get("ko") or "").strip(),
                "pron_ko": (raw.get("pron_ko") or "").strip(),
                "mean_en": (raw.get("en") or "").strip(),
                "pron_en": (raw.get("pron_en") or "").strip(),
                "mean_ru": (raw.get("ru") or "").strip(),
                "pron_ru": (raw.get("pron_ru") or "").strip(),
            })
    return rows


def load_sentences(path: Path, lang: str, en_map: dict[str, tuple[str, str]] | None = None) -> dict[str, list[dict[str, str]]]:
    res: dict[str, list[dict[str, str]]] = {"ko": [], "en": [], "ru": []}
    if not path.exists():
        return res
    cfg = TARGET_CONFIGS[lang]
    allowed = cfg["alphabet"] | cfg["extra_sent_chars"] | set("0123456789")
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for line_no, raw in enumerate(reader, start=2):
            if not raw:
                continue
            raw_word = (raw.get("word") or raw.get("ru") or "").strip()
            if not raw_word or raw_word.startswith("#"):
                continue
            stress = (raw.get("stress") or raw_word).strip()
            plain = strip_diacritics(raw_word, lang)
            bad = [c for c in plain.lower() if c not in allowed]
            if bad:
                raise ValueError(f"{path.name}:{line_no} invalid char {bad!r} in sentence {plain!r}")

            ko = (raw.get("ko") or "").strip()
            pron_ko = (raw.get("pron_ko") or raw.get("pron") or "").strip()
            en = (raw.get("en") or "").strip()
            pron_en = (raw.get("pron_en") or "").strip()
            ru_tr = (raw.get("ru_tr") or "").strip()

            if lang == "ru" and en_map:
                hit = en_map.get(plain.lower())
                if hit:
                    en = en or hit[0]
                    pron_en = pron_en or hit[1]
                if not pron_en:
                    pron_en = russian_to_latin_pron(plain)

            res["ko"].append({"word": plain, "stress": stress, "mean": ko, "pron": pron_ko})
            res["en"].append({"word": plain, "stress": stress, "mean": en or ko, "pron": pron_en})
            res["ru"].append({"word": plain, "stress": stress, "mean": ru_tr if lang != "ru" else "", "pron": ""})
    return res


def dedupe_and_sort(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    level_rank = {"A1": 0, "A2": 1, "B1": 2, "B2": 3}
    deduped: list[dict[str, Any]] = []
    by_word: dict[str, dict[str, Any]] = {}
    for entry in rows:
        key = entry["word"].lower()
        if key in by_word:
            ex = by_word[key]
            for tag in entry["tags"]:
                if tag not in ex["tags"]:
                    ex["tags"].append(tag)
            if level_rank.get(entry["level"], 9) < level_rank.get(ex["level"], 9):
                ex["level"] = entry["level"]
            if ex["stressIdx"] == -1 and entry["stressIdx"] != -1:
                ex["stress"] = entry["stress"]
                ex["stressIdx"] = entry["stressIdx"]
            continue
        by_word[key] = entry
        deduped.append(entry)

    deduped.sort(key=lambda x: level_rank.get(x["level"], 9))
    for i, entry in enumerate(deduped, start=1):
        entry["freq"] = i
    return deduped


def write_target_bundle(
    out_dir: Path,
    lang: str,
    entries: list[dict[str, Any]],
    sentences_by_ui: dict[str, list[dict[str, str]]],
    check_strict: bool,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    core = [
        {
            "word": e["word"],
            "stress": e["stress"],
            "pos": e["pos"],
            "level": e["level"],
            "tags": e["tags"],
            "stage": e["stage"],
            "freq": e["freq"],
        }
        for e in entries
    ]
    core_js = (
        f"// Auto-generated by scripts/build_words.py ({lang} core)\n"
        "window.TARGET_WORD_CORES = window.TARGET_WORD_CORES || {};\n"
        f"window.TARGET_WORD_CORES['{lang}'] = {json.dumps(core, ensure_ascii=False, separators=(',', ':'))};\n"
    )
    (out_dir / "words.js").write_text(core_js, encoding="utf-8")

    missing_en = []
    missing_ko = []
    for ui in ("ko", "en", "ru"):
        meanings: dict[str, str] = {}
        prons: dict[str, str] = {}
        for e in entries:
            k = e["word"].lower()
            if ui == "ko":
                m = e.get("mean_ko", "")
                p = e.get("pron_ko", "")
                if not m:
                    missing_ko.append(e["word"])
                meanings[k] = m
                prons[k] = p
            elif ui == "en":
                m = e.get("mean_en", "")
                p = e.get("pron_en", "")
                if not m:
                    missing_en.append(e["word"])
                meanings[k] = m or e.get("mean_ko", "")
                prons[k] = p
            else:
                # Russian UI: for Russian target = immersion (no translation crutch); for uk/el = Russian translation
                meanings[k] = "" if lang == "ru" else (e.get("mean_ru", "") or e.get("mean_en", ""))
                prons[k] = "" if lang == "ru" else e.get("pron_ru", "")

        loc_payload = {
            "meanings": meanings,
            "prons": prons,
            "sentences": sentences_by_ui.get(ui, []),
        }
        loc_js = (
            f"// Auto-generated by scripts/build_words.py ({lang}:{ui})\n"
            "window.TARGET_LOCS = window.TARGET_LOCS || {};\n"
            f"window.TARGET_LOCS['{lang}:{ui}'] = {json.dumps(loc_payload, ensure_ascii=False, separators=(',', ':'))};\n"
        )
        (out_dir / f"loc.{ui}.js").write_text(loc_js, encoding="utf-8")

    if check_strict and (missing_ko or missing_en):
        print(f"ERROR [{lang}]: missing ko={len(missing_ko)} ({missing_ko[:8]}), missing en={len(missing_en)} ({missing_en[:8]})", file=sys.stderr)
        sys.exit(1)

    st_counts = Counter(e["stage"] for e in entries)
    print(f"[{lang}] Built {len(entries)} words, {len(sentences_by_ui['ko'])} sentences | stages={dict(sorted(st_counts.items()))} | missing_en={len(missing_en)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build multi-layout & multi-locale vocabulary bundles.")
    parser.add_argument("--sources-dir", type=Path, default=Path("data/sources"))
    parser.add_argument("--add-tsv", type=Path, action="append", default=[])
    parser.add_argument("--check", action="store_true", help="Fail if any word is missing ko or en translation")
    args = parser.parse_args()

    # 1. Russian (ru)
    ru_rows = dedupe_and_sort(load_ru_sources(args.sources_dir, args.add_tsv))
    ru_en_map = load_key_value_tsv(Path("data/locales_src/ru_en.tsv"), "ru", "en", "pron_en")
    for e in ru_rows:
        hit = ru_en_map.get(e["word"].lower())
        if hit:
            e["mean_en"] = hit[0]
            e["pron_en"] = hit[1] or russian_to_latin_pron(e["word"], e["stressIdx"])
        else:
            e["mean_en"] = ""
            e["pron_en"] = russian_to_latin_pron(e["word"], e["stressIdx"])

    ru_sent_en_map = load_key_value_tsv(Path("data/locales_src/ru_sentences_en.tsv"), "ru", "en", "pron_en")
    ru_sents = load_sentences(Path("data/sentences.tsv"), "ru", ru_sent_en_map)
    write_target_bundle(Path("data/ru"), "ru", ru_rows, ru_sents, args.check)

    # Maintain consolidated data/words.json for tooling
    json_payload = {
        "meta": {"totalWords": len(ru_rows), "totalSentences": len(ru_sents["ko"])},
        "words": [
            {
                "ru": e["word"], "stress": e["stress"], "ko": e["mean_ko"], "en": e["mean_en"],
                "pron_ko": e["pron_ko"], "pron_en": e["pron_en"],
                "pos": e["pos"], "level": e["level"], "tags": e["tags"], "stage": e["stage"], "freq": e["freq"],
            }
            for e in ru_rows
        ],
        "sentences": ru_sents["ko"],
    }
    Path("data/words.json").write_text(json.dumps(json_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 2. Ukrainian (uk)
    uk_tsv = args.sources_dir / "uk" / "words.tsv"
    if uk_tsv.exists():
        uk_rows = dedupe_and_sort(load_multilang_tsv(uk_tsv, "uk"))
        uk_sents = load_sentences(args.sources_dir / "uk" / "sentences.tsv", "uk")
        write_target_bundle(Path("data/uk"), "uk", uk_rows, uk_sents, args.check)

    # 3. Modern Greek (el)
    el_tsv = args.sources_dir / "el" / "words.tsv"
    if el_tsv.exists():
        el_rows = dedupe_and_sort(load_multilang_tsv(el_tsv, "el"))
        el_sents = load_sentences(args.sources_dir / "el" / "sentences.tsv", "el")
        write_target_bundle(Path("data/el"), "el", el_rows, el_sents, args.check)

    return 0


if __name__ == "__main__":
    sys.exit(main())
