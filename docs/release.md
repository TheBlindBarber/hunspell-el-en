# Local release preparation

Nothing has been pushed, uploaded or published. The proposed public project
name is `TheBlindBarber/hunspell-el-en` (using the connected GitHub account),
with title **Greek–English Bilingual Dictionary for
LibreOffice** and tagline **Two languages. One dictionary.** No repository
visibility or remote has been configured. A read-only lookup returned no
existing repository at that name on 2026-12-03; creating it still needs approval.

## Prepared material

- Version 1.0.2 OXT with original notices, licence texts and editable source.
- Reproducible build/package scripts, regression and optional UNO checks.
- Source provenance, licensing evidence, changelog, installation and limitations.
- Preserved prototype and local commits, with dictionary data excluded from Git.

## Decisions/checks required before publication

1. Finish visual Writer/Calc acceptance in the isolated profile. Broader
   platforms can remain explicitly untested; do not claim their compatibility.
2. Approve a licence for project-authored scripts/docs. Proposed:
   LGPL-2.1-or-later, matching the dictionary's common distribution route.
   Replace the pending paragraph in LICENSE and add source-file licence notices
   after approval. Upstream data notices stay intact.
3. Rebuild the final candidate after that licence decision, rerun regression
   and integration checks as appropriate, and record its SHA-256 checksum.
4. Approve the exact repository owner/name/visibility and release artifacts.
   Publication requires a separate explicit user instruction.

The proposed release attachment is the OXT (with corresponding source already
embedded), plus SHA256SUMS and release notes. The code repository can omit raw
dictionary data; explain extraction/preparation of the exact source inputs in
its build instructions. A GitHub Actions workflow is not prepared yet: a clean
runner needs an explicit source-retrieval/preparation step and a chosen target
environment. Do not add a workflow that silently tests different upstream data.
