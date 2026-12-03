#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""Check real LibreOffice services/documents using disposable user profiles."""

from contextlib import contextmanager
import json
from pathlib import Path
import re
import subprocess
import tempfile
import time
import uuid
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import uno
from com.sun.star.beans import PropertyValue
from com.sun.star.connection import NoConnectException
from com.sun.star.lang import Locale


ROOT = Path(__file__).resolve().parents[1]
CORRECT = ('Η εγκατάσταση του database server ολοκληρώθηκε με επιτυχία.\n'
           'Το configuration file βρίσκεται στον κατάλογο του application.\n'
           'Καλημέρα, good morning.')
MORPHOLOGY = ('walking walked walks computers databases receiving '
              'γράφω γράφεις γράφουμε έγραψα άνθρωπος άνθρωποι ανθρώπων')
ERRORS = {'καλημέρρα': 'καλημέρα', 'databaze': 'database', 'recieve': 'receive',
          'enviroment': 'environment', 'computter': 'computer'}
LOCALES = [('el', 'GR', 1032), ('en', 'GB', 2057)]


def prop(name, value):
    return PropertyValue(Name=name, Value=value)


def extension(profile, operation, target):
    result = subprocess.run(
        ['unopkg', operation, '-env:UserInstallation=' + profile.as_uri(),
         *(['--force', '--suppress-license'] if operation == 'add' else []), str(target)],
        text=True, capture_output=True, timeout=60,
    )
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    if operation == 'add':
        with ZipFile(target) as archive:
            description = ET.fromstring(archive.read('description.xml'))
            ns = {'d': 'http://openoffice.org/extensions/description/2006'}
            expected = description.find('d:version', ns).get('value')
        listing = subprocess.run(
            ['unopkg', 'list', '-env:UserInstallation=' + profile.as_uri(),
             'org.hunspell.bilingual.el-en'], text=True, capture_output=True, timeout=60,
        )
        assert listing.returncode == 0, listing.stderr
        assert 'Version: ' + expected in listing.stdout, listing.stdout
        assert 'is registered: yes' in listing.stdout, listing.stdout


@contextmanager
def office(profile, log):
    pipe = 'hunspell_' + uuid.uuid4().hex
    with log.open('a') as output:
        process = subprocess.Popen([
            'soffice', '-env:UserInstallation=' + profile.as_uri(),
            '--headless', '--norestore', '--nodefault', '--nologo',
            '--accept=pipe,name=' + pipe + ';urp;StarOffice.ServiceManager',
        ], stdout=output, stderr=output)
        desktop = None
        try:
            local = uno.getComponentContext()
            resolver = local.ServiceManager.createInstanceWithContext(
                'com.sun.star.bridge.UnoUrlResolver', local)
            deadline = time.monotonic() + 30
            while True:
                try:
                    context = resolver.resolve('uno:pipe,name=' + pipe + ';urp;StarOffice.ComponentContext')
                    break
                except NoConnectException:
                    if process.poll() is not None or time.monotonic() > deadline:
                        raise RuntimeError('LibreOffice startup failed; see ' + str(log))
                    time.sleep(0.1)
            desktop = context.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', context)
            manager = context.ServiceManager.createInstanceWithContext(
                'com.sun.star.linguistic2.LinguServiceManager', context)
            yield desktop, manager.getSpellChecker()
        finally:
            try:
                if desktop is not None:
                    desktop.terminate()
            finally:
                try:
                    process.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    process.terminate()
                    process.wait(timeout=10)


def spelling(spell):
    results = {}
    for language, country, language_id in LOCALES:
        locale = Locale(language, country, '')
        assert spell.hasLocale(locale), (language, country)
        # UNO exposes legacy XSpellChecker1 first here; its methods take language IDs.
        for word in re.findall(r'[^\W\d_]+', CORRECT + ' ' + MORPHOLOGY):
            assert spell.isValid(word, language_id, ()), (language, word)
        alternatives = {}
        for word, expected in ERRORS.items():
            assert not spell.isValid(word, language_id, ()), (language, word)
            suggestions = spell.spell(word, language_id, ()).getAlternatives()
            assert suggestions and suggestions[0] == expected, (language, word, suggestions)
            alternatives[word] = list(suggestions)
        results[language + '-' + country] = alternatives
    return results


def cross_language_status(spell):
    return {'english_under_greek': bool(spell.isValid('database', 1032, ())),
            'greek_under_english': bool(spell.isValid('καλημέρα', 2057, ()))}


def documents(desktop, spell, directory, reopen):
    results = []
    for kind, suffix, filter_name in [('swriter', 'odt', 'writer8'), ('scalc', 'ods', 'calc8')]:
        for language, country, language_id in LOCALES:
            path = directory / f'{kind}-{language}-{country}.{suffix}'
            url = path.as_uri() if reopen else 'private:factory/' + kind
            doc = desktop.loadComponentFromURL(url, '_blank', 0, (prop('Hidden', True),))
            assert doc is not None, path
            try:
                locale = Locale(language, country, '')
                text = CORRECT + '\n' + ' '.join(ERRORS)
                if kind == 'swriter':
                    if not reopen:
                        doc.Text.String = text
                    target = doc.Text.createTextCursor()
                    target.gotoEnd(True)
                    actual_text = doc.Text.String
                else:
                    sheet = doc.Sheets.getByIndex(0)
                    target = sheet.getCellRangeByName('A1')
                    if not reopen:
                        target.String = text
                        target.IsTextWrapped = True
                        target.CharHeight = 12
                        sheet.Columns.getByIndex(0).Width = 22000
                        sheet.Rows.getByIndex(0).OptimalHeight = True
                    actual_text = target.String
                if not reopen:
                    target.CharLocale = locale
                    doc.storeAsURL(path.as_uri(), (prop('FilterName', filter_name),))
                actual_locale = target.CharLocale
                assert (actual_locale.Language, actual_locale.Country) == (language, country)
                assert actual_text == text, (kind, actual_text)
                bad = [word for word in re.findall(r'[^\W\d_]+', actual_text)
                       if not spell.isValid(word, language_id, ())]
                assert bad == list(ERRORS), (kind, language, bad)
                results.append({'document': path.name, 'locale': language + '-' + country,
                                'misspellings': bad, 'reopened': reopen})
            finally:
                doc.close(True)
    return results


def main():
    candidate = ROOT / 'candidate/output/GreekEnglish.oxt'
    prototype = ROOT / 'output/GreekEnglish.oxt'
    assert candidate.is_file() and prototype.is_file(), 'Build the separate candidate first.'
    directory = ROOT / 'candidate/validation'
    directory.mkdir(exist_ok=True)
    report = {'office_version': subprocess.check_output(['soffice', '--version'], text=True).strip(),
              'mode': 'headless UNO, isolated profile; no visual UI assertions'}
    with tempfile.TemporaryDirectory(prefix='hunspell-lo-') as temp:
        profile = Path(temp) / 'profile'
        log = directory / 'libreoffice.log'
        with office(profile, log) as (_, spell):
            before = cross_language_status(spell)
            assert not any(before.values()), before
            report['without_extension'] = before
        extension(profile, 'add', prototype)
        with office(profile, log) as (_, spell):
            report['prototype_1.0.1'] = spelling(spell)
        extension(profile, 'add', candidate)
        with office(profile, log) as (desktop, spell):
            report['candidate_1.0.2'] = spelling(spell)
            report['documents_saved'] = documents(desktop, spell, directory, False)
        with office(profile, log) as (desktop, spell):
            report['after_process_restart'] = spelling(spell)
            report['documents_reopened'] = documents(desktop, spell, directory, True)
        extension(profile, 'remove', 'org.hunspell.bilingual.el-en')
        with office(profile, log) as (_, spell):
            after = cross_language_status(spell)
            assert after == before, (before, after)
            assert spell.isValid('καλημέρα', 1032, ())
            assert spell.isValid('database', 2057, ())
            report['after_removal'] = after
    (directory / 'results.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print('PASS: bilingual spelling, suggestions, upgrade, restart, four documents and removal.')
    print('Report:', directory / 'results.json')


if __name__ == '__main__':
    main()
