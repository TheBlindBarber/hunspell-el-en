#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from artifacts import publish
from validation import aff_lines, validate_aff, validate_dic

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / 'output'
PACKAGE = OUTPUT / 'GreekEnglish.oxt'

DESCRIPTION = '''<?xml version="1.0" encoding="UTF-8"?>
<description xmlns="http://openoffice.org/extensions/description/2006"
    xmlns:xlink="http://www.w3.org/1999/xlink">
    <identifier value="org.hunspell.bilingual.el-en"/>
    <version value="1.0.2"/>
    <display-name>
        <name lang="en">Greek-English Bilingual Dictionary</name>
    </display-name>
</description>
'''

MANIFEST = '''<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="http://openoffice.org/2001/manifest">
    <manifest:file-entry
        manifest:media-type="application/vnd.sun.star.configuration-data"
        manifest:full-path="dictionaries.xcu"/>
</manifest:manifest>
'''

CONFIG = '''<?xml version="1.0" encoding="UTF-8"?>
<oor:component-data
    xmlns:oor="http://openoffice.org/2001/registry"
    xmlns:xs="http://www.w3.org/2001/XMLSchema"
    oor:name="Linguistic"
    oor:package="org.openoffice.Office">
    <node oor:name="ServiceManager">
        <node oor:name="Dictionaries">
            <node oor:name="HunSpellDic_el_en" oor:op="fuse">
                <prop oor:name="Locations" oor:type="oor:string-list">
                    <value>%origin%/dictionaries/el_en.aff %origin%/dictionaries/el_en.dic</value>
                </prop>
                <prop oor:name="Format" oor:type="xs:string">
                    <value>DICT_SPELL</value>
                </prop>
                <prop oor:name="Locales" oor:type="oor:string-list">
                    <value>el el-GR en-GB</value>
                </prop>
            </node>
        </node>
    </node>
</oor:component-data>
'''

for filename in ('el_en.aff', 'el_en.dic'):
    if not (OUTPUT / filename).is_file():
        raise FileNotFoundError(OUTPUT / filename)

aff = (OUTPUT / 'el_en.aff').read_bytes()
dic = (OUTPUT / 'el_en.dic').read_bytes()
flags = validate_aff(aff_lines(aff.decode('utf-8')), 'el_en')
validate_dic(dic.decode('utf-8'), flags, 'el_en')

payload = {
    'description.xml': DESCRIPTION.encode('utf-8'),
    'META-INF/manifest.xml': MANIFEST.encode('utf-8'),
    'dictionaries.xcu': CONFIG.encode('utf-8'),
    'dictionaries/el_en.aff': aff,
    'dictionaries/el_en.dic': dic,
    'dictionaries/el_en.dic.license': (OUTPUT / 'el_en.dic.license').read_bytes(),
}
source_files = ['build.py', 'package.py', 'validation.py', 'artifacts.py',
                'README.md', 'CHANGELOG.md', 'baseline.json', 'LICENSE', 'NOTICE',
                'licenses/LGPL-2.1.txt', 'licenses/GPL-2.0.txt',
                'notices/README_el_GR.txt', 'notices/README_en_GB.txt', 'docs/licensing.md',
                'sources/provenance.json', 'el_GR.aff', 'el_GR.dic', 'en_GB.aff', 'en_GB.dic']
for directory in ('docs', 'tests', 'scripts'):
    source_files.extend(str(path.relative_to(BASE)) for path in sorted((BASE / directory).glob('*'))
                        if path.is_file() and path.suffix in ('.txt', '.md', '.py'))
for name in sorted(set(source_files)):
    data = (BASE / name).read_bytes()
    payload[f'sources/{name}'] = data
    if name in ('LICENSE', 'NOTICE') or name.startswith(('licenses/', 'notices/')):
        payload[name] = data
buffer = BytesIO()
with ZipFile(buffer, 'w', ZIP_DEFLATED) as z:
    for name, data in payload.items():
        info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
        info.create_system = 3
        info.external_attr = 0o100644 << 16
        info.compress_type = ZIP_DEFLATED
        z.writestr(info, data)
publish(OUTPUT, {PACKAGE.name: buffer.getvalue()})

print(f'Extension created: {PACKAGE}')
print(f'Package size: {PACKAGE.stat().st_size / 1024**2:.2f} MB')
