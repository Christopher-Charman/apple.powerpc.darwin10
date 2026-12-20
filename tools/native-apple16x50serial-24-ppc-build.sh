#!/bin/sh
# Native Darwin 10 PowerPC compile/link qualification for the accepted
# Apple16X50Serial-24 core PCI serial target.
# Builds/inspects only: no install, KEXT load, PCI reconfiguration or serial I/O.
set -u

[ "$(uname -s)" = Darwin ] || { echo "Darwin required" >&2; exit 1; }
case "$(uname -r)" in
  10.*) ;;
  *) echo "Darwin 10 required" >&2; exit 1 ;;
esac
case "$(uname -p)" in
  powerpc|powerpc64) ;;
  *) echo "PowerPC host required" >&2; exit 1 ;;
esac

for tool in git xcodebuild file lipo shasum mktemp find; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "required tool missing: $tool" >&2
    exit 1
  }
done

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(CDPATH= cd -- "$script_dir/.." && pwd)
source_tree="$repo_root/src/powerpc/Apple16X50Serial-24"
project="$source_tree/Apple16X50Serial.xcodeproj"
target="Apple16X50Serial"

[ -d "$project" ] || { echo "Apple16X50Serial Xcode project missing" >&2; exit 1; }

: "${SLPPC_WORKDIR:=$HOME/slppc-native-qualification}"
mkdir -p "$SLPPC_WORKDIR"
[ -d "$SLPPC_WORKDIR" ] && [ ! -L "$SLPPC_WORKDIR" ] || {
  echo "unsafe SLPPC_WORKDIR" >&2
  exit 1
}

run_dir=$(mktemp -d "$SLPPC_WORKDIR/apple16x50serial-24-build.XXXXXXXX")
objroot="$run_dir/obj"
symroot="$run_dir/sym"
mkdir -p "$objroot" "$symroot"

{
  echo "gate=NATIVE_APPLE16X50SERIAL_24_PPC_BUILD"
  echo "target=$target"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "source_tree=$(git -C "$repo_root" rev-parse HEAD:src/powerpc/Apple16X50Serial-24)"
  echo "uname=$(uname -a)"
  echo "processor=$(uname -p)"
  echo "product=$(sw_vers -productVersion 2>/dev/null || true)"
  echo "xcodebuild=$(xcodebuild -version 2>&1 | tr '\n' ';')"
} > "$run_dir/environment.txt"

xcodebuild \
  -project "$project" \
  -target "$target" \
  -configuration Deployment \
  SDKROOT=macosx10.6 \
  MACOSX_DEPLOYMENT_TARGET=10.6 \
  ARCHS=ppc \
  VALID_ARCHS=ppc \
  ONLY_ACTIVE_ARCH=NO \
  OBJROOT="$objroot" \
  SYMROOT="$symroot" \
  build > "$run_dir/xcodebuild.log" 2>&1
rc=$?
if [ "$rc" -ne 0 ]; then
  tail -n 60 "$run_dir/xcodebuild.log" >&2 || true
  echo "NATIVE_APPLE16X50SERIAL_24_PPC_BUILD_FAIL build_exit=$rc" >&2
  echo "evidence_dir=$run_dir" >&2
  exit "$rc"
fi

artifact=$(find "$symroot" -type f -path '*/Apple16X50Serial.kext/Contents/MacOS/Apple16X50Serial' -print | head -1)
[ -n "$artifact" ] || {
  echo "Apple16X50Serial KEXT executable not found" >&2
  echo "evidence_dir=$run_dir" >&2
  exit 1
}

file "$artifact" > "$run_dir/apple16x50serial-file.txt"
info=$(lipo -info "$artifact" 2>&1) || {
  printf '%s\n' "$info" > "$run_dir/apple16x50serial-lipo.txt"
  echo "lipo inspection failed" >&2
  exit 1
}
printf '%s\n' "$info" > "$run_dir/apple16x50serial-lipo.txt"
case "$info" in
  *" is architecture: ppc") ;;
  *)
    echo "expected thin ppc Apple16X50Serial product" >&2
    echo "lipo=$info" >&2
    exit 1
    ;;
esac
shasum "$artifact" > "$run_dir/apple16x50serial-sha1.txt"

{
  echo "result=PASS"
  echo "target=$target"
  echo "architecture=ppc"
  echo "acpi_target_build=not_requested"
  echo "install=not_performed"
  echo "kext_load=not_performed"
  echo "pci_configuration=not_performed"
  echo "pci_serial_runtime=not_performed"
  echo "hardware_validation=not_performed"
} > "$run_dir/result.txt"

echo "NATIVE_APPLE16X50SERIAL_24_PPC_BUILD_PASS"
echo "evidence_dir=$run_dir"
