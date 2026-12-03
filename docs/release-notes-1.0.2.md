<!-- SPDX-License-Identifier: LGPL-2.1-or-later -->

# Greek–English Bilingual Dictionary 1.0.2

Released 2026-12-03. Writer/Calc visual smoke check accepted based on the user's
report.

Two languages. One dictionary. This native Hunspell dictionary checks Greek
and British English together, including correction suggestions, while the
whole sentence uses Greek (Greece) or English (UK) as its document language.

## Changes from the preserved 1.0.1 prototype

- Preserve original dictionary attribution and comments, and ship full licence
  texts and corresponding editable source inside the OXT.
- Reject unsupported encodings/directives, invalid counts and unsupported flags
  before replacing output. Stage complete files and roll back handled errors.
- Build repeatable OXT files and test rebuilding from their embedded source.
- Keep vocabulary and active affix directives unchanged from the prototype.
- Keep extension identifier and `el`, `el-GR`, `en-GB` registration unchanged.

The dictionary and original project code/docs use LGPL-2.1-or-later. Original
source grants and credits remain intact; see LICENSE and NOTICE.

## Validation and limitations

Regression tests cover mixed spelling, errors, suggestions, morphology,
dictionary structure, XML/OXT integrity, notice/source preservation and failure
handling. Headless checks on Fedora 44 / LibreOffice 26.2.7.3 passed Writer/Calc
text and language persistence, a process restart, upgrade and removal.

The user reported that the opened Writer/Calc samples seemed to work; this
is a visual smoke check, not exhaustive menu validation. Windows and macOS
remain untested. This is spelling support, not grammar checking,
language detection or bilingual hyphenation. The tests do not establish full
equivalence to the original dictionaries or all other installed extensions.

## Installation and rollback

Use Tools → Extensions → Add to install `GreekEnglish.oxt` for your user,
then exit all LibreOffice windows and restart. Set the text/cell language to
Greek (Greece) or English (UK). No administrator privileges are needed.
See the [installation guide](https://github.com/TheBlindBarber/hunspell-el-en/blob/v1.0.2/docs/installation.md)
for examples and troubleshooting.

To remove, use Extensions → Remove and restart. To return to 1.0.1, remove
the candidate, install the preserved prototype OXT, and restart. Original system
dictionaries remain installed throughout.
