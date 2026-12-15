#!/usr/bin/env python3
"""
Multi-layout & multi-locale vocabulary builder and validator.

Builds separated language-neutral word cores and per-UI-locale translation/pronunciation
packs for zero-CORS static hosting (GitHub Pages & local file://):
  - data/<lang>/words.js      (window.TARGET_WORD_CORES[<lang>])
  - data/<lang>/loc.<ui>.js   (window.TARGET_LOCS['<lang>:<ui>'])
  - data/words.json           (consolidated Russian JSON export)

Supported target languages: ru (Russian), uk (Ukrainian), el (Modern Greek)
Supported UI locales: ko, en, ru, ja, zh-CN, zh-TW, es, fr, de

Usage:
  python3 scripts/build_words.py --check
  python3 scripts/build_words.py --add-tsv my_ru_words.tsv
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

COMBINING_ACUTE = "\u0301"
LATIN_RE = re.compile(r"[A-Za-z]")

ALL_UI_LOCALES = ("ko", "en", "ru", "ja", "zh-CN", "zh-TW", "es", "fr", "de")
EXTRA_UI_LOCALES = ("ja", "zh-CN", "zh-TW", "es", "fr", "de")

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
# Phonetic Helpers (Russian -> Korean, Latin, Katakana; UK/EL -> Katakana)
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
        if w[i:] in {"тся", "ться"}:
            out.append("tsa")
            break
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
# Japanese Katakana Pronunciation Engines (RU / UK / EL)
# ------------------------------------------------------------------
RU_KANA_IRREGULAR = {
    "что": "シトー",
    "сегодня": "スィヴォードニャ",
    "пожалуйста": "パジャールスタ",
    "здравствуйте": "ズドラーストヴイチェ",
    "здравствуй": "ズドラーストヴイ",
    "конечно": "カネーシナ",
    "солнце": "ソンツェ",
    "сердце": "セールツェ",
    "счастье": "シチャースチエ",
    "счастливый": "シチャスリーヴィ",
    "чувство": "チューストヴァ",
    "чувствовать": "チューストヴァヴァチ",
    "мужчина": "ムシチーナ",
    "дождь": "ドーシチ",
    "счёт": "シチョート",
    "его": "イヴォー",
    "её": "イヨー",
    "всего": "フスィヴォー",
    "ничего": "ニチヴォー",
    "хорошо": "ハラショー",
    "спасибо": "スパスィーバ",
    "привет": "プリヴェート",
    "поздно": "ポーズナ",
    "праздник": "プラーズニク",
    "лестница": "レースニツァ",
    "честный": "チェースヌイ",
    "известный": "イズヴェースヌイ",
    "грустный": "グルースヌイ",
    "местный": "メースヌイ",
    "окрестность": "アクレースナスチ",
    "россия": "ラッスィーヤ",
    "москва": "マスクヴァー",
    "русский": "ルースキー",
    "молоко": "マラコー",
    "вода": "ヴァダー",
    "город": "ゴーラト",
    "человек": "チェラヴェーク",
    "время": "ヴレーミャ",
    "день": "デーニ",
    "ночь": "ノーチ",
    "утро": "ウートラ",
    "вечер": "ヴェーチェル",
    "до свидания": "ダ・スヴィダーニヤ",
    "доброе утро": "ドーブラエ・ウートラ",
    "добрый день": "ドーブルイ・デーニ",
    "добрый вечер": "ドーブルイ・ヴェーチェル",
    "спокойной ночи": "スパコーイナイ・ノーチ",
    "компьютер": "カンピューテル",
}

CYR_KANA_VOWEL_SOLO = {
    "а": "ア", "е": "イェ", "ё": "ヨ", "и": "イ", "о": "オ", "у": "ウ",
    "ы": "ィ", "э": "エ", "ю": "ユ", "я": "ヤ",
    # Ukrainian extras
    "є": "イェ", "і": "イ", "ї": "イー",
}

# Consonant + vowel katakana grid (vowel order: а, е, ё, и, о, у, ы, э, ю, я)
CYR_KANA_CV: dict[str, dict[str, str]] = {
    "б": {"а": "バ", "е": "ベ", "ё": "ビョ", "и": "ビ", "о": "ボ", "у": "ブ", "ы": "ブィ", "э": "ベ", "ю": "ビュ", "я": "ビャ"},
    "в": {"а": "ヴァ", "е": "ヴェ", "ё": "ヴョ", "и": "ヴィ", "о": "ヴォ", "у": "ヴ", "ы": "ヴィ", "э": "ヴェ", "ю": "ヴュ", "я": "ヴャ"},
    "г": {"а": "ガ", "е": "ゲ", "ё": "ギョ", "и": "ギ", "о": "ゴ", "у": "グ", "ы": "グィ", "э": "ゲ", "ю": "ギュ", "я": "ギャ"},
    "д": {"а": "ダ", "е": "デ", "ё": "ジョ", "и": "ディ", "о": "ド", "у": "ドゥ", "ы": "ドゥイ", "э": "デ", "ю": "デュ", "я": "ジャ"},
    "ж": {"а": "ジャ", "е": "ジェ", "ё": "ジョ", "и": "ジ", "о": "ジョ", "у": "ジュ", "ы": "ジ", "э": "ジェ", "ю": "ジュ", "я": "ジャ"},
    "з": {"а": "ザ", "е": "ゼ", "ё": "ジョ", "и": "ズィ", "о": "ゾ", "у": "ズ", "ы": "ズィ", "э": "ゼ", "ю": "ジュ", "я": "ジャ"},
    "к": {"а": "カ", "е": "ケ", "ё": "キョ", "и": "キ", "о": "コ", "у": "ク", "ы": "クイ", "э": "ケ", "ю": "キュ", "я": "キャ"},
    "л": {"а": "ラ", "е": "レ", "ё": "リョ", "и": "リ", "о": "ロ", "у": "ル", "ы": "ルイ", "э": "レ", "ю": "リュ", "я": "リャ"},
    "м": {"а": "マ", "е": "メ", "ё": "ミョ", "и": "ミ", "о": "モ", "у": "ム", "ы": "ムィ", "э": "メ", "ю": "ミュ", "я": "ミャ"},
    "н": {"а": "ナ", "е": "ネ", "ё": "ニョ", "и": "ニ", "о": "ノ", "у": "ヌ", "ы": "ヌィ", "э": "ネ", "ю": "ニュ", "я": "ニャ"},
    "п": {"а": "パ", "е": "ペ", "ё": "ピョ", "и": "ピ", "о": "ポ", "у": "プ", "ы": "プィ", "э": "ペ", "ю": "ピュ", "я": "ピャ"},
    "р": {"а": "ラ", "е": "レ", "ё": "リョ", "и": "リ", "о": "ロ", "у": "ル", "ы": "ルイ", "э": "レ", "ю": "リュ", "я": "リャ"},
    "с": {"а": "サ", "е": "セ", "ё": "ショ", "и": "スィ", "о": "ソ", "у": "ス", "ы": "スィ", "э": "セ", "ю": "シュ", "я": "シャ"},
    "т": {"а": "タ", "е": "テ", "ё": "チョ", "и": "ティ", "о": "ト", "у": "トゥ", "ы": "トゥイ", "э": "テ", "ю": "テュ", "я": "チャ"},
    "ф": {"а": "ファ", "е": "フェ", "ё": "フィョ", "и": "フィ", "о": "フォ", "у": "フ", "ы": "フィ", "э": "フェ", "ю": "フュ", "я": "フィャ"},
    "х": {"а": "ハ", "е": "ヘ", "ё": "ヒョ", "и": "ヒ", "о": "ホ", "у": "フ", "ы": "フイ", "э": "ヘ", "ю": "ヒュ", "я": "ヒャ"},
    "ц": {"а": "ツァ", "е": "ツェ", "ё": "ツォ", "и": "ツィ", "о": "ツォ", "у": "ツ", "ы": "ツィ", "э": "ツェ", "ю": "ツュ", "я": "ツャ"},
    "ч": {"а": "チャ", "е": "チェ", "ё": "チョ", "и": "チ", "о": "チョ", "у": "チュ", "ы": "チ", "э": "チェ", "ю": "チュ", "я": "チャ"},
    "ш": {"а": "シャ", "е": "シェ", "ё": "ショ", "и": "シ", "о": "ショ", "у": "シュ", "ы": "シ", "э": "シェ", "ю": "シュ", "я": "シャ"},
    "щ": {"а": "シチャ", "е": "シチェ", "ё": "シチョ", "и": "シチ", "о": "シチョ", "у": "シチュ", "ы": "シチ", "э": "シチェ", "ю": "シチュ", "я": "シチャ"},
}

CYR_KANA_CODA_MID = {
    "б": "ブ", "в": "ヴ", "г": "グ", "ґ": "グ", "д": "ド", "ж": "ジ", "з": "ズ",
    "й": "イ", "к": "ク", "л": "ル", "м": "ム", "н": "ン", "п": "プ", "р": "ル",
    "с": "ス", "т": "ト", "ф": "フ", "х": "フ", "ц": "ツ", "ч": "チ", "ш": "シ", "щ": "シチ",
}
CYR_KANA_CODA_FINAL = {
    **CYR_KANA_CODA_MID,
    "б": "プ", "в": "フ", "г": "ク", "д": "ト", "ж": "シ", "з": "ス",
}
CYR_KANA_SOFT_END = {
    "л": "リ", "н": "ニ", "р": "リ", "т": "チ", "д": "ジ", "с": "シ", "з": "ジ",
    "б": "ピ", "п": "ピ", "в": "フィ", "ф": "フィ", "м": "ミ",
}


def russian_to_katakana_pron(word: str, stress_idx: int = -1) -> str:
    low_full = word.lower().strip()
    if low_full in RU_KANA_IRREGULAR:
        return RU_KANA_IRREGULAR[low_full]
    parts = word.strip().split()
    if len(parts) > 1:
        return "・".join(russian_to_katakana_pron(p, -1) for p in parts)
    w = low_full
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

    vowel_count = sum(1 for c in w if c in RU_VOWELS)
    out: list[str] = []
    i = 0
    n = len(w)
    while i < n:
        ch = w[i]
        if ch in {"-", "ъ"}:
            i += 1
            continue
        if ch == "ь":
            i += 1
            continue
        # -ться / -тся -> ツァ
        if w[i:] in {"тся", "ться"}:
            out.append("ツァ")
            break
        # Adjectival genitive -ого / -его
        if w[i:] in {"ого", "его"} and n >= 4:
            if w[i:] == "ого":
                out.append("オーヴァ" if i == stress_idx else "アヴァ")
            else:
                out.append("エーヴァ" if i == stress_idx else "イヴァ")
            break
        if ch in RU_VOWELS:
            v = "а" if (ch == "о" and stress_idx != -1 and i != stress_idx) else ch
            piece = "エ" if (v == "е" and i > 0 and w[i - 1] not in RU_VOWELS and w[i - 1] not in {"ь", "ъ", "-"}) else CYR_KANA_VOWEL_SOLO[v]
            if v == "и" and i > 0 and w[i - 1] == "ь":
                piece = "イ"
            out.append(piece)
            if i == stress_idx and vowel_count >= 2 and not piece.endswith("ー") and not (i + 1 < n and w[i + 1] == "й"):
                out.append("ー")
            i += 1
            continue
        if ch == "й":
            out.append("イ")
            i += 1
            continue
        if ch in CYR_KANA_CV and i + 1 < n and w[i + 1] in RU_VOWELS:
            v_idx = i + 1
            v = "а" if (w[v_idx] == "о" and stress_idx != -1 and v_idx != stress_idx) else w[v_idx]
            piece = CYR_KANA_CV[ch][v]
            out.append(piece)
            if v_idx == stress_idx and vowel_count >= 2 and not piece.endswith("ー") and not (v_idx + 1 < n and w[v_idx + 1] == "й"):
                out.append("ー")
            i += 2
            continue
        # Consonant followed by ь
        if i + 1 < n and w[i + 1] == "ь":
            if i + 2 < n and w[i + 2] in RU_VOWELS:
                # e.g. семью, платье -> consonant + soft glide
                piece = CYR_KANA_SOFT_END.get(ch, CYR_KANA_CODA_MID.get(ch, ""))
                if piece:
                    out.append(piece)
                i += 2
                continue
            piece = CYR_KANA_SOFT_END.get(ch, CYR_KANA_CODA_FINAL.get(ch, ""))
            if piece:
                out.append(piece)
            i += 2
            continue
        is_end = (i == n - 1)
        sym = (CYR_KANA_CODA_FINAL if is_end else CYR_KANA_CODA_MID).get(ch, "")
        if sym:
            out.append(sym)
        i += 1
    return "".join(out)


UK_VOWELS = set("аеєиіїоуюя")
UK_KANA_CV = {
    **CYR_KANA_CV,
    # Ukrainian г is glottal/pharyngeal h; ґ is hard g
    "г": {"а": "ハ", "е": "ヘ", "є": "ヒェ", "и": "ヒ", "і": "ヒ", "ї": "ヒ", "о": "ホ", "у": "フ", "ю": "ヒュ", "я": "ヒャ"},
    "ґ": {"а": "ガ", "е": "ゲ", "є": "ギェ", "и": "ギ", "і": "ギ", "ї": "ギ", "о": "ゴ", "у": "グ", "ю": "ギュ", "я": "ギャ"},
}
for _c, _row in list(UK_KANA_CV.items()):
    if "і" not in _row:
        _row = dict(_row)
        _row["і"] = _row["и"]
        _row["є"] = _row["е"]
        _row["ї"] = _row["и"]
        # Ukrainian 'и' is close-mid front-central (distinct from Russian 'и')
        UK_KANA_CV[_c] = _row


def ukrainian_to_katakana_pron(word: str, stress_idx: int = -1) -> str:
    parts = word.strip().split()
    if len(parts) > 1:
        return "・".join(ukrainian_to_katakana_pron(p, -1) for p in parts)
    w = word.lower().strip()
    if not w:
        return ""
    if stress_idx < 0:
        vpos = [i for i, c in enumerate(w) if c in UK_VOWELS]
        if len(vpos) == 1:
            stress_idx = vpos[0]

    vowel_count = sum(1 for c in w if c in UK_VOWELS)
    out: list[str] = []
    i = 0
    n = len(w)
    while i < n:
        ch = w[i]
        if ch in {"-", "'", "ь"}:
            i += 1
            continue
        if w[i:] in {"ться", "тся"}:
            out.append("ツァ")
            break
        if ch in UK_VOWELS:
            piece = CYR_KANA_VOWEL_SOLO.get(ch, "")
            out.append(piece)
            if i == stress_idx and vowel_count >= 2 and not piece.endswith("ー") and not (i + 1 < n and w[i + 1] == "й"):
                out.append("ー")
            i += 1
            continue
        if ch == "й":
            out.append("イ")
            i += 1
            continue
        if ch in UK_KANA_CV and i + 1 < n and w[i + 1] in UK_VOWELS:
            v_idx = i + 1
            piece = UK_KANA_CV[ch][w[v_idx]]
            out.append(piece)
            if v_idx == stress_idx and vowel_count >= 2 and not piece.endswith("ー") and not (v_idx + 1 < n and w[v_idx + 1] == "й"):
                out.append("ー")
            i += 2
            continue
        if i + 1 < n and w[i + 1] == "ь":
            piece = CYR_KANA_SOFT_END.get(ch, CYR_KANA_CODA_MID.get(ch, ""))
            if piece:
                out.append(piece)
            i += 2
            continue
        if ch == "г":
            out.append("フ")
        elif ch == "в" and (i == n - 1 or w[i + 1] not in UK_VOWELS):
            out.append("ウ")
        else:
            sym = CYR_KANA_CODA_MID.get(ch, "")
            if sym:
                out.append(sym)
        i += 1
    return "".join(out)


EL_VOICELESS = set("πτκφθχσςξψ")
EL_KANA_CV: dict[str, dict[str, str]] = {
    "β": {"a": "ヴァ", "e": "ヴェ", "i": "ヴィ", "o": "ヴォ", "u": "ヴ"},
    "γ": {"a": "ガ", "e": "イェ", "i": "イ", "o": "ゴ", "u": "グ"},
    "δ": {"a": "ザ", "e": "ゼ", "i": "ジ", "o": "ゾ", "u": "ズ"},
    "ζ": {"a": "ザ", "e": "ゼ", "i": "ジ", "o": "ゾ", "u": "ズ"},
    "θ": {"a": "サ", "e": "セ", "i": "シ", "o": "ソ", "u": "ス"},
    "κ": {"a": "カ", "e": "ケ", "i": "キ", "o": "コ", "u": "ク"},
    "λ": {"a": "ラ", "e": "レ", "i": "リ", "o": "ロ", "u": "ル"},
    "μ": {"a": "マ", "e": "メ", "i": "ミ", "o": "モ", "u": "ム"},
    "ν": {"a": "ナ", "e": "ネ", "i": "ニ", "o": "ノ", "u": "ヌ"},
    "ξ": {"a": "クサ", "e": "クセ", "i": "クスィ", "o": "クソ", "u": "クス"},
    "π": {"a": "パ", "e": "ペ", "i": "ピ", "o": "ポ", "u": "プ"},
    "ρ": {"a": "ラ", "e": "レ", "i": "リ", "o": "ロ", "u": "ル"},
    "σ": {"a": "サ", "e": "セ", "i": "スィ", "o": "ソ", "u": "ス"},
    "τ": {"a": "タ", "e": "テ", "i": "ティ", "o": "ト", "u": "トゥ"},
    "φ": {"a": "ファ", "e": "フェ", "i": "フィ", "o": "フォ", "u": "フ"},
    "χ": {"a": "ハ", "e": "ヘ", "i": "ヒ", "o": "ホ", "u": "フ"},
    "ψ": {"a": "プサ", "e": "プセ", "i": "プスィ", "o": "プソ", "u": "プス"},
    "b": {"a": "バ", "e": "ベ", "i": "ビ", "o": "ボ", "u": "ブ"},
    "d": {"a": "ダ", "e": "デ", "i": "ディ", "o": "ド", "u": "ドゥ"},
    "g": {"a": "ガ", "e": "ゲ", "i": "ギ", "o": "ゴ", "u": "グ"},
    "ts": {"a": "ツァ", "e": "ツェ", "i": "ツィ", "o": "ツォ", "u": "ツ"},
    "dz": {"a": "ザ", "e": "ゼ", "i": "ジ", "o": "ゾ", "u": "ズ"},
}
EL_KANA_VOWEL = {"a": "ア", "e": "エ", "i": "イ", "o": "オ", "u": "ウ"}
EL_KANA_CODA = {
    "β": "ヴ", "γ": "グ", "δ": "ズ", "ζ": "ズ", "θ": "ス", "κ": "ク", "λ": "ル",
    "μ": "ム", "ν": "ン", "ξ": "クス", "π": "プ", "ρ": "ル", "σ": "ス", "ς": "ス",
    "τ": "ト", "φ": "フ", "χ": "フ", "ψ": "プス", "b": "ブ", "d": "ド", "g": "グ",
    "ts": "ツ", "dz": "ズ",
}


def greek_to_katakana_pron(word: str, stress_idx: int = -1) -> str:
    parts = word.strip().split()
    if len(parts) > 1:
        return "・".join(greek_to_katakana_pron(p, -1) for p in parts)
    w = strip_diacritics(word.lower().strip(), "el")
    if not w:
        return ""

    # Tokenize into phonetic tokens: ('V', vowel_code, is_stressed) or ('C', cons_code, False)
    tokens: list[tuple[str, str, bool]] = []
    i = 0
    n = len(w)
    while i < n:
        pair = w[i:i + 2]
        if pair == "ου":
            tokens.append(("V", "u", stress_idx in (i, i + 1)))
            i += 2
            continue
        if pair == "αι":
            tokens.append(("V", "e", stress_idx in (i, i + 1)))
            i += 2
            continue
        if pair in {"ει", "οι", "υι"}:
            tokens.append(("V", "i", stress_idx in (i, i + 1)))
            i += 2
            continue
        if pair in {"αυ", "ευ"}:
            vcode = "a" if pair == "αυ" else "e"
            tokens.append(("V", vcode, stress_idx in (i, i + 1)))
            nxt = w[i + 2] if i + 2 < n else ""
            tokens.append(("C", "φ" if (not nxt or nxt in EL_VOICELESS) else "β", False))
            i += 2
            continue
        if pair == "μπ":
            if i > 0:
                tokens.append(("C", "ν", False))
            tokens.append(("C", "b", False))
            i += 2
            continue
        if pair == "ντ":
            if i > 0:
                tokens.append(("C", "ν", False))
            tokens.append(("C", "d", False))
            i += 2
            continue
        if pair in {"γκ", "γγ"}:
            if i > 0:
                tokens.append(("C", "ν", False))
            tokens.append(("C", "g", False))
            i += 2
            continue
        if pair == "τσ":
            tokens.append(("C", "ts", False))
            i += 2
            continue
        if pair == "τζ":
            tokens.append(("C", "dz", False))
            i += 2
            continue
        # Double identical consonants in Modern Greek pronounce as single
        if i + 1 < n and w[i] == w[i + 1] and w[i] in EL_KANA_CV:
            i += 1
            continue
        ch = w[i]
        if ch in "α":
            tokens.append(("V", "a", i == stress_idx))
        elif ch == "ε":
            tokens.append(("V", "e", i == stress_idx))
        elif ch in "ηιυ":
            tokens.append(("V", "i", i == stress_idx))
        elif ch in "οω":
            tokens.append(("V", "o", i == stress_idx))
        elif ch in EL_KANA_CODA:
            tokens.append(("C", ch, False))
        i += 1

    vcount = sum(1 for kind, _, _ in tokens if kind == "V")
    out: list[str] = []
    j = 0
    m = len(tokens)
    while j < m:
        kind, val, stressed = tokens[j]
        if kind == "V":
            out.append(EL_KANA_VOWEL[val])
            if stressed and vcount >= 2:
                out.append("ー")
            j += 1
        elif kind == "C" and val in EL_KANA_CV and j + 1 < m and tokens[j + 1][0] == "V":
            _, vval, vstress = tokens[j + 1]
            out.append(EL_KANA_CV[val][vval])
            if vstress and vcount >= 2:
                out.append("ー")
            j += 2
        else:
            out.append(EL_KANA_CODA.get(val, ""))
            j += 1
    return "".join(out)


def auto_katakana(word: str, lang: str, stress_idx: int = -1) -> str:
    if lang == "ru":
        return russian_to_katakana_pron(word, stress_idx)
    if lang == "uk":
        return ukrainian_to_katakana_pron(word, stress_idx)
    if lang == "el":
        return greek_to_katakana_pron(word, stress_idx)
    return ""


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


def load_key_value_tsv(
    path: Path,
    key_cols: tuple[str, ...],
    val_cols: tuple[str, ...],
    pron_cols: tuple[str, ...] = ("pron", "pron_en"),
) -> dict[str, tuple[str, str]]:
    out: dict[str, tuple[str, str]] = {}
    if not path.exists():
        return out
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for raw in reader:
            if not raw:
                continue
            k = ""
            for kc in key_cols:
                if raw.get(kc):
                    k = raw[kc].strip().lower()
                    break
            if not k or k.startswith("#"):
                continue
            v1 = ""
            for vc in val_cols:
                if raw.get(vc):
                    v1 = raw[vc].strip()
                    break
            v2 = ""
            for pc in pron_cols:
                if raw.get(pc):
                    v2 = raw[pc].strip()
                    break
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


def load_sentences(
    path: Path,
    lang: str,
    locales_src_dir: Path,
    en_map: dict[str, tuple[str, str]] | None = None,
) -> dict[str, list[dict[str, str]]]:
    res: dict[str, list[dict[str, str]]] = {ui: [] for ui in ALL_UI_LOCALES}
    if not path.exists():
        return res

    extra_sent_maps: dict[str, dict[str, tuple[str, str]]] = {}
    for ui in EXTRA_UI_LOCALES:
        p = locales_src_dir / f"{lang}_sentences_{ui}.tsv"
        extra_sent_maps[ui] = load_key_value_tsv(p, ("word", "ru"), ("mean", ui), ("pron", f"pron_{ui}"))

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

            for ui in EXTRA_UI_LOCALES:
                hit = extra_sent_maps[ui].get(plain.lower())
                m = hit[0] if hit else ""
                p = hit[1] if hit else ""
                if not p:
                    if ui == "ja":
                        # Auto-generate Katakana sentence fallback if not curated
                        clean_words = re.sub(r"[^\w\s'-]", "", plain)
                        p = auto_katakana(clean_words, lang)
                    else:
                        p = pron_en
                res[ui].append({"word": plain, "stress": stress, "mean": m, "pron": p})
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


def attach_extra_locale_packs(entries: list[dict[str, Any]], lang: str, locales_src_dir: Path) -> None:
    for ui in EXTRA_UI_LOCALES:
        tsv_path = locales_src_dir / f"{lang}_{ui}.tsv"
        kv = load_key_value_tsv(tsv_path, ("word", "ru"), ("mean", ui), ("pron", f"pron_{ui}"))
        for e in entries:
            hit = kv.get(e["word"].lower())
            e[f"mean_{ui}"] = hit[0] if hit else ""
            if hit and hit[1]:
                e[f"pron_{ui}"] = hit[1]
            elif ui == "ja":
                e[f"pron_{ui}"] = auto_katakana(e["word"], lang, e["stressIdx"])
            else:
                e[f"pron_{ui}"] = e.get("pron_en", "")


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

    missing_by_ui: dict[str, list[str]] = {}
    missing_sent_by_ui: dict[str, int] = {}

    for ui in ALL_UI_LOCALES:
        meanings: dict[str, str] = {}
        prons: dict[str, str] = {}
        missing_words: list[str] = []

        for e in entries:
            k = e["word"].lower()
            if ui == "ru" and lang == "ru":
                # Immersion mode for native Russian UI on Russian target
                meanings[k] = ""
                prons[k] = ""
            elif ui == "ru":
                m = e.get("mean_ru", "")
                if not m:
                    missing_words.append(e["word"])
                meanings[k] = m or e.get("mean_en", "")
                prons[k] = e.get("pron_ru", "")
            else:
                m = e.get(f"mean_{ui}", "")
                p = e.get(f"pron_{ui}", "")
                if not m:
                    missing_words.append(e["word"])
                meanings[k] = m or e.get("mean_en", "") or e.get("mean_ko", "")
                prons[k] = p

        sents = sentences_by_ui.get(ui, [])
        if not (ui == "ru" and lang == "ru"):
            miss_s = sum(1 for s in sents if not s.get("mean"))
            if miss_s:
                missing_sent_by_ui[ui] = miss_s
        if missing_words:
            missing_by_ui[ui] = missing_words

        loc_payload = {
            "meanings": meanings,
            "prons": prons,
            "sentences": sents,
        }
        loc_js = (
            f"// Auto-generated by scripts/build_words.py ({lang}:{ui})\n"
            "window.TARGET_LOCS = window.TARGET_LOCS || {};\n"
            f"window.TARGET_LOCS['{lang}:{ui}'] = {json.dumps(loc_payload, ensure_ascii=False, separators=(',', ':'))};\n"
        )
        (out_dir / f"loc.{ui}.js").write_text(loc_js, encoding="utf-8")

    if check_strict and (missing_by_ui or missing_sent_by_ui):
        for ui, miss in missing_by_ui.items():
            print(f"ERROR [{lang}:{ui}]: missing {len(miss)} word meanings (first 8: {miss[:8]})", file=sys.stderr)
        for ui, cnt in missing_sent_by_ui.items():
            print(f"ERROR [{lang}:{ui}]: missing {cnt} sentence translations", file=sys.stderr)
        sys.exit(1)

    st_counts = Counter(e["stage"] for e in entries)
    miss_summary = {ui: len(m) for ui, m in missing_by_ui.items()}
    print(
        f"[{lang}] Built {len(entries)} words, {len(sentences_by_ui['ko'])} sentences "
        f"x {len(ALL_UI_LOCALES)} locales | stages={dict(sorted(st_counts.items()))} | missing={miss_summary}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Build multi-layout & multi-locale vocabulary bundles.")
    parser.add_argument("--sources-dir", type=Path, default=Path("data/sources"))
    parser.add_argument("--locales-src-dir", type=Path, default=Path("data/locales_src"))
    parser.add_argument("--add-tsv", type=Path, action="append", default=[])
    parser.add_argument("--check", action="store_true", help="Fail if any word or sentence is missing in any UI locale")
    args = parser.parse_args()

    # 1. Russian (ru)
    ru_rows = dedupe_and_sort(load_ru_sources(args.sources_dir, args.add_tsv))
    ru_en_map = load_key_value_tsv(args.locales_src_dir / "ru_en.tsv", ("ru", "word"), ("en", "mean"), ("pron_en", "pron"))
    for e in ru_rows:
        hit = ru_en_map.get(e["word"].lower())
        if hit:
            e["mean_en"] = hit[0]
            e["pron_en"] = hit[1] or russian_to_latin_pron(e["word"], e["stressIdx"])
        else:
            e["mean_en"] = ""
            e["pron_en"] = russian_to_latin_pron(e["word"], e["stressIdx"])
    attach_extra_locale_packs(ru_rows, "ru", args.locales_src_dir)

    ru_sent_en_map = load_key_value_tsv(args.locales_src_dir / "ru_sentences_en.tsv", ("ru", "word"), ("en", "mean"), ("pron_en", "pron"))
    ru_sents = load_sentences(Path("data/sentences.tsv"), "ru", args.locales_src_dir, ru_sent_en_map)
    write_target_bundle(Path("data/ru"), "ru", ru_rows, ru_sents, args.check)

    # Maintain consolidated data/words.json for tooling
    json_payload = {
        "meta": {"totalWords": len(ru_rows), "totalSentences": len(ru_sents["ko"]), "locales": list(ALL_UI_LOCALES)},
        "words": [
            {
                "ru": e["word"], "stress": e["stress"], "ko": e["mean_ko"], "en": e["mean_en"],
                "ja": e.get("mean_ja", ""), "zh-CN": e.get("mean_zh-CN", ""), "zh-TW": e.get("mean_zh-TW", ""),
                "es": e.get("mean_es", ""), "fr": e.get("mean_fr", ""), "de": e.get("mean_de", ""),
                "pron_ko": e["pron_ko"], "pron_en": e["pron_en"], "pron_ja": e.get("pron_ja", ""),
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
        attach_extra_locale_packs(uk_rows, "uk", args.locales_src_dir)
        uk_sents = load_sentences(args.sources_dir / "uk" / "sentences.tsv", "uk", args.locales_src_dir)
        write_target_bundle(Path("data/uk"), "uk", uk_rows, uk_sents, args.check)

    # 3. Modern Greek (el)
    el_tsv = args.sources_dir / "el" / "words.tsv"
    if el_tsv.exists():
        el_rows = dedupe_and_sort(load_multilang_tsv(el_tsv, "el"))
        attach_extra_locale_packs(el_rows, "el", args.locales_src_dir)
        el_sents = load_sentences(args.sources_dir / "el" / "sentences.tsv", "el", args.locales_src_dir)
        write_target_bundle(Path("data/el"), "el", el_rows, el_sents, args.check)

    return 0


if __name__ == "__main__":
    sys.exit(main())
