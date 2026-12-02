"""Source-only checks for cron-35 battery flags on PowerPC Darwin."""

import difflib
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REL = Path('src/powerpc/cron-35/cron/do_command.c')
PRISTINE = ROOT / 'src/releases/10.6.8/cron-35/cron/do_command.c'
PATCH = ROOT / 'patches/cron-35-ppc-battery-flags.patch'
IOPM = ROOT / 'src/releases/10.6.8/IOKitUser-514.16.50/pwr_mgt.subproj/IOPMLib.c'
ENTRY = ROOT / 'src/releases/10.6.8/cron-35/lib/entry.c'


class CronBatteryFlagsSourceTest(unittest.TestCase):
    def test_exact_patch_against_pristine_apple_source(self):
        original = PRISTINE.read_text()
        active = (ROOT / REL).read_text()
        path = REL.as_posix()
        expected = 'diff --git a/{0} b/{0}\n'.format(path) + ''.join(
            difflib.unified_diff(original.splitlines(keepends=True),
                                 active.splitlines(keepends=True),
                                 fromfile='a/' + path, tofile='b/' + path))
        self.assertEqual(PATCH.read_text(), expected)

    def test_ppc_flag_conversion_and_release(self):
        active = (ROOT / REL).read_text()
        body = active.split('void\ndo_command(e, u)', 1)[1].split('switch (fork())', 1)[0]
        self.assertIn('if( e->flags & NOT_BATTERY )', body)
        self.assertIn('CFGetTypeID(cfarray) == CFArrayGetTypeID()', body)
        self.assertIn('CFArrayGetCount(cfarray) > 0', body)
        self.assertIn('CFGetTypeID(battery) == CFDictionaryGetTypeID()', body)
        self.assertIn('value && CFGetTypeID(value) == CFNumberGetTypeID()', body)
        self.assertIn('CFNumberGetValue((CFNumberRef)value, kCFNumberIntType, &flags)', body)
        self.assertNotIn('kCFNumberLongType', body)
        self.assertLess(body.index('CFRelease(cfarray);'), body.index('if (on_battery)'))
        self.assertIn('on_battery = !(flags & kIOBatteryChargerConnect);', body)

    def test_historical_apple_contract_and_original_risk(self):
        original = PRISTINE.read_text()
        api = IOPM.read_text()
        entry = ENTRY.read_text()
        self.assertIn('CFNumberGetValue(cfnum, kCFNumberLongType, &flags);', original)
        self.assertIn('int flags;', original)
        self.assertNotIn('CFRelease(cfarray);', original)
        self.assertIn('if(batt_count > 0)', api)
        self.assertIn('return kIOReturnUnsupported;', api)
        self.assertIn('if( strncmp(e->cmd+1, "AppleNotOnBattery", 17) == 0 )', entry)


if __name__ == '__main__':
    unittest.main()
