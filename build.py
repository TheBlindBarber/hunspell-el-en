
#!/usr/bin/env python3

from pathlib import Path

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "output"
OUTPUT.mkdir(exist_ok=True)


def read_aff(language):
    lines = (BASE / f"{language}.aff").read_text(
        encoding="utf-8"
    ).splitlines()

    return [
        line.strip()
        for line in lines
        if line.strip()
        and not line.lstrip().startswith("#")
    ]


def read_dic(language):
    lines = (BASE / f"{language}.dic").read_text(
        encoding="utf-8"
    ).splitlines()

    declared = int(lines[0].strip())
    entries = [line for line in lines[1:] if line.strip()]

    print(
        f"{language}: {len(entries):,} entries "
        f"(declared: {declared:,})"
    )

    return entries


def get_setting(lines, directive):
    for line in lines:
        if line.startswith(directive + " "):
            return line.split(maxsplit=1)[1]
    return ""


def get_table(lines, directive):
    rows = [
        line.split(maxsplit=1)[1]
        for line in lines
        if line.startswith(directive + " ")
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

gr_dic = read_dic("el_GR")
en_dic = read_dic("en_GB")

# Ensure Greek entries do not reference affix flags
if any("/" in entry for entry in gr_dic):
    raise ValueError(
        "Greek dictionary contains flagged entries. "
        "The simplified merger cannot proceed."
    )

# Merge dictionary entries
entries = unique(gr_dic + en_dic)

dic_path = OUTPUT / "el_en.dic"

with dic_path.open("w", encoding="utf-8") as f:
    f.write(f"{len(entries)}\n")
    f.write("\n".join(entries) + "\n")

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
    if line.startswith(("PFX ", "SFX "))
]

# Generate bilingual affix file
aff = [
    "# Greek-English bilingual Hunspell dictionary",
    "# Generated from el_GR and en_GB",
    "",
    "SET UTF-8",
    f"TRY {try_chars}",
]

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
aff_path.write_text(
    "\n".join(aff) + "\n",
    encoding="utf-8"
)

print()
print("Build completed.")
print(f"Combined entries: {len(entries):,}")
print(f"Replacement rules: {len(rep):,}")
print(f"Character mappings: {len(maps):,}")
print(f"Affix directive lines: {len(affix_rules):,}")
print()
print(f"Dictionary: {dic_path}")
print(f"Affix file: {aff_path}")

