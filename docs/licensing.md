<!-- SPDX-License-Identifier: LGPL-2.1-or-later -->

# Licensing and source provenance

Reviewed on 2026-12-03 against the installed Fedora packages and their exact
source RPMs. This records the source evidence and the distribution approach;
it is not a claim that Fedora's package-wide licence label applies uniformly
to every dictionary in the package.

## Exact source chain

Greek: `hunspell-el-1:0.9-20.fc44.noarch`, from
[hunspell-el-0.9-20.fc44.src.rpm](https://kojipkgs.fedoraproject.org/packages/hunspell-el/0.9/20.fc44/src/hunspell-el-0.9-20.fc44.src.rpm).
Its source archive is `el_GR-0.9.zip`, dated 2015-03-14 in the upstream README.
The specification names
`http://ispell.math.upatras.gr/files/ooffice/el_GR-0.9.zip` as the original URL.
It copies the AFF and DIC without content patches. The original encoding is
ISO-8859-7. The upstream project is [Elspell](http://www.elspell.gr/).

British English: `hunspell-en-GB-0.20260225-2.fc44.noarch`, from
[hunspell-en-0.20260225-2.fc44.src.rpm](https://kojipkgs.fedoraproject.org/packages/hunspell-en/0.20260225/2.fc44/src/hunspell-en-0.20260225-2.fc44.src.rpm).
Despite that package's 2026 version, this particular `en_GB` source is the
separate `en_GB.zip` archive, R 1.18, dated 2005-04-11. The spec names
`http://download.services.openoffice.org/contrib/dictionaries/en_GB.zip`.
It is not the current LibreOffice British dictionary or the 2026 US wordlist.
Fedora applies, in order, these relevant patches:

1. `en_GB-singleletters.patch`
2. `en_GB.two_initial_caps.patch`
3. `hunspell-en-allow-non-typographical.marks.patch` (AFF)
4. `hunspell-en-calender.patch`
5. `en_IE.supplemental.patch`
6. `en_GB.etc.patch`

All six patches applied with `--fuzz=0`. Both reconstructed dictionaries
matched `/usr/share/hunspell` byte for byte. Decoding the originals with their
declared encoding, encoding as UTF-8, and changing the AFF `SET` line to
`SET UTF-8` reproduced all four local input files exactly. The source READMEs
also matched the installed documentation exactly. `rpmkeys --checksig` reported
source-RPM digests OK; this alone is not a source-RPM signature verification.
Checksums are in [provenance.json](../sources/provenance.json).

The exact source RPMs contain the archives, specs and patches and are the
reproducible retrieval points if the historical upstream URLs stop working.
Fedora specifications are also available for
[Greek](https://src.fedoraproject.org/rpms/hunspell-el/raw/f44/f/hunspell-el.spec)
and [English](https://src.fedoraproject.org/rpms/hunspell-en/raw/f44/f/hunspell-en.spec).

## What the actual notices permit

`notices/README_el_GR.txt` explicitly offers MPL 1.1, GPL 2 or later, or LGPL
2.1 or later as alternatives. Its newer licensing notice accompanies older
GPL-labelled history; preserve both rather than deleting that history.

`notices/README_en_GB.txt` declares LGPL for both the word list and affix file.
It credits Kevin Atkinson, David Bartlett, Brian Kelk and Andrew Brown. Its AFF
also declares LGPL and credits David Bartlett and Andrew Brown. No version is
specified there. The exact Fedora spec explains that this unversioned notice
is treated as LGPL with later versions available. Section 13 of the
[GNU LGPL 2.1](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html) permits
choosing a published LGPL version when an upstream notice specifies none.

The source-based conclusion is that LGPL 2.1 is a common permitted route for
these two inputs. The prepared merged dictionary uses LGPL-2.1-or-later,
preserving each input's original notices and alternative grants. The Fedora
English source package's other LGPL-only/BSD components are not copied into
this dictionary. Its package-wide SPDX conjunction must not be presented as
the individual British dictionary's licence.

## Distribution requirements implemented/prepared

- Keep original attribution, licence and warranty notices, including both
  source READMEs and AFF comments. Do not invent missing copyright years or
  substitute the project's authors for the dictionary contributors.
- Identify modified files and the modification date. The AFF header and DIC
  licence sidecar identify the 2026-12-03 bilingual derivation. A sidecar is
  used for the DIC because inserting prose would change its dictionary entries.
- Supply the LGPL 2.1 text and the GPL 2 text it references.
- Distribute the modified dictionary under the common LGPL route and allow
  recipients to modify and redistribute it on those terms.
- Include the editable inputs and the build/package scripts with the OXT,
  together with provenance, notices and licences. This supplies corresponding
  source directly rather than relying on a future written source offer.
- Record the derivation: UTF-8 conversion; exact-entry deduplication; merged
  TRY/WORDCHARS/REP/MAP; English affixes retained; unused Greek affixes omitted.
- Keep project-authored code and documentation distinct from upstream data.
  The owner approved LGPL-2.1-or-later for original code/docs on 2026-12-03.
  This separate grant does not imply an upstream data licence automatically
  grants rights to unrelated new code.

## Release status

The data licensing investigation has identified a compatible distribution
route. This does not authorise publication. Before public release, verify the
final OXT includes all listed material, finish the documented LibreOffice
checks, and obtain the user's
explicit publication approval. Windows/macOS compatibility must not be claimed
without testing.
