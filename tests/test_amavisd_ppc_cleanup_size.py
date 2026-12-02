"""Source-script checks for the restored Darwin 10 amavisd cleanup service."""

import difflib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
REL = Path('src/powerpc/amavisd-114.1/amavisd.SetupExtras/amavisd_cleanup')
PATCH = ROOT / 'patches/amavisd-114.1-ppc-cleanup-size.patch'
ORIGINAL = ROOT / 'src/releases/10.6.8/amavisd-114.1/amavisd.SetupExtras/amavisd_cleanup'


class CleanupSourceTest(unittest.TestCase):
    def test_exact_patch_against_pristine_apple_source(self):
        original = ORIGINAL.read_text()
        active = (ROOT / REL).read_text()
        path = REL.as_posix()
        expected = ('diff --git a/' + path + ' b/' + path + '\n' + ''.join(
            difflib.unified_diff(
                original.splitlines(keepends=True), active.splitlines(keepends=True),
                fromfile='a/' + path, tofile='b/' + path)))
        self.assertEqual(PATCH.read_text(), expected)

    def run_cleanup(self, source, size_kb, human='1.0G', du_status=0):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            tempdir = work / 'amavis' / 'tmp'
            tempdir.mkdir(parents=True)
            bindir = work / 'bin'
            bindir.mkdir()
            log = work / 'find.log'
            (bindir / 'du').write_text(
                '#!/bin/sh\n'
                'if [ "$1" = "-sk" ]; then\n'
                '  [ "$FAKE_DU_KB" = error ] && exit 1\n'
                '  printf "%s\\t%s\\n" "$FAKE_DU_KB" "$2"\n'
                '  exit "$FAKE_DU_STATUS"\n'
                'else\n'
                '  printf "%s\\t%s\\n" "$FAKE_DU_HUMAN" "$4"\n'
                'fi\n')
            (bindir / 'find').write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$FIND_LOG"\n')
            for name in ('du', 'find'):
                (bindir / name).chmod(0o755)
            script = work / 'cleanup.sh'
            script.write_text(source.replace('/var/amavis/tmp', str(tempdir))
                                    .replace('/var/virusmails', str(work / 'absent-virusmails')))
            env = os.environ.copy()
            env.update(PATH=str(bindir) + os.pathsep + env['PATH'],
                       FAKE_DU_KB=str(size_kb), FAKE_DU_HUMAN=human,
                       FAKE_DU_STATUS=str(du_status), FIND_LOG=str(log))
            result = subprocess.run(['/bin/sh', str(script)], env=env, cwd=work,
                                    capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            return log.read_text() if log.exists() else ''

    def test_fixed_unit_thresholds_and_failed_size_query(self):
        source = (ROOT / REL).read_text()
        for size, expected in ((10240, '+14'), (10241, '+7'),
                               (51200, '+7'), (51201, '+1'),
                               (1048576, '+1'), ('error', '+14')):
            with self.subTest(size_kb=size):
                calls = self.run_cleanup(source, size)
                self.assertEqual(calls.count('-atime ' + expected), 2)

    def test_failed_partial_size_query_keeps_longest_retention(self):
        source = (ROOT / REL).read_text()
        calls = self.run_cleanup(source, 1048576, du_status=1)
        self.assertEqual(calls.count('-atime +14'), 2)

    def test_apple_human_readable_control_misclassifies_one_gib(self):
        calls = self.run_cleanup(ORIGINAL.read_text(), 1048576)
        self.assertEqual(calls.count('-atime +14'), 2)


if __name__ == '__main__':
    unittest.main()
