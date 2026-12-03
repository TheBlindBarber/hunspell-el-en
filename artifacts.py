# SPDX-License-Identifier: LGPL-2.1-or-later
"""Stage complete artifacts before replacing existing output files."""

from pathlib import Path
import shutil
from tempfile import mkdtemp


def publish(output, files):
    output.mkdir(exist_ok=True)
    stage = Path(mkdtemp(prefix='.build-', dir=output))
    replaced = []
    keep_backup = False
    try:
        for name, data in files.items():
            (stage / name).write_bytes(data)
            if (output / name).exists():
                shutil.copy2(output / name, stage / (name + '.previous'))
        for name in files:
            (stage / name).replace(output / name)
            replaced.append(name)
    except OSError:
        try:
            for name in reversed(replaced):
                previous = stage / (name + '.previous')
                if previous.exists():
                    previous.replace(output / name)
                else:
                    (output / name).unlink()
        except OSError as error:
            keep_backup = True
            raise RuntimeError(f'Output rollback failed; backups retained at {stage}') from error
        raise
    finally:
        if not keep_backup:
            shutil.rmtree(stage)
    # shortcut: two file replacements are not crash-atomic; rebuild after power loss.
