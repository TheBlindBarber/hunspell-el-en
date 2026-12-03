<!-- SPDX-License-Identifier: LGPL-2.1-or-later -->

# Install and use the bilingual dictionary

## Status and requirements

Version 1.0.2 is available from the
[GitHub release](https://github.com/TheBlindBarber/hunspell-el-en/releases/tag/v1.0.2).
Automated integration checks used Fedora 44 and LibreOffice 26.2.7.3. Windows and macOS
are targets, not verified platforms. The extension contains dictionary/config
data and editable source; it installs no native executable.

The system Greek and British English dictionaries were left installed during
integration testing. No administrator privileges or system dictionary changes
are required to install this as a user extension.

## User installation

1. Save your documents. In LibreOffice open **Tools → Extensions** (some versions
   call this **Extension Manager**) and choose **Add**.
2. Select `GreekEnglish.oxt`. Choose installation for your own user if asked.
   Review its licence/notice files. Confirm replacement if updating version
   1.0.1 of **Greek-English Bilingual Dictionary**.
3. Exit all LibreOffice windows and restart LibreOffice. This is important
   because dictionary state may remain cached in the running process.
4. In Writer, select the mixed text and set its text language to **Greek
   (Greece)** or **English (UK)** through the status-bar language selector or
   the character font/language settings. In Calc, select the cells and use
   **Format Cells → Font → Language**. Exact labels depend on version/UI layout.
5. Enable automatic spell checking, or use **Tools → Spelling** / **F7**.

The extension registers with `el`, `el-GR` and `en-GB`. It does not create a
new named bilingual language in the language picker. You can keep an entire
mixed sentence in one of the registered languages; English (US), Greek
polytonic and other language tags are outside this registration.

## Test text and expected result

```text
Η εγκατάσταση του database server ολοκληρώθηκε με επιτυχία.
Το configuration file βρίσκεται στον κατάλογο του application.
Καλημέρα, good morning.

καλημέρρα databaze recieve enviroment computter
```

The first three lines should pass. The last line should be flagged, with these
first suggestions: `καλημέρα`, `database`, `receive`, `environment`, `computer`.
Repeat with Greek (Greece) and English (UK), then save, exit LibreOffice
completely and reopen. In Calc, use a text cell rather than a formula; enter
cell text editing if the spelling UI does not show a suggestion context menu.

## Upgrade, removal and rollback

Install the newer OXT through Extensions using the same user scope, then
restart LibreOffice. The identifier remains `org.hunspell.bilingual.el-en`.
There is no auto-update feed or service in this project.

To remove, select **Greek-English Bilingual Dictionary** in Extensions,
choose **Remove**, then restart. The original dictionaries remain installed;
normal single-language checking should return. This sequence passed in an
isolated Fedora profile. User-added words and other extensions can affect the
result in an existing profile.

To return to the preserved prototype, remove the candidate and install the
backup `GreekEnglish.oxt`, then restart. Keep your document language settings;
the extension does not alter document text or delete personal dictionaries.

## If spelling does not work

- Confirm the extension is enabled and LibreOffice was fully restarted.
- Check the text/cell language is Greek (Greece) or English (UK), not None or
  English (US). A language with no dictionary can appear to accept everything.
- In **Tools → Options → Languages and Locales → Writing Aids**, check spelling
  services are enabled. On macOS this is under LibreOffice settings/preferences.
- Verify automatic checking is enabled, or run F7. Custom dictionaries,
  ignored words and other language extensions can change which errors appear.
- This extension checks spelling, not grammar or language identity. A word
  accepted in either vocabulary will pass, even when it is wrong in context.

References: LibreOffice's [Extensions help](https://help.libreoffice.org/latest/en-US/text/shared/01/packagemanager.html),
[Writing Aids](https://help.libreoffice.org/latest/en-US/text/shared/optionen/01010400.html)
and [Spelling help](https://help.libreoffice.org/latest/en-US/text/shared/01/06010000.html).
