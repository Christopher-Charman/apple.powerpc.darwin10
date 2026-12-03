"""Source-only regression for gnumake-126.2 Darwin posix_spawn descriptors."""
import difflib
import os
from pathlib import Path
import unittest

ROOT = Path(os.environ.get('PPC_SOURCE_ROOT', Path(__file__).resolve().parents[1]))
COMPONENT = 'gnumake-126.2'
UPSTREAM = ROOT / 'src/releases/10.6.8' / COMPONENT
WORKING = ROOT / 'src/powerpc' / COMPONENT
CATALOGUE = ROOT / 'patches/gnumake-126.2-ppc-posix-spawn-fds.patch'
CONDITIONS = (
    'job_fds[0] >= 0 && fstat(job_fds[0], &stat)',
    'job_fds[1] >= 0 && fstat(job_fds[1], &stat)',
    'job_rfd >= 0 && fstat(job_rfd, &stat)',
    '!child->good_stdin && fstat(bad_stdin, &stat)',
)


def unified(before, after, old_path, new_path):
    return ''.join(difflib.unified_diff(
        before.splitlines(keepends=True), after.splitlines(keepends=True),
        fromfile=old_path, tofile=new_path,
    ))


class GnumakePosixSpawnDescriptorTests(unittest.TestCase):
    def test_exact_official_source_delta_and_descriptor_guards(self):
        before = (UPSTREAM / 'make/job.c').read_text()
        after = (WORKING / 'make/job.c').read_text()
        expected = before
        for condition in CONDITIONS:
            self.assertEqual(expected.count(condition), 1)
            expected = expected.replace(condition, condition + ' == 0', 1)
            self.assertIn('if (' + condition + ' == 0)', after)
        self.assertEqual(after, expected)
        # fstat returns zero for a valid descriptor; those are the only
        # descriptors for which the spawn close/dup2 actions are useful.
        self.assertIn('if (!(flags & COMMANDS_RECURSE)) {', after)
        self.assertIn('posix_spawn_file_actions_adddup2(&file_actions, bad_stdin, 0);', after)

    def test_extraction_recipe_and_patches_match_exact_delta(self):
        before_make = (UPSTREAM / 'Makefile').read_text()
        after_make = (WORKING / 'Makefile').read_text()
        expected_make = before_make.replace(
            '                 PR-6280514.patch\n',
            '                 PR-6280514.patch ' + chr(92) + '\n'
            + '                 PPC-posix-spawn-fds.patch\n',
        )
        self.assertEqual(after_make, expected_make)
        self.assertLess(after_make.index('PR-5071266.patch'),
                        after_make.index('PPC-posix-spawn-fds.patch'))
        before_job = (UPSTREAM / 'make/job.c').read_text()
        after_job = (WORKING / 'make/job.c').read_text()
        self.assertEqual((WORKING / 'patches/PPC-posix-spawn-fds.patch').read_text(),
                         unified(before_job, after_job, 'job.c', 'job.c'))
        expected_catalogue = ''.join(
            unified((UPSTREAM / rel).read_text(), (WORKING / rel).read_text(),
                    'a/src/powerpc/' + COMPONENT + '/' + rel,
                    'b/src/powerpc/' + COMPONENT + '/' + rel)
            for rel in ('Makefile', 'make/job.c')
        )
        self.assertEqual(CATALOGUE.read_text(), expected_catalogue)


if __name__ == '__main__':
    unittest.main()
