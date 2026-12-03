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

    def test_dictionary_bytes_match_preserved_baseline(self):
        hashes = json.loads((ROOT / 'baseline.json').read_text())['sha256']
        for ext in ('aff', 'dic'):
            name = f'output/el_en.{ext}'
            self.assertEqual(hashlib.sha256((self.folder / name).read_bytes()).hexdigest(), hashes[name])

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
            self.assertEqual(set(archive.namelist()), {
                'description.xml', 'META-INF/manifest.xml', 'dictionaries.xcu',
                'dictionaries/el_en.aff', 'dictionaries/el_en.dic',
            })
            for name in ('description.xml', 'META-INF/manifest.xml', 'dictionaries.xcu'):
                ET.fromstring(archive.read(name))
            description = ET.fromstring(archive.read('description.xml'))
            desc_ns = {'d': 'http://openoffice.org/extensions/description/2006'}
            self.assertEqual(description.find('d:identifier', desc_ns).get('value'),
                             'org.hunspell.bilingual.el-en')
            self.assertEqual(description.find('d:version', desc_ns).get('value'), '1.0.1')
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


if __name__ == '__main__':
    unittest.main()
