#!/bin/sh
# Native Darwin 10 PowerPC compile/link qualification for restored IOADBFamily PMU ADB.
# This gate builds and inspects the KEXT only; it must not load it or touch ADB hardware.
set -eu

[ "$(uname -s)" = Darwin ] || { echo "Darwin required" >&2; exit 1; }
case "$(uname -r)" in
  10.*) ;;
  *) echo "Darwin 10 required" >&2; exit 1 ;;
esac
case "$(uname -p)" in
  powerpc|powerpc64) ;;
  *) echo "PowerPC host required" >&2; exit 1 ;;
esac

for tool in git xcodebuild file lipo otool nm shasum; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "required tool missing: $tool" >&2
    exit 1
  }
done

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(CDPATH= cd -- "$script_dir/.." && pwd)
source_tree="$repo_root/src/powerpc/IOADBFamily-6"
project="$source_tree/IOADBFamily.pbproj"

[ -d "$project" ] || { echo "IOADBFamily project missing" >&2; exit 1; }

: "${SLPPC_WORKDIR:=$HOME/slppc-native-qualification}"
mkdir -p "$SLPPC_WORKDIR"
[ -d "$SLPPC_WORKDIR" ] && [ ! -L "$SLPPC_WORKDIR" ] || {
  echo "unsafe SLPPC_WORKDIR" >&2
  exit 1
}

run_dir=$(mktemp -d "$SLPPC_WORKDIR/ioadbfamily-pmu-adb-build.XXXXXXXX")
objroot="$run_dir/obj"
symroot="$run_dir/sym"
mkdir -p "$objroot" "$symroot"

{
  echo "gate=NATIVE_IOADBFAMILY_6_PMU_ADB_PPC_BUILD"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "source_tree=$(git -C "$repo_root" rev-parse HEAD:src/powerpc/IOADBFamily-6)"
  echo "uname=$(uname -a)"
  echo "processor=$(uname -p)"
  echo "product=$(sw_vers -productVersion 2>/dev/null || true)"
  echo "xcodebuild=$(xcodebuild -version 2>&1 | tr '\n' ';')"
} > "$run_dir/environment.txt"

xcodebuild \
  -project "$project" \
  -target IOADBFamily \
  -buildstyle Deployment \
  SDKROOT=macosx10.6 \
  MACOSX_DEPLOYMENT_TARGET=10.6 \
  ARCHS=ppc \
  VALID_ARCHS=ppc \
  OBJROOT="$objroot" \
  SYMROOT="$symroot" \
  build > "$run_dir/xcodebuild.log" 2>&1

cat "$run_dir/xcodebuild.log"

binary=$(find "$symroot" -type f -path "*/IOADBFamily.kext/Contents/MacOS/IOADBFamily" -print | head -1)
[ -n "$binary" ] || {
  echo "IOADBFamily KEXT executable not found" >&2
  exit 1
}

file "$binary" | tee "$run_dir/IOADBFamily-file.txt"
info=$(lipo -info "$binary")
printf '%s\n' "$info" | tee "$run_dir/IOADBFamily-lipo.txt"
case "$info" in
  *" is architecture: ppc") ;;
  *)
    echo "expected thin ppc IOADBFamily executable" >&2
    exit 1
    ;;
esac

otool -hv "$binary" > "$run_dir/IOADBFamily-otool-header.txt"
nm -u "$binary" > "$run_dir/IOADBFamily-undefined-symbols.txt" || true
shasum "$binary" > "$run_dir/IOADBFamily-sha1.txt"

{
  echo "result=PASS"
  echo "kext_load=not_performed"
  echo "applepmu_attachment=not_performed"
  echo "adb_bus_traffic=not_performed"
  echo "input_events=not_performed"
  echo "hardware_runtime=not_performed"
} > "$run_dir/result.txt"

printf '%s\n' "NATIVE_IOADBFAMILY_6_PMU_ADB_PPC_BUILD_PASS"
printf '%s\n' "evidence_dir=$run_dir"
