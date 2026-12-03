# SPDX-License-Identifier: LGPL-2.1-or-later

#!/usr/bin/env python3

from pathlib import Path
from artifacts import publish
from validation import aff_lines, validate_aff, validate_dic

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "output"


def read_aff(language):
    text = (BASE / f"{language}.aff").read_text(
        encoding="utf-8"
    )
    lines = aff_lines(text)
    validate_aff(lines, language)
    return lines


def read_dic(language, aff):
    text = (BASE / f"{language}.dic").read_text(
        encoding="utf-8"
    )
    entries = validate_dic(text, validate_aff(aff, language), language,
                           allow_flags=language != 'el_GR')

    print(
        f"{language}: {len(entries):,} entries "
        "(count validated)"
    )

    return entries


def get_setting(lines, directive):
    for line in lines:
        if line.split(maxsplit=1)[0] == directive:
            return line.split(maxsplit=1)[1]
    return ""


def get_table(lines, directive):
    rows = [
        line.split(maxsplit=1)[1]
        for line in lines
        if line.split(maxsplit=1)[0] == directive
    ]

    if not rows:
        return []

    declared = int(rows[0])
    entries = rows[1:]

    if declared != len(entries):
        raise ValueError(
            f"{directive}: expected {declared} rows, "
            f"found {len(entries)}"
        )

    return entries


def unique(items):
    return list(dict.fromkeys(items))


# Read source dictionaries
gr_aff = read_aff("el_GR")
en_aff = read_aff("en_GB")

gr_dic = read_dic("el_GR", gr_aff)
en_dic = read_dic("en_GB", en_aff)

# Merge dictionary entries
entries = unique(gr_dic + en_dic)

dic_path = OUTPUT / "el_en.dic"

# Merge suggestion characters
try_chars = "".join(unique(
    get_setting(gr_aff, "TRY")
    + get_setting(en_aff, "TRY")
))

# Merge additional word characters
word_chars = "".join(unique(
    get_setting(gr_aff, "WORDCHARS")
    + get_setting(en_aff, "WORDCHARS")
))

# Merge replacement and character mapping tables
rep = unique(
    get_table(gr_aff, "REP")
    + get_table(en_aff, "REP")
)

maps = unique(
    get_table(gr_aff, "MAP")
    + get_table(en_aff, "MAP")
)

# Preserve English morphological rules
affix_rules = [
    line for line in en_aff
    if line.split(maxsplit=1)[0] in ('PFX', 'SFX')
]

# Generate bilingual affix file
aff = [
    "# Greek-English bilingual Hunspell dictionary",
    "# Generated from el_GR and en_GB",
    "# SPDX-License-Identifier: LGPL-2.1-or-later",
    "# Modified 2026-12-03: bilingual merge and UTF-8 conversion; see NOTICE.",
    "# Both el_en.aff and el_en.dic are covered; see el_en.dic.license.",
    "",
]
for language in ('el_GR', 'en_GB'):
    aff.append(f'# Original comments from {language}.aff:')
    aff.extend(line for line in (BASE / f'{language}.aff').read_text(encoding='utf-8').splitlines()
               if line.lstrip().startswith('#'))
aff.extend(['', 'SET UTF-8', f'TRY {try_chars}'])

if word_chars:
    aff.append(f"WORDCHARS {word_chars}")

aff.extend(["", f"REP {len(rep)}"])
aff.extend(f"REP {row}" for row in rep)

if maps:
    aff.extend(["", f"MAP {len(maps)}"])
    aff.extend(f"MAP {row}" for row in maps)

aff.extend(["", "# English morphological rules"])
aff.extend(affix_rules)

aff_path = OUTPUT / "el_en.aff"
publish(OUTPUT, {
    'el_en.aff': ("\n".join(aff) + "\n").encode('utf-8'),
    'el_en.dic': (f"{len(entries)}\n" + "\n".join(entries) + "\n").encode('utf-8'),
    'el_en.dic.license': (BASE / 'NOTICE').read_bytes(),
})

print()
print("Build completed.")
print(f"Combined entries: {len(entries):,}")
print(f"Replacement rules: {len(rep):,}")
print(f"Character mappings: {len(maps):,}")
print(f"Affix directive lines: {len(affix_rules):,}")
print()
print(f"Dictionary: {dic_path}")
print(f"Affix file: {aff_path}")

