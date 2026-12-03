<!-- SPDX-License-Identifier: LGPL-2.1-or-later -->

# Current task status — 2026-12-03

## Completed

- Verified full prototype backup and local Git baseline.
- Automated mixed-text, correction, morphology, source-count, XML/OXT,
  repeatability and failure-handling tests (26 tests passing).
- Minimal build validation and staged output/rollback safeguards.
- Exact Fedora source reconstruction and UTF-8 input verification.
- Data-licensing investigation: common LGPL 2.1 route supported by original
  notices; full source provenance and licence texts recorded.
- Original comments/notices and editable corresponding source in candidate OXT.
- Headless LibreOffice spelling/suggestions in Greek and English locales.
- Writer/Calc text and document-language persistence across process restart.
- Isolated extension upgrade and removal/restoration, with system dictionaries
  left installed throughout.
- Installation, troubleshooting, limitations and release-preparation documents.
- LGPL-2.1-or-later approved for original project scripts, tests and docs;
  licence statements and source-file notices applied.

## Partial / pending

- LibreOffice visual acceptance: four sample documents launched in the separate
  manual-test profile; user confirmation of underlines/right-click menus pending.
- Final release: verify the rebuilt/checksummed candidate and visual checks;
  explicit approval needed before creating/pushing a repository or release.
- Windows/macOS: untested. These are future validation targets, not a basis for
  claiming current compatibility. Broader corpus/suggestion equivalence is also
  outside the validation completed so far.

The working installed extension and original output files remain untouched.
The current candidate is local under `candidate/` and is not published.
