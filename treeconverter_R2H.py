"""Rename .wav/.frq files one folder deep from Romaji to Kana/Kanji."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TARGET_EXTENSIONS: tuple[str, ...] = (".wav", ".frq")

CUSTOM_CONVERSIONS: dict[str, str] = {
    "a-a": "あ・あ", "i-i": "い・い", "u-u": "う・う", "e-e": "え・え", "o-o": "お・お", "n-n": "ん・ん",
    "a-": "あ・",  "i-": "い・",  "u-": "う・",  "e-": "え・",  "o-": "お・",  "n-": "ん・",
    "-a": "・あ",  "-i": "・い",  "-u": "・う",  "-e": "・え",  "-o": "・お",  "-n": "・ん",
    "a_br": "あ吸", "i_br": "い吸", "u_br": "う吸", "e_br": "え吸", "o_br": "お吸", "n_br": "ん吸",
    "a_R": "あ息",  "i_R": "い息",  "u_R": "う息",  "e_R": "え息",  "o_R": "お息",  "n_R": "ん息",
    "a_hh": "あ息",  "i_hh": "い息",  "u_hh": "う息",  "e_hh": "え息",  "o_hh": "お息",  "n_hh": "ん息",
    "a_x": "あ息",  "i_x": "い息",  "u_x": "う息",  "e_x": "え息",  "o_x": "お息",  "n_x": "ん息",
    "a_v": "あ'",  "i_v": "い'",  "u_v": "う'",  "e_v": "え'",  "o_v": "お'",  "n_v": "ん'",
    "v_a": "'あ",  "v_i": "'い",  "v_u": "'う",  "v_e": "'え",  "v_o": "'お",  "v_n": "'ん",
    "a'": "あ'",  "i'": "い'",  "u'": "う'",  "e'": "え'",  "o'": "お'",  "n'": "ん'",
    "'a": "'あ",  "'i": "'い",  "'u": "'う",  "'e": "'え",  "'o": "'お",  "'n": "'ん",
    "rr-": "巻",
}

# Explicit Romaji -> Kanji overrides (string or list of candidates; first is used)
# Also loaded from kanji_reverse.json in the script folder.
KANJI_REVERSE_MAP: dict[str, str | list[str]] = {}

CUSTOM_CONFIG_FILENAME = "custom_romaji_conversions.json"
KANJI_REVERSE_CONFIG_FILENAME = "kanji_reverse.json"

IGNORE_COMBINATIONS: tuple[str, ...] = (
    "A1", "A2", "A3", "A4", "A5", "A6", "A7",
    "B1", "B2", "B3", "B4", "B5", "B6", "B7",
    "C1", "C2", "C3", "C4", "C5", "C6", "C7",
    "D1", "D2", "D3", "D4", "D5", "D6", "D7",
    "E1", "E2", "E3", "E4", "E5", "E6", "E7",
    "F1", "F2", "F3", "F4", "F5", "F6", "F7",
    "G1", "G2", "G3", "G4", "G5", "G6", "G7",
    "↑", "↓", "←", "→",
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "0",
)

IGNORE_CONFIG_FILENAME = "ignore_combinations.json"

SOURCE_SOUND_MAP: dict[str, str] = {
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

ROMAJI_PREFERRED_OVERRIDES: dict[str, str] = {
    "o": "お",
    "ye": "いぇ",
    "n": "ん",
    "va": "ヴぁ",
    "vi": "ヴぃ",
    "vu": "ヴ",
    "ve": "ヴぇ",
    "vo": "ヴぉ",
    "ra": "ら",
    "ri": "り",
    "ru": "る",
    "re": "れ",
    "ro": "ろ",
    "rya": "りゃ",
    "ryu": "りゅ",
    "rye": "りぇ",
    "ryo": "りょ",
}

REVERSE_SOUND_MAP: dict[str, str] = {}
for _kana, _romaji in SOURCE_SOUND_MAP.items():
    REVERSE_SOUND_MAP.setdefault(_romaji, _kana)
REVERSE_SOUND_MAP.update(ROMAJI_PREFERRED_OVERRIDES)
REVERSE_SOUND_KEYS: tuple[str, ...] = tuple(
    sorted(REVERSE_SOUND_MAP.keys(), key=len, reverse=True)
)
ROMAJI_RE = re.compile(r"[A-Za-z]")
R_SYLLABLES = ("rya", "ryu", "rye", "ryo", "ra", "ri", "ru", "re", "ro")

# Protect n + ny* and n + r/ry* syllables from n-prefixed custom/Kanji overrides
N_NY_SYLLABLES: tuple[tuple[str, str], ...] = (
    ("nnya", "んにゃ"),
    ("nnyu", "んにゅ"),
    ("nnye", "んにぇ"),
    ("nnyo", "んにょ"),
    ("nya", "にゃ"),
    ("nyu", "にゅ"),
    ("nye", "にぇ"),
    ("nyo", "にょ"),
    ("nrya", "んりゃ"),
    ("nryu", "んりゅ"),
    ("nrye", "んりぇ"),
    ("nryo", "んりょ"),
    ("nra", "んら"),
    ("nri", "んり"),
    ("nru", "んる"),
    ("nre", "んれ"),
    ("nro", "んろ"),
)

# Literal Kana n + r/ry* guard so existing/partial Kana names aren't mangled
KANA_N_R_GUARDS: tuple[tuple[str, str], ...] = (
    ("んりゃ", "んりゃ"),
    ("んりゅ", "んりゅ"),
    ("んりぇ", "んりぇ"),
    ("んりょ", "んりょ"),
    ("んら", "んら"),
    ("んり", "んり"),
    ("んる", "んる"),
    ("んれ", "んれ"),
    ("んろ", "んろ"),
)


def load_custom_conversions(folder: Path) -> dict[str, str]:
    merged = {k.lower(): v for k, v in CUSTOM_CONVERSIONS.items()}
    cfg = folder / CUSTOM_CONFIG_FILENAME
    if cfg.is_file():
        data = json.loads(cfg.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"{CUSTOM_CONFIG_FILENAME} must contain a JSON object.")
        for k, v in data.items():
            if isinstance(k, str) and isinstance(v, str):
                merged[k.lower()] = v
    merged.pop("r", None)
    return merged


def load_kanji_reverse_map(folder: Path) -> dict[str, str]:
    raw: dict[str, str | list[str]] = dict(KANJI_REVERSE_MAP)
    cfg = folder / KANJI_REVERSE_CONFIG_FILENAME
    if cfg.is_file():
        data = json.loads(cfg.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"{KANJI_REVERSE_CONFIG_FILENAME} must contain a JSON object.")
        raw.update(data)

    resolved: dict[str, str] = {}
    for k, v in raw.items():
        if not isinstance(k, str):
            continue
        key_clean = k.strip("_").lower()
        if not key_clean or key_clean == "r":
            continue
        if isinstance(v, str) and v:
            resolved[key_clean] = v
        elif isinstance(v, list) and v and isinstance(v[0], str):
            resolved[key_clean] = v[0]
    return resolved


def load_ignore_combinations(folder: Path) -> tuple[str, ...]:
    merged = [item.lower() for item in IGNORE_COMBINATIONS if item]
    cfg = folder / IGNORE_CONFIG_FILENAME
    if cfg.is_file():
        data = json.loads(cfg.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError(f"{IGNORE_CONFIG_FILENAME} must contain a JSON array.")
        merged.extend(x.lower() for x in data if isinstance(x, str) and x)
    return tuple(sorted(set(merged), key=len, reverse=True))


def _matches_syllable(
    text: str,
    pos: int,
    priority_keys: tuple[str, ...],
    priority_map: dict[str, str],
) -> tuple[str, str] | None:
    for k in priority_keys:
        if text.startswith(k, pos):
            return k, priority_map[k]
    for k in REVERSE_SOUND_KEYS:
        if text.startswith(k, pos):
            return k, REVERSE_SOUND_MAP[k]
    return None


def romaji_to_kana_or_kanji(
    text: str,
    custom_map: dict[str, str] | None = None,
    kanji_map: dict[str, str] | None = None,
    ignore_combos: tuple[str, ...] = (),
) -> str:
    kanji = {k: v for k, v in (kanji_map or {}).items() if k != "r"}
    # Drop lowercase n_r / n_hh / n_x keys that collide with nra/nrya unless exact case is used
    custom = {
        k: v
        for k, v in (custom_map or {}).items()
        if k not in ("r", "n_r", "n_hh", "n_x")
    }

    kanji_keys = tuple(sorted(kanji.keys(), key=len, reverse=True))
    custom_keys = tuple(sorted(custom.keys(), key=len, reverse=True))
    ignore_keys = tuple(sorted((k.lower() for k in ignore_combos if k), key=len, reverse=True))

    # Preserve leading and trailing underscores on the stem; convert only the middle
    stripped = text.strip("_")
    leading_len = len(text) - len(text.lstrip("_"))
    trailing_len = len(text) - len(text.rstrip("_"))
    leading_underscores = text[:leading_len] if leading_len else "_"
    trailing_underscores = text[len(text) - trailing_len :] if trailing_len else ""

    lowered = stripped.lower()
    out: list[str] = []
    i = 0
    n = len(lowered)

    while i < n:
        # 0a. Protect literal Kana ん + r/ry* sequences
        matched_kana_guard = next(
            ((k, v) for k, v in KANA_N_R_GUARDS if stripped.startswith(k, i)),
            None,
        )
        if matched_kana_guard is not None:
            k, v = matched_kana_guard
            out.append(v)
            i += len(k)
            continue

        # 0b. Protect n + ny* and n + r/ry* syllables from n-prefixed custom/Kanji overrides
        matched_ny = next(
            (
                (romaji_key, kana_val)
                for romaji_key, kana_val in N_NY_SYLLABLES
                if lowered.startswith(romaji_key, i)
            ),
            None,
        )
        if matched_ny is not None:
            romaji_key, kana_val = matched_ny
            out.append(kana_val)
            i += len(romaji_key)
            continue

        # 1. Explicit Kanji overrides first
        matched_kanji = next((k for k in kanji_keys if lowered.startswith(k, i)), None)
        if matched_kanji is not None:
            out.append(kanji[matched_kanji])
            i += len(matched_kanji)
            continue

        # 2. Custom conversions (includes a_br, a_R, rra, rr-, etc.)
        matched_custom = next((k for k in custom_keys if lowered.startswith(k, i)), None)
        if matched_custom is not None:
            out.append(custom[matched_custom])
            i += len(matched_custom)
            continue

        # 3. Ignore combinations (A1-G7, arrows)
        ignored = next((k for k in ignore_keys if lowered.startswith(k, i)), None)
        if ignored is not None:
            out.append(stripped[i : i + len(ignored)])
            i += len(ignored)
            continue

        # 4. Standard R-syllables (rya -> りゃ, ra -> ら, etc.)
        matched_r = next((syl for syl in R_SYLLABLES if lowered.startswith(syl, i)), None)
        if matched_r is not None:
            out.append(REVERSE_SOUND_MAP[matched_r])
            i += len(matched_r)
            continue

        ch = lowered[i]

        # 5. Remove interior underscores between characters
        if ch == "_":
            i += 1
            continue

        # 6. Syllabic-n & sokuon helpers (keep double-r literal instead of っ)
        if lowered.startswith("n'", i):
            out.append("ん")
            i += 2
            continue
        if lowered.startswith("ltu", i):
            out.append("っ")
            i += 3
            continue
        if ch in "bcdfghjklmnpqstvwxyz" and i + 1 < n and lowered[i + 1] == ch:
            after = _matches_syllable(lowered, i + 1, kanji_keys, kanji)
            if after is not None:
                out.append("っ")
                i += 1
                continue

        # 7. Base Romaji -> Kana lookup
        matched_sound = next((k for k in REVERSE_SOUND_KEYS if lowered.startswith(k, i)), None)
        if matched_sound is not None:
            out.append(REVERSE_SOUND_MAP[matched_sound])
            i += len(matched_sound)
            continue

        out.append(stripped[i])
        i += 1

    return f"{leading_underscores}{''.join(out)}{trailing_underscores}"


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
    pct = 100.0 if total <= 0 else (current / total) * 100.0
    filled = width if total <= 0 else int(round((current / total) * width))
    remaining = 0 if total <= 0 else max(0, total - current)
    bar = "#" * filled + "-" * (width - filled)
    line = f"[{bar}] {pct:5.1f}% | Processing {current}/{total} ({remaining} left)"
    if status:
        line += f" | {status}"
    pad = " " * max(0, last_line_len - len(line))
    sys.stdout.write(f"\r{line}{pad}")
    sys.stdout.flush()
    return len(line)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert Romaji in .wav/.frq filenames one folder deep to Kana/Kanji."
    )
    parser.add_argument("--dry-run", action="store_true", help="Preview renames only.")
    args = parser.parse_args()

    folder = Path(__file__).resolve().parent
    custom_map = load_custom_conversions(folder)
    kanji_map = load_kanji_reverse_map(folder)
    ignore_combos = load_ignore_combinations(folder)
    merged_keys = set(custom_map) | set(kanji_map)
    override_pattern = (
        "|".join(re.escape(k) for k in sorted(merged_keys, key=len, reverse=True))
        if merged_keys
        else ""
    )

    target_files = collect_one_level_deep_files(folder, TARGET_EXTENSIONS)
    candidates: list[tuple[Path, Path]] = []

    for src in target_files:
        has_romaji = bool(ROMAJI_RE.search(src.stem))
        has_override = bool(
            override_pattern and re.search(override_pattern, src.stem, re.IGNORECASE)
        )
        if not (has_romaji or has_override):
            continue

        if src.suffix.lower() == ".frq" and src.stem.lower().endswith("_wav"):
            converted = romaji_to_kana_or_kanji(
                src.stem[:-4],
                custom_map=custom_map,
                kanji_map=kanji_map,
                ignore_combos=ignore_combos,
            )
            new_stem = f"{converted}_wav"
        else:
            new_stem = romaji_to_kana_or_kanji(
                src.stem,
                custom_map=custom_map,
                kanji_map=kanji_map,
                ignore_combos=ignore_combos,
            )

        # Ensure converted filenames start with a single leading underscore
        if not new_stem.startswith("_"):
            new_stem = f"_{new_stem}"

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
        status = f"{src.parent.name}/{src.name} -> {dst.name}"
        last_len = render_progress_bar(idx, total, status=status, last_line_len=last_len)
        if not args.dry_run:
            src.rename(dst)
        renamed += 1

    sys.stdout.write("\n")
    sys.stdout.flush()
    print(f"Done. {'Previewed' if args.dry_run else 'Renamed'} {renamed} file(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())