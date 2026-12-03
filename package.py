#!/usr/bin/env python3
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / 'output'
PACKAGE = OUTPUT / 'GreekEnglish.oxt'

DESCRIPTION = '''<?xml version="1.0" encoding="UTF-8"?>
<description xmlns="http://openoffice.org/extensions/description/2006"
    xmlns:xlink="http://www.w3.org/1999/xlink">
    <identifier value="org.hunspell.bilingual.el-en"/>
    <version value="1.0.1"/>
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

with ZipFile(PACKAGE, 'w', ZIP_DEFLATED) as z:
    z.writestr('description.xml', DESCRIPTION)
    z.writestr('META-INF/manifest.xml', MANIFEST)
    z.writestr('dictionaries.xcu', CONFIG)
    for filename in ('el_en.aff', 'el_en.dic'):
        z.write(OUTPUT / filename, f'dictionaries/{filename}')

print(f'Extension created: {PACKAGE}')
print(f'Package size: {PACKAGE.stat().st_size / 1024**2:.2f} MB')
