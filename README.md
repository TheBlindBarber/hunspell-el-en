<!-- SPDX-License-Identifier: LGPL-2.1-or-later -->

# Greek–English bilingual Hunspell dictionary

Two languages. One dictionary.

This native dictionary combines Greek and British English spelling and correction
suggestions in one Hunspell dictionary for LibreOffice. It does not provide
grammar checking, automatic language identification or bilingual hyphenation.

The code repository is public at
[TheBlindBarber/hunspell-el-en](https://github.com/TheBlindBarber/hunspell-el-en).
Download [GreekEnglish.oxt v1.0.2](https://github.com/TheBlindBarber/hunspell-el-en/releases/download/v1.0.2/GreekEnglish.oxt)
and [SHA256SUMS](https://github.com/TheBlindBarber/hunspell-el-en/releases/download/v1.0.2/SHA256SUMS).
Install the OXT for your user through LibreOffice's Tools → Extensions → Add,
then restart LibreOffice. See the installation guide below for language settings.

## Build and test

Python 3 and Hunspell are required; there are no Python package dependencies.
The existing UTF-8 `el_GR.aff`, `el_GR.dic`, `en_GB.aff` and `en_GB.dic` files
must be alongside the scripts. These local inputs are excluded from Git.
Source download and encoding conversion are not automated yet.

For a complete buildable source tree, extract the candidate/release OXT:

```bash
python3 -m zipfile -e GreekEnglish.oxt greek-english-source
cd greek-english-source/sources
python3 -m unittest discover -s tests -v
python3 build.py
python3 package.py
```

The embedded `sources/` tree includes the exact UTF-8 dictionary inputs as
well as the scripts, tests, notices and licences. To build a Git checkout,
copy its four `el_GR.aff`, `el_GR.dic`, `en_GB.aff` and `en_GB.dic` files into
the checkout root first. Verify the OXT checksum before extracting it. Linux
developers also need Hunspell installed to run the spelling regression tests.

For user installation and troubleshooting, see
[installation.md](docs/installation.md). The [licensing review](docs/licensing.md)
records exact Fedora source provenance. [validation.md](docs/validation.md)
distinguishes automated evidence from user-reported visual acceptance, and
[release.md](docs/release.md) lists the publication gates.

```bash
cd ~/hunspell-bilingual
python3 -m unittest discover -s tests -v
python3 build.py
python3 package.py
```

Tests build and package in temporary directories, without replacing the working
output or touching the installed LibreOffice extension. They require the local
source dictionaries recorded in `baseline.json`. The checksum regression test
deliberately fails if a source update changes the generated dictionary; review
such an update before changing the baseline.

The optional `python3 scripts/check_libreoffice.py` exercises real LibreOffice
through the already installed UNO bindings. It uses disposable profiles and
the separate candidate; see validation.md for prerequisites and its limits.

The build produces `output/el_en.aff` and `output/el_en.dic`. Packaging produces
`output/GreekEnglish.oxt`, retaining the working prototype's identifier, configuration
and locale registration (`el`, `el-GR`, `en-GB`). Repeated builds with identical
inputs and the same Python/zlib environment produce identical bytes, including
the OXT ZIP metadata. Version 1.0.2 preserves source notices and includes
licences, editable source inputs and build scripts in the OXT. A rebuild does
not install or update the extension.

## Supported sources and failure handling

This is a merger for the inspected source dictionaries, not a general Hunspell
merger. Both must declare `SET UTF-8`. The supported directives are `SET`,
`TRY`, `WORDCHARS`, `REP`, `MAP`, `PFX` and `SFX`. Single-character ASCII flags
are supported; Greek dictionary entries must have no flags. English affix rules
are retained and unused Greek affix rules are omitted. Continuation classes,
explicit flag modes, tab-separated morphology fields and other directives are
rejected.

The scripts validate source counts, table/affix structure and dictionary flag
references before publishing. Complete output files are staged first, and a
handled replacement error rolls back files already replaced. If filesystem
errors also prevent rollback, the error reports a retained recovery directory
containing the previous files. The AFF/DIC pair
cannot be replaced as one filesystem transaction: after a power loss or forced
termination during publication, rebuild before using the output. Concurrent
builds in the same folder are not supported.

## Preserved baseline and rollback

`baseline.json` records source/output SHA-256 checksums, package versions and
the verified full prototype backup location. Local Git tracks scripts, tests
and documentation, not dictionary data, generated output or the backup.

To undo the safeguard implementation after it is committed:

```bash
git revert <safeguard-commit>
```

The exact commit is recorded in Git history and in the completion report.
The earlier regression-test commit can remain in place to verify the original
implementation. The original source and output files are also preserved in the
separate prototype backup; avoid overwriting them when restoring files.

## Validation and release limits

Automated tests cover the original mixed sentences, errors, first suggestions,
morphology, dictionary entry/affix-directive identity, extension contents/registration,
repeatability and failure handling. They do not establish complete equivalence
to the source dictionaries. Headless LibreOffice checks passed for the spelling
service, Writer/Calc document-language persistence, upgrade/restart and removal
on Fedora 44. The user reported that the Writer/Calc visual samples seemed to
work. This is a visual smoke check, not direct agent UI inspection or exhaustive
menu validation. Windows/macOS remain unverified. See the validation record
for the precise scope.

The exact Fedora sources and a common LGPL distribution route are documented
in [docs/licensing.md](docs/licensing.md). Original notices, full licence texts
and corresponding source are included in the released OXT. Original project
scripts, tests and documentation are
also licensed under LGPL-2.1-or-later; see LICENSE. Nothing
is pushed or published by the build scripts.
