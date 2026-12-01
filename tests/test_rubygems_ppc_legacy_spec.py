import difflib
import hashlib
import os
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(os.environ.get('RUBYGEMS_TEST_ROOT', Path(__file__).resolve().parents[1]))
BASE = Path('RubyGems-17.1/rubygems')
FILES = {
    BASE / 'lib/rubygems/specification.rb': '3630b4adf5cbe2749946d109e5d9ff58df741283',
    BASE / 'test/test_gem_specification.rb': 'e18b0f73ef003d48fe8c85297c875e112d4e01d9',
}
PATCH = ROOT / 'patches/RubyGems-17.1-ppc-legacy-spec-platform.patch'
PLATFORM = ROOT / 'src/powerpc' / BASE / 'lib/rubygems/platform.rb'
SPEC = ROOT / 'src/powerpc' / BASE / 'lib/rubygems/specification.rb'


class RubyGemsLegacyPPCSpecTests(unittest.TestCase):
    def test_pristine_apple_blobs_and_exact_patch(self):
        expected = ''
        for relative, original_sha in FILES.items():
            original = (ROOT / 'src/releases/10.6.8' / relative).read_bytes()
            header = b'blob ' + str(len(original)).encode() + b'\0'
            self.assertEqual(hashlib.sha1(header + original).hexdigest(), original_sha)
            working = (ROOT / 'src/powerpc' / relative).read_text()
            path = 'src/powerpc/' + str(relative)
            expected += ''.join(difflib.unified_diff(
                original.decode().splitlines(keepends=True),
                working.splitlines(keepends=True),
                fromfile='a/' + path, tofile='b/' + path))
        self.assertEqual(PATCH.read_text(), expected)

    def test_legacy_spec_uses_cpu_understood_by_platform_matcher(self):
        # Evaluate the actual historical setter body, with only its accessor
        # registration stubbed. This never loads gem setup or native extensions.
        script = r'''
module Gem
  ConfigMap = {:arch => 'powerpc-darwin10.0'}
  def self.platforms
    [Gem::Platform::RUBY, Gem::Platform.local]
  end
end
load ARGV.fetch(0)
class Gem::Specification
  def self.overwrite_accessor(name, &block)
    define_method(name, &block)
  end
end
source = File.read(ARGV.fetch(1))
setter = source.match(/^  overwrite_accessor :platform= do \|platform\|\n.*?^  end$/m)
raise 'setter missing' unless setter
Gem::Specification.class_eval(setter[0], ARGV.fetch(1), source[0...setter.begin(0)].count("\n") + 1)
def check(label, value)
  raise label unless value
end
spec = Gem::Specification.new
spec.platform = 'powerpc-darwin'
legacy = spec.instance_variable_get(:@new_platform)
check('legacy CPU', legacy.to_a == ['powerpc', 'darwin', nil])
check('legacy gem selectable', Gem::Platform.match(legacy))
check('original platform preserved', spec.instance_variable_get(:@original_platform) == 'powerpc-darwin')
check('serialized platform preserved', spec.instance_variable_get(:@platform) == 'powerpc-darwin')
spec.platform = 'powerpc-darwin10.6.0'
check('versioned gem selectable', Gem::Platform.match(spec.instance_variable_get(:@new_platform)))
check('versioned original preserved', spec.instance_variable_get(:@original_platform) == 'powerpc-darwin')
check('other CPU rejected', !Gem::Platform.match(Gem::Platform.new('ppc-darwin')))
'''
        result = subprocess.run(
            ['ruby', '--disable-gems', '-e', script, str(PLATFORM), str(SPEC)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_source_index_filters_gems_using_spec_platform(self):
        source = (ROOT / 'src/powerpc' / BASE / 'lib/rubygems/source_index.rb').read_text()
        self.assertRegex(source, r'Gem::Platform\.match\s+spec\.platform')


if __name__ == '__main__':
    unittest.main()
