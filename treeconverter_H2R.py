#!/usr/bin/env python3
"""Rename .wav/.frq files one folder deep from Hiragana/Katakana/Kanji to Romaji."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TARGET_EXTENSIONS: tuple[str, ...] = (".wav", ".frq")

CUSTOM_CONVERSIONS: dict[str, str] = {
    "あ・あ": "a-a", "い・い": "i-i", "う・う": "u-u", "え・え": "e-e", "o・o": "o-o", "ん・ん": "n-n",
    "あ・": "a-",  "い・": "i-",  "う・": "u-",  "え・": "e-",  "お・": "o-",  "ん・": "n-",
    "・あ": "-a",  "・い": "-i",  "・う": "-u",  "・え": "-e",  "・お": "-o",  "・ん": "-n",
    "あ吸": "a_br", "i吸": "i_br", "u吸": "u_br", "e吸": "e_br", "o吸": "o_br", "n吸": "n_br",
    "あ息": "a_R",  "い息": "i_R",  "う息": "u_R",  "え息": "e_R",  "お息": "o_R",  "ん息": "n_R",
    "あ吐": "a_R",  "い吐": "i_R",  "う吐": "u_R",  "え吐": "e_R",  "お吐": "o_R",  "ん吐": "n_R",
    "あ'": "a_v",  "い'": "i_v",  "う'": "u_v",  "え'": "e_v",  "お'": "o_v",  "ん'": "n_v",
    "'あ": "v_a",  "'い": "v_i",  "'う": "v_u",  "'え": "v_e",  "'お": "v_o",  "'ん": "v_n",
    "巻ら": "rra", "巻り": "rri", "巻る": "rru", "巻れ": "rre", "巻ろ": "rro",
    "巻": "rr-",
}

CUSTOM_CONFIG_FILENAME = "custom_conversions.json"

KANJI_MAP: dict[str, str] = {
    "吸": "br",
    "息": "R",
    "吐": "R",
    "巻": "rr",
}

KANJI_CONFIG_FILENAME = "kanji_conversions.json"

IGNORE_COMBINATIONS: tuple[str, ...] = (
    "A1", "A2", "A3", "A4", "A5", "A6", "A7",
    "B1", "B2", "B3", "B4", "B5", "B6", "B7",
    "C1", "C2", "C3", "C4", "C5", "C6", "C7",
    "D1", "D2", "D3", "D4", "D5", "D6", "D7",
    "E1", "E2", "E3", "E4", "E5", "E6", "E7",
    "F1", "F2", "F3", "F4", "F5", "F6", "F7",
    "G1", "G2", "G3", "G4", "G5", "G6", "G7",
    "↑", "↓", "←", "→",
    "A", "B", "C", "D", "E", "F", "G", "H",
    "I", "J", "K", "L", "M", "N", "O", "P",
    "Q", "R", "S", "T", "U", "V", "W", "X",
    "Y", "Z", "1", "2", "3", "4", "5", "6",
    "7", "8", "9", "0",
)

IGNORE_CONFIG_FILENAME = "ignore_combinations.json"
# =====================================================================

SOUND_MAP: dict[str, str] = {
    "あ": "a",  "い": "i",  "う": "u",  "え": "e",  "お": "o", "ん": "n",
    "ば": "ba",  "び": "bi",  "ぶ": "bu",  "べ": "be",  "ぼ": "bo",
    "ちゃ": "cha",  "ち": "chi",  "ちゅ": "chu",  "ちぇ": "che",  "ちょ": "cho",
    "だ": "da",  "でぃ": "di",  "どぅ": "du",  "で": "de",  "ど": "do",  "づ": "dzu", "ぢ": "dji",
    "ふぁ": "fa",  "ふぃ": "fi",  "ふ": "fu",  "ふぇ": "fe",  "ふぉ": "fo",
    "が": "ga",  "ぎ": "gi",  "ぐ": "gu",  "げ": "ge",  "ご": "go",
    "は": "ha",  "ひ": "hi",  "ほぅ": "hu",  "へ": "he",  "ほ": "ho",
    "じゃ": "ja",  "じ": "ji",  "じゅ": "ju",  "じぇ": "je",  "じょ": "jo",
    "か": "ka",  "き": "ki",  "きゃ": "kya", "きゅ": "kyu", "きぇ": "kye", "きょ": "kyo",
    "く": "ku",  "け": "ke",  "こ": "ko",
    "ま": "ma",  "み": "mi",  "む": "mu",  "め": "me",  "も": "mo",
    "な": "na",  "に": "ni",  "ぬ": "nu",  "ね": "ne",  "の": "no",
    "ぱ": "pa",  "ぴ": "pi",  "ぷ": "pu",  "ぺ": "pe",  "ぽ": "po",
    "ら": "ra",  "り": "ri",  "る": "ru",  "れ": "re",  "ろ": "ro",
    "さ": "sa",  "すぃ": "si",  "す": "su",  "せ": "se",  "そ": "so",
    "しゃ": "sha",  "し": "shi",  "しゅ": "shu",  "しぇ": "she",  "しょ": "sho",
    "た": "ta",  "てぃ": "ti",  "とぅ": "tu",  "て": "te",  "と": "to",
    "つぁ": "tsa",  "つぃ": "tsi",  "つ": "tsu",  "つぇ": "tse",  "つぉ": "tso",
    "ヴぁ": "va",  "ヴぃ": "vi",  "ヴ": "vu",  "ヴぇ": "ve",  "ヴぉ": "vo",
    "わ": "wa",  "うぃ": "wi",  "うぅ": "wu",  "うぇ": "we",  "うぉ": "wo", "を": "wo",
    "や": "ya",  "いぃ": "yi",  "ゆ": "yu",  "いぇ": "ye", "やぇ": "ye",  "よ": "yo",
    "ざ": "za",  "ずぃ": "zi",  "ず": "zu",  "ぜ": "ze",  "ぞ": "zo",
    "びゃ": "bya",  "びゅ": "byu",  "びぇ": "bye",  "びょ": "byo",
    "ぎゃ": "gya",  "ぎゅ": "gyu",  "ぎぇ": "gye",  "ぎょ": "gyo",
    "ひゃ": "hya",  "ひゅ": "hyu",  "ひぇ": "hye",  "ひょ": "hyo",
    "みゃ": "mya",  "みゅ": "myu",  "みぇ": "mye",  "みょ": "myo",
    "にゃ": "nya",  "にゅ": "nyu",  "にぇ": "nye",  "にょ": "nyo",
    "ぴゃ": "pya",  "ぴゅ": "pyu",  "ぴぇ": "pye",  "ぴょ": "pyo",
    "りゃ": "rya",  "りゅ": "ryu",  "りぇ": "rye",  "りょ": "ryo",
    "でゃ": "dya",  "でゅ": "dyu",  "でぇ": "dye",  "でょ": "dyo",
    "ジャ": "jya",  "ジュ": "jyu",  "ジェ": "jye",  "ジョ": "jyo",
    "シャ": "sya",  "シュ": "syu",  "シェ": "sye",  "ショ": "syo",
    "てゃ": "tya",  "てゅ": "tyu",  "てぇ": "tye",  "てょ": "tyo",
    "くゃ": "kwa",  "くぃ": "kwi",  "くぇ": "kwe",  "くぉ": "kwo",
    "ぐゃ": "gwa",  "ぐぃ": "gwi",  "ぐぇ": "gwe",  "ぐぉ": "gwo",
    "カ゜": "nga", "キ゜": "ngi", "キ゜ュ": "ngu",  "ク゜ェ": "nge",  "ケ゜ョ": "ngo",
    "キ゜ャ": "nyga", "キ゜ェ": "nyge", "キ゜ョ": "nygo",
    "ラ": "la",  "リ": "li",  "ル": "lu",  "レ": "le",  "ロ": "lo",
}

SMALL_VOWEL_FALLBACK: dict[str, str] = {
    "ぁ": "a",
    "ぃ": "i",
    "ぅ": "u",
    "ぇ": "e",
    "ぉ": "o",
}

SOUND_KEYS: tuple[str, ...] = tuple(sorted(SOUND_MAP.keys(), key=len, reverse=True))
HIRAGANA_CHAR_RE = re.compile(r"^[\u3040-\u309F]+$")
KANA_OR_KANJI_RE = re.compile(r"[\u3040-\u30FF\u3400-\u9FFFー]")
KANJI_CHAR_RE = re.compile(r"^[\u3400-\u9FFF]+$")


def _load_json_dict(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must contain a JSON object.")
    return {k: v for k, v in data.items() if isinstance(k, str) and isinstance(v, str)}


def load_custom_conversions(folder: Path) -> dict[str, str]:
    """Merge inline CUSTOM_CONVERSIONS with optional JSON overrides in folder."""
    merged = dict(CUSTOM_CONVERSIONS)
    merged.update(_load_json_dict(folder / CUSTOM_CONFIG_FILENAME))
    return merged


def load_kanji_map(folder: Path) -> dict[str, str]:
    """Merge inline KANJI_MAP with optional JSON overrides in folder."""
    merged = dict(KANJI_MAP)
    merged.update(_load_json_dict(folder / KANJI_CONFIG_FILENAME))
    return merged


def load_ignore_combinations(folder: Path) -> tuple[str, ...]:
    """Merge inline IGNORE_COMBINATIONS with optional JSON list in folder."""
    merged: list[str] = [item for item in IGNORE_COMBINATIONS if item]
    config_path = folder / IGNORE_CONFIG_FILENAME
    if config_path.is_file():
        data = json.loads(config_path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError(f"{IGNORE_CONFIG_FILENAME} must contain a JSON array.")
        for item in data:
            if isinstance(item, str) and item:
                merged.append(item)
    return tuple(sorted(set(merged), key=len, reverse=True))


def _build_pykakasi_converter():
    try:
        import pykakasi  # type: ignore

        kks = pykakasi.kakasi()
        return kks
    except Exception:
        return None


def _kanji_via_pykakasi(kks, text: str) -> str | None:
    if kks is None or not text:
        return None
    try:
        items = kks.convert(text)
        hepburn = "".join(item.get("hepburn", "") for item in items)
        return hepburn or None
    except Exception:
        return None


def kana_kanji_to_romaji(
    text: str,
    custom_map: dict[str, str] | None = None,
    kanji_map: dict[str, str] | None = None,
    ignore_combos: tuple[str, ...] = (),
    kks=None,
) -> str:
    custom = custom_map or {}
    kanji = kanji_map or {}

    custom_keys = tuple(sorted(custom.keys(), key=len, reverse=True))
    kanji_keys = tuple(sorted(kanji.keys(), key=len, reverse=True))
    ignore_keys = tuple(sorted((k for k in ignore_combos if k), key=len, reverse=True))

    tokens: list[tuple[str, bool]] = []  # (romaji_piece, is_hiragana_source)
    i = 0
    n = len(text)
    double_next = False

    def append_token(piece: str, is_hira: bool) -> None:
        if not piece:
            return
        if tokens and tokens[-1][1] and is_hira:
            tokens.append(("_", False))
        tokens.append((piece, is_hira))

    while i < n:
        # Optional ignore combinations take priority
        ignored = next((k for k in ignore_keys if text.startswith(k, i)), None)
        if ignored is not None:
            if double_next:
                append_token("ltu", False)
                double_next = False
            append_token(ignored, False)
            i += len(ignored)
            continue

        ch = text[i]

        # Small tsu (sokuon): double the following consonant unless overridden
        if ch == "っ" and "っ" not in custom:
            double_next = True
            i += 1
            continue

        # Long vowel mark (choonpu) unless overridden
        if ch == "ー" and "ー" not in custom:
            prev_text = "".join(p for p, _ in tokens)
            match = re.search(r"[aeiou](?:n)?$", prev_text, re.IGNORECASE)
            if match:
                append_token(match.group(0)[0], False)
            i += 1
            continue

        matched_custom = next((k for k in custom_keys if text.startswith(k, i)), None)
        if matched_custom is not None:
            syl = custom[matched_custom]
            consumed = matched_custom
            i += len(matched_custom)
        else:
            matched_sound = next((k for k in SOUND_KEYS if text.startswith(k, i)), None)
            if matched_sound is not None:
                syl = SOUND_MAP[matched_sound]
                consumed = matched_sound
                i += len(matched_sound)
            elif ch in SMALL_VOWEL_FALLBACK:
                syl = SMALL_VOWEL_FALLBACK[ch]
                consumed = ch
                i += 1
            else:
                matched_kanji = next((k for k in kanji_keys if text.startswith(k, i)), None)
                if matched_kanji is not None:
                    syl = kanji[matched_kanji]
                    consumed = matched_kanji
                    i += len(matched_kanji)
                elif KANJI_CHAR_RE.match(ch):
                    # Consume contiguous kanji run for optional pykakasi conversion
                    end = i + 1
                    while end < n and KANJI_CHAR_RE.match(text[end]):
                        if any(text.startswith(k, end) for k in kanji_keys):
                            break
                        if any(text.startswith(k, end) for k in custom_keys):
                            break
                        end += 1
                    run = text[i:end]
                    romaji_run = _kanji_via_pykakasi(kks, run)
                    if double_next:
                        append_token("ltu", False)
                        double_next = False
                    append_token(romaji_run if romaji_run else run, False)
                    i = end
                    continue
                else:
                    if double_next:
                        append_token("ltu", False)
                        double_next = False
                    append_token(ch, bool(HIRAGANA_CHAR_RE.match(ch)))
                    i += 1
                    continue

        # Disambiguate ん before vowels or y-sounds
        if tokens and tokens[-1][0] == "n" and syl and syl[0] in "aeiouy":
            tokens[-1] = ("n", tokens[-1][1])

        if double_next:
            if syl.startswith("ch"):
                append_token("t", False)
            elif syl and syl[0] in "bcdfghjklmnpqrstvwxyz":
                append_token(syl[0], False)
            else:
                append_token("ltu", False)
            double_next = False

        append_token(syl, bool(HIRAGANA_CHAR_RE.match(consumed)))

    if double_next:
        append_token("ltu", False)

    return "".join(piece for piece, _ in tokens)


def unique_target_path(target: Path, source: Path) -> Path:
    if not target.exists() or target == source:
        return target
    stem, suffix = target.stem, target.suffix
    counter = 1
    while True:
        candidate = target.with_name(f"{stem}_{counter}{suffix}")
        if not candidate.exists() or candidate == source:
            return candidate
        counter += 1


def collect_one_level_deep_files(folder: Path, extensions: tuple[str, ...]) -> list[Path]:
    """Collect matching files strictly one folder deep inside `folder`."""
    ext_set = {ext.lower() for ext in extensions}
    files: list[Path] = []
    for child in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
        if not child.is_dir():
            continue
        for entry in sorted(child.iterdir(), key=lambda p: p.name.lower()):
            if entry.is_file() and entry.suffix.lower() in ext_set:
                files.append(entry)
    return files


def render_progress_bar(
    current: int,
    total: int,
    status: str = "",
    width: int = 28,
    last_line_len: int = 0,
) -> int:
    """Render an ASCII progress bar in PowerShell using carriage return."""
    if total <= 0:
        pct = 100.0
        filled = width
        remaining = 0
    else:
        pct = (current / total) * 100.0
        filled = int(round((current / total) * width))
        remaining = max(0, total - current)

    bar = "#" * filled + "-" * (width - filled)
    line = (
        f"[{bar}] {pct:5.1f}% | "
        f"Processing {current}/{total} ({remaining} left)"
    )
    if status:
        line += f" | {status}"

    pad = " " * max(0, last_line_len - len(line))
    sys.stdout.write(f"\r{line}{pad}")
    sys.stdout.flush()
    return len(line)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Convert Hiragana/Katakana/Kanji in .wav/.frq filenames one folder deep "
            "from this script's directory to Romaji."
        )
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview renames without modifying any files.",
    )
    args = parser.parse_args()

    folder = Path(__file__).resolve().parent
    custom_map = load_custom_conversions(folder)
    kanji_map = load_kanji_map(folder)
    ignore_combos = load_ignore_combinations(folder)
    kks = _build_pykakasi_converter()

    custom_pattern = (
        "|".join(re.escape(k) for k in sorted(custom_map.keys(), key=len, reverse=True))
        if custom_map
        else ""
    )

    target_files = collect_one_level_deep_files(folder, TARGET_EXTENSIONS)

    candidates: list[tuple[Path, Path]] = []
    for src in target_files:
        has_kana_or_kanji = bool(KANA_OR_KANJI_RE.search(src.stem))
        has_custom = bool(custom_pattern and re.search(custom_pattern, src.stem))
        if not (has_kana_or_kanji or has_custom):
            continue

        if src.suffix.lower() == ".frq" and src.stem.lower().endswith("_wav"):
            base_stem = src.stem[:-4]
            frq_suffix = src.stem[-4:]
            converted_base = kana_kanji_to_romaji(
                base_stem,
                custom_map=custom_map,
                kanji_map=kanji_map,
                ignore_combos=ignore_combos,
                kks=kks,
            )
            new_stem = f"{converted_base}{frq_suffix}"
        else:
            new_stem = kana_kanji_to_romaji(
                src.stem,
                custom_map=custom_map,
                kanji_map=kanji_map,
                ignore_combos=ignore_combos,
                kks=kks,
            )

        dst = unique_target_path(src.with_name(f"{new_stem}{src.suffix}"), src)
        if dst != src:
            candidates.append((src, dst))

    total = len(candidates)
    if total == 0:
        print("No matching .wav or .frq files found one folder deep.")
        return 0

    renamed = 0
    last_len = 0
    for idx, (src, dst) in enumerate(candidates, start=1):
        rel_status = f"{src.parent.name}/{src.name} -> {dst.name}"
        last_len = render_progress_bar(idx, total, status=rel_status, last_line_len=last_len)
        if not args.dry_run:
            src.rename(dst)
        renamed += 1

    sys.stdout.write("\n")
    sys.stdout.flush()
    print(f"Done. {'Previewed' if args.dry_run else 'Renamed'} {renamed} file(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())