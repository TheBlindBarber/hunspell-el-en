# SPDX-License-Identifier: LGPL-2.1-or-later
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]


def copy_support_files(folder):
    for name in ('NOTICE', 'LICENSE', 'README.md', 'CHANGELOG.md', 'baseline.json'):
        shutil.copy2(ROOT / name, folder / name)
    for name in ('licenses', 'notices', 'docs', 'sources', 'tests', 'scripts'):
        shutil.copytree(ROOT / name, folder / name, ignore=shutil.ignore_patterns('__pycache__'))


def run_script(folder, name):
    return subprocess.run(
        ['python3', str(folder / name)], cwd=folder,
        capture_output=True, text=True, timeout=60,
    )


class RegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.folder = Path(cls.temp.name)
        copy_support_files(cls.folder)
        for pattern in ('*.py', '*.aff', '*.dic'):
            for source in ROOT.glob(pattern):
                shutil.copy2(source, cls.folder)
        result = run_script(cls.folder, 'build.py')
        if result.returncode:
            raise AssertionError(result.stdout + result.stderr)

    def spell(self, text, mode='-l'):
        result = subprocess.run(
            ['hunspell', '-i', 'UTF-8', '-d',
             str(self.folder / 'output/el_en'), mode],
            input=text + '\n', capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, '')
        return result.stdout

    def test_dictionary_entries_and_affix_directives_match_baseline(self):
        hashes = json.loads((ROOT / 'baseline.json').read_text())['sha256']
        for ext in ('aff', 'dic'):
            name = f'output/el_en.{ext}'
            data = (self.folder / name).read_bytes()
            if ext == 'aff':
                data = ('\n'.join(line for line in data.decode().splitlines()
                                  if line.strip() and not line.lstrip().startswith('#')) + '\n').encode()
                expected = json.loads((ROOT / 'baseline.json').read_text())['aff_directives_sha256']
            else:
                expected = hashes[name]
            self.assertEqual(hashlib.sha256(data).hexdigest(), expected)

    def test_correct_mixed_sentence(self):
        self.assertEqual(self.spell('Η εγκατάσταση του database server ολοκληρώθηκε με επιτυχία.'), '')

    def test_incorrect_mixed_sentence(self):
        self.assertEqual(
            self.spell('Η εγκατάστασι του databaze server ολοκληρόθηκε με επιτυχία.'),
            'εγκατάστασι\ndatabaze\nολοκληρόθηκε\n',
        )

    def test_suggestions_in_both_languages(self):
        lines = self.spell('καλημέρρα databaze recieve enviroment computter', '-a').splitlines()[1:]
        actual = [line.split(': ', 1)[1].split(', ')[0] for line in lines if line.startswith('& ')]
        self.assertEqual(actual, ['καλημέρα', 'database', 'receive', 'environment', 'computer'])

    def test_morphology(self):
        self.assertEqual(self.spell(
            'walking walked walks computers databases receiving '
            'γράφω γράφεις γράφουμε έγραψα άνθρωπος άνθρωποι ανθρώπων'
        ), '')

    def test_package_integrity_and_registration(self):
        result = run_script(self.folder, 'package.py')
        self.assertEqual(result.returncode, 0, result.stderr)
        with ZipFile(self.folder / 'output/GreekEnglish.oxt') as archive:
            self.assertIsNone(archive.testzip())
            self.assertTrue({
                'description.xml', 'META-INF/manifest.xml', 'dictionaries.xcu',
                'dictionaries/el_en.aff', 'dictionaries/el_en.dic',
                'dictionaries/el_en.dic.license', 'LICENSE', 'NOTICE',
                'licenses/LGPL-2.1.txt', 'licenses/GPL-2.0.txt',
                'notices/README_el_GR.txt', 'notices/README_en_GB.txt',
            } <= set(archive.namelist()))
            for name in ('description.xml', 'META-INF/manifest.xml', 'dictionaries.xcu'):
                ET.fromstring(archive.read(name))
            description = ET.fromstring(archive.read('description.xml'))
            desc_ns = {'d': 'http://openoffice.org/extensions/description/2006'}
            self.assertEqual(description.find('d:identifier', desc_ns).get('value'),
                             'org.hunspell.bilingual.el-en')
            self.assertEqual(description.find('d:version', desc_ns).get('value'), '1.0.2')
            manifest = ET.fromstring(archive.read('META-INF/manifest.xml'))
            manifest_ns = 'http://openoffice.org/2001/manifest'
            self.assertEqual(list(manifest)[0].attrib, {
                '{'+manifest_ns+'}media-type': 'application/vnd.sun.star.configuration-data',
                '{'+manifest_ns+'}full-path': 'dictionaries.xcu',
            })
            config = ET.fromstring(archive.read('dictionaries.xcu'))
            ns = {'oor': 'http://openoffice.org/2001/registry'}
            self.assertEqual(config.findall('.//node')[-1].get('{'+ns['oor']+'}name'),
                             'HunSpellDic_el_en')
            props = {node.attrib['{'+ns['oor']+'}name']: node.find('value').text
                     for node in config.findall('.//prop')}
            self.assertEqual(props['Locales'], 'el el-GR en-GB')
            self.assertEqual(props['Format'], 'DICT_SPELL')
            self.assertEqual(props['Locations'], '%origin%/dictionaries/el_en.aff %origin%/dictionaries/el_en.dic')
            for ext in ('aff', 'dic'):
                self.assertEqual(archive.read(f'dictionaries/el_en.{ext}'),
                                 (self.folder / f'output/el_en.{ext}').read_bytes())
            for name in ('el_GR.aff', 'el_GR.dic', 'en_GB.aff', 'en_GB.dic',
                         'build.py', 'package.py', 'validation.py', 'artifacts.py'):
                self.assertEqual(archive.read(f'sources/{name}'), (self.folder / name).read_bytes())
            for name in ('NOTICE', 'LICENSE', 'notices/README_el_GR.txt', 'notices/README_en_GB.txt'):
                self.assertEqual(archive.read(name), (ROOT / name).read_bytes())

    def test_upstream_comments_preserved(self):
        merged = (self.folder / 'output/el_en.aff').read_text()
        for language in ('el_GR', 'en_GB'):
            for line in (ROOT / f'{language}.aff').read_text().splitlines():
                if line.lstrip().startswith('#'):
                    self.assertIn(line, merged)

    def test_embedded_source_rebuilds_identical_artifacts(self):
        result = run_script(self.folder, 'package.py')
        self.assertEqual(result.returncode, 0, result.stderr)
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            with ZipFile(self.folder / 'output/GreekEnglish.oxt') as archive:
                for name in archive.namelist():
                    if name.startswith('sources/'):
                        target = folder / name.removeprefix('sources/')
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(archive.read(name))
            for script in ('build.py', 'package.py'):
                result = run_script(folder, script)
                self.assertEqual(result.returncode, 0, result.stderr)
            for name in ('el_en.aff', 'el_en.dic', 'el_en.dic.license', 'GreekEnglish.oxt'):
                self.assertEqual((folder / 'output' / name).read_bytes(),
                                 (self.folder / 'output' / name).read_bytes())


if __name__ == '__main__':
    unittest.main()
