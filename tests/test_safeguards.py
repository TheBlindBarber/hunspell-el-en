# SPDX-License-Identifier: LGPL-2.1-or-later
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from artifacts import publish
from test_regression import ROOT, copy_support_files, run_script


class SafeguardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        copy_support_files(self.folder)
        for source in ROOT.glob('*.py'):
            shutil.copy2(source, self.folder)
        self.write('el_GR.aff', 'SET UTF-8\nTRY αβ\nREP 1\nREP αα α\nMAP 1\nMAP άα\n')
        self.write('el_GR.dic', '1\nάλφα\n')
        self.write('en_GB.aff', 'SET UTF-8\nTRY abc\nWORDCHARS ’\nREP 1\nREP ph f\nSFX S Y 1\nSFX S 0 s .\n')
        self.write('en_GB.dic', '1\ncat/S\n')
        for script in ('build.py', 'package.py'):
            result = run_script(self.folder, script)
            self.assertEqual(result.returncode, 0, result.stderr)

    def write(self, name, text):
        (self.folder / name).write_text(text, encoding='utf-8')

    def artifacts(self):
        return {p.name: p.read_bytes() for p in (self.folder / 'output').iterdir()}

    def rejected(self, name, text, message, script='build.py'):
        before = self.artifacts()
        self.write(name, text)
        result = run_script(self.folder, script)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(message, result.stderr)
        if not name.startswith('output/'):
            self.assertEqual(self.artifacts(), before)
        else:
            self.assertEqual((self.folder / 'output/GreekEnglish.oxt').read_bytes(), before['GreekEnglish.oxt'])

    def test_dictionary_count_mismatch(self):
        self.rejected('en_GB.dic', '2\ncat/S\n', 'dictionary count mismatch')

    def test_empty_dictionary(self):
        self.rejected('el_GR.dic', '', 'invalid dictionary count')

    def test_unsupported_directive(self):
        self.rejected('en_GB.aff', 'SET UTF-8\nTRY abc\nFLAG num\n', 'unsupported directive')

    def test_encoding_setting(self):
        self.rejected('el_GR.aff', 'SET ISO8859-7\nTRY α\n', 'sources must be UTF-8')

    def test_repeated_setting(self):
        self.rejected('el_GR.aff', 'SET UTF-8\nSET UTF-8\nTRY α\n', 'expected one SET')

    def test_invalid_utf8(self):
        before = self.artifacts()
        (self.folder / 'el_GR.dic').write_bytes(b'1\n\xff\n')
        result = run_script(self.folder, 'build.py')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('UnicodeDecodeError', result.stderr)
        self.assertEqual(self.artifacts(), before)

    def test_table_count_mismatch(self):
        self.rejected('el_GR.aff', 'SET UTF-8\nTRY α\nREP 2\nREP αα α\n', 'REP count mismatch')

    def test_greek_flags(self):
        self.rejected('el_GR.dic', '1\nάλφα/S\n', 'unsupported or undefined dictionary flags')

    def test_undefined_english_flag(self):
        self.rejected('en_GB.dic', '1\ncat/Z\n', 'unsupported or undefined dictionary flags')

    def test_affix_count_mismatch(self):
        self.rejected('en_GB.aff', 'SET UTF-8\nTRY abc\nSFX S Y 2\nSFX S 0 s .\n', 'SFX S count mismatch')

    def test_continuation_class(self):
        self.rejected('en_GB.aff', 'SET UTF-8\nTRY abc\nSFX S Y 1\nSFX S 0 s/S .\n', 'unsupported continuation class')

    def test_tab_separated_directives(self):
        aff = self.folder / 'en_GB.aff'
        aff.write_text(aff.read_text().replace(' ', '\t'), encoding='utf-8')
        result = run_script(self.folder, 'build.py')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('SFX\tS\t0\ts\t.', (self.folder / 'output/el_en.aff').read_text())

    def test_repeatable_build_and_package(self):
        before = self.artifacts()
        # ZIP content must not depend on source file modification times.
        import os
        for p in (self.folder / 'output').glob('el_en.*'):
            os.utime(p, (1700000000, 1700000000))
        result = run_script(self.folder, 'package.py')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.artifacts(), before)
        for script in ('build.py', 'package.py'):
            result = run_script(self.folder, script)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.artifacts(), before)

    def test_packaging_invalid_dictionary_preserves_oxt(self):
        self.rejected('output/el_en.dic', '2\ncat/S\n', 'dictionary count mismatch', 'package.py')

    def test_packaging_invalid_affix_preserves_oxt(self):
        self.rejected('output/el_en.aff', 'SET UTF-8\nTRY abc\nFLAG num\n', 'unsupported directive', 'package.py')

    def test_missing_licence_material_preserves_oxt(self):
        before = self.artifacts()
        (self.folder / 'licenses/LGPL-2.1.txt').unlink()
        result = run_script(self.folder, 'package.py')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('LGPL-2.1.txt', result.stderr)
        self.assertEqual(self.artifacts(), before)

    def test_failed_second_replacement_restores_first(self):
        output = self.folder / 'output'
        before = self.artifacts()
        replace = Path.replace

        def fail_second(source, target):
            if source.name == 'el_en.dic':
                raise OSError('simulated replacement failure')
            return replace(source, target)

        with patch.object(Path, 'replace', fail_second):
            with self.assertRaisesRegex(OSError, 'simulated'):
                publish(output, {'el_en.aff': b'changed', 'el_en.dic': b'changed'})
        self.assertEqual(self.artifacts(), before)

    def test_failed_rollback_retains_recovery_copy(self):
        output = self.folder / 'output'
        original = (output / 'el_en.aff').read_bytes()
        replace = Path.replace

        def fail_replacement_and_rollback(source, target):
            if source.name in ('el_en.dic', 'el_en.aff.previous'):
                raise OSError('simulated filesystem failure')
            return replace(source, target)

        with patch.object(Path, 'replace', fail_replacement_and_rollback):
            with self.assertRaisesRegex(RuntimeError, 'backups retained at'):
                publish(output, {'el_en.aff': b'changed', 'el_en.dic': b'changed'})
        backups = list(output.glob('.build-*/el_en.aff.previous'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), original)


if __name__ == '__main__':
    unittest.main()
