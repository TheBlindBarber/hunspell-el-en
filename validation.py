# SPDX-License-Identifier: LGPL-2.1-or-later
"""Validate the source subset this bilingual merger can preserve."""

import string


FLAGS = set(string.ascii_letters + string.digits + '+-')


def aff_lines(text):
    return [line.strip() for line in text.splitlines()
            if line.strip() and not line.lstrip().startswith('#')]


def validate_aff(lines, label):
    rows = [line.split('#', 1)[0].split() for line in lines]
    allowed = {'SET', 'TRY', 'WORDCHARS', 'REP', 'MAP', 'PFX', 'SFX'}
    for row in rows:
        if not row or row[0] not in allowed:
            raise ValueError(f'{label}: unsupported directive: {row}')
    for directive in ('SET', 'TRY', 'WORDCHARS'):
        settings = [row for row in rows if row[0] == directive]
        required = directive in ('SET', 'TRY')
        if len(settings) > 1 or (required and not settings):
            raise ValueError(f'{label}: expected one {directive} setting')
        if settings and (len(settings[0]) != 2 or
                         (directive == 'SET' and settings[0][1] != 'UTF-8')):
            raise ValueError(f'{label}: invalid {directive}; sources must be UTF-8')
    for directive in ('REP', 'MAP'):
        table = [row for row in rows if row[0] == directive]
        if not table:
            continue
        if len(table[0]) != 2 or not table[0][1].isascii() or not table[0][1].isdigit():
            raise ValueError(f'{label}: invalid {directive} count')
        if int(table[0][1]) != len(table) - 1:
            raise ValueError(f'{label}: {directive} count mismatch')
        width = 3 if directive == 'REP' else 2
        if any(len(row) != width for row in table[1:]):
            raise ValueError(f'{label}: invalid {directive} row')
    return validate_affixes(rows, label)


def validate_affixes(rows, label):
    flags = set()
    for directive in ('PFX', 'SFX'):
        rules = [row for row in rows if row[0] == directive]
        seen = set()
        i = 0
        while i < len(rules):
            header = rules[i]
            if (len(header) != 4 or header[1] not in FLAGS or
                    header[2] not in ('Y', 'N') or not header[3].isascii() or
                    not header[3].isdigit() or header[1] in seen):
                raise ValueError(f'{label}: invalid {directive} header: {header}')
            flag, count = header[1], int(header[3])
            seen.add(flag)
            flags.add(flag)
            body = rules[i + 1:i + count + 1]
            if len(body) != count:
                raise ValueError(f'{label}: {directive} {flag} count mismatch')
            for row in body:
                if len(row) != 5 or row[1] != flag or '/' in row[3]:
                    raise ValueError(f'{label}: invalid {directive} rule or unsupported continuation class: {row}')
            i += count + 1
    return flags


def validate_dic(text, flags, label, allow_flags=True):
    lines = text.splitlines()
    if not lines or not lines[0].isascii() or not lines[0].isdigit():
        raise ValueError(f'{label}: invalid dictionary count')
    entries = [line for line in lines[1:] if line.strip()]
    if int(lines[0]) != len(entries):
        raise ValueError(f'{label}: dictionary count mismatch')
    for entry in entries:
        if '\t' in entry:
            raise ValueError(f'{label}: unsupported morphology fields: {entry}')
        if '/' not in entry:
            continue
        word, entry_flags = entry.split('/', 1)
        if not allow_flags or not word or not entry_flags or not set(entry_flags) <= flags:
            raise ValueError(f'{label}: unsupported or undefined dictionary flags: {entry}')
    return entries
