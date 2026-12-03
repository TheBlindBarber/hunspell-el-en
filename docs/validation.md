<!-- SPDX-License-Identifier: LGPL-2.1-or-later -->

# Validation record

Environment: home PC Chaos; Fedora 44; LibreOffice 26.2.7.3; Hunspell 1.7.6;
Python 3.14.10. Baseline package versions and hashes are in `baseline.json`.
Tests are performed on separate files/profiles, not the working installed
extension or personal documents.

## Automated regression checks

Run `python3 -m unittest discover -s tests -v`. The suite covers mixed Greek/
English recognition, errors, first suggestions, morphology, source structure,
dictionary counts, preserved notices, OXT XML/registration/source contents,
rebuilding identical artifacts from embedded source, repeatable packaging,
and handled publication/rollback failures. Dictionary entries remain byte
identical to the prototype; AFF directives remain identical with only comments
added. The original whole-file checksums are retained for backup verification.

## Real LibreOffice integration

Run `python3 scripts/check_libreoffice.py` after building the separate candidate.
It also requires the preserved prototype OXT at `output/GreekEnglish.oxt` to
exercise the 1.0.1-to-1.0.2 upgrade; do not overwrite that file with the candidate.
It requires the installed LibreOffice Python UNO bindings and `unopkg`; these
are integration-test requirements, not Python package dependencies of the build.
The installed system on Chaos already has them. No dependency is installed by
the test. On a restricted runner, run it in an environment that permits
LibreOffice's process/IPC operations.

The test uses disposable profiles and real headless LibreOffice processes:

1. Establish that the original dictionaries reject words from the other
   language under Greek (Greece) and English (UK).
2. Install prototype 1.0.1 in the disposable profile; verify spelling/suggestions.
3. Upgrade to candidate 1.0.2; check its version and registered status.
4. Check correct mixed text, morphology and misspellings in both locales;
   confirm all five expected first suggestions.
5. Create Writer ODT and Calc ODS documents in both locales, check text and
   document/cell language, and save them.
6. Terminate the process, start a new one with the same profile, reopen all
   four documents, and repeat text/language and spelling-service checks.
7. Remove the extension, restart, and verify original spelling behaviour returns.

The first complete run passed on 2026-12-03. Machine-readable results and four
sample documents are in `candidate/validation/`. The service checks use the
document's saved language; they do not assert visual underlines or menu items.
System dictionaries remain installed, so coexistence was exercised in this
environment. Complete equivalence, broad corpora and all other extension
combinations have not been tested.

## Manual visual acceptance — user-reported pass

On 2026-12-03 the user reported that the opened Writer and Calc samples
"seemed to work ok". This is recorded as acceptance of the visual smoke check
in the separate 1.0.2 profile. The agent did not inspect the UI directly, and
the report is not an item-by-item certification of every context-menu action.
Detailed suggestions, language persistence, restart, upgrade and removal are
covered separately by the automated service/document checks above.

### Procedure for repeating the visual check

Use the isolated manual profile prepared under `candidate/manual-profile`.
Do not install into the working profile just to perform this check. Launch
with the documented `-env:UserInstallation=...` switch, so it remains separate
even if your normal LibreOffice is already open.

For all four sample documents in `candidate/validation/`:

- Enable automatic spelling. The correct mixed lines should have no spelling
  underline; the five misspellings should be marked.
- Right-click the Greek error and English errors. Confirm the corrections
  documented in installation.md appear; test selecting a correction on a copy.
- In Calc, check the text cell while editing if needed to expose its spelling
  suggestions rather than the cell's normal context menu.
- Confirm the saved language is Greek (Greece) / English (UK), as named in
  the file. Close the isolated windows, reopen and repeat a suggestion check.

Record the actual observed result; do not infer UI success from the service
test. Windows/macOS remain untested and are not release compatibility claims.
