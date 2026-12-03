<!-- SPDX-License-Identifier: LGPL-2.1-or-later -->

# Release publication

The user approved creation and code publication for the public repository
[TheBlindBarber/hunspell-el-en](https://github.com/TheBlindBarber/hunspell-el-en)
on 2026-12-03. The project title is **Greek–English Bilingual Dictionary for
LibreOffice** and the tagline is **Two languages. One dictionary.** The default
branch is `main`. The user subsequently authorised publication of release
`v1.0.2` with its OXT, checksums and release notes.

## Prepared material

- Version 1.0.2 OXT with original notices, licence texts and editable source.
- Reproducible build/package scripts, regression and optional UNO checks.
- Source provenance, licensing evidence, changelog, installation and limitations.
- Preserved prototype and local commits, with dictionary data excluded from Git.
- LGPL-2.1-or-later selected for original code/docs, with source-file notices.

## Release readiness

The Writer/Calc visual smoke check was accepted based on the user's report
on 2026-12-03. The original code/docs licence was approved on the same date;
upstream data notices stay intact. The candidate and checksums are generated
locally. Broader platforms remain explicitly untested.

Release `v1.0.2` is published at
https://github.com/TheBlindBarber/hunspell-el-en/releases/tag/v1.0.2 with
`GreekEnglish.oxt`, `SHA256SUMS` and `RELEASE_NOTES.md`. Publication was
authorised separately from repository creation. For future releases, obtain
the user's approval before pushing a new release or replacing assets.

The release attachment is the OXT (with corresponding source already
embedded), plus SHA256SUMS and release notes. The code repository can omit raw
dictionary data; explain extraction/preparation of the exact source inputs in
its build instructions. A GitHub Actions workflow is not prepared yet: a clean
runner needs an explicit source-retrieval/preparation step and a chosen target
environment. Do not add a workflow that silently tests different upstream data.
