#!/bin/sh
# Native Darwin 10 PowerPC compile/link qualification for the isolated ApplePMU candidate.
# This gate builds and inspects the KEXT only. It must not load the KEXT.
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
project="$repo_root/historical/reconstructions/ApplePMU-snow-adapter/ApplePMU.xcodeproj"

[ -d "$project" ] || { echo "ApplePMU project missing: $project" >&2; exit 1; }

: "${SLPPC_WORKDIR:=$HOME/slppc-native-qualification}"
mkdir -p "$SLPPC_WORKDIR"
[ -d "$SLPPC_WORKDIR" ] && [ ! -L "$SLPPC_WORKDIR" ] || {
  echo "unsafe SLPPC_WORKDIR" >&2
  exit 1
}

run_dir=$(mktemp -d "$SLPPC_WORKDIR/applepmu-build.XXXXXXXX")
objroot="$run_dir/obj"
symroot="$run_dir/sym"
mkdir -p "$objroot" "$symroot"

{
  echo "gate=NATIVE_APPLEPMU_PPC_BUILD"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "uname=$(uname -a)"
  echo "processor=$(uname -p)"
  echo "product=$(sw_vers -productVersion 2>/dev/null || true)"
  echo "xcodebuild=$(xcodebuild -version 2>&1 | tr '\n' ';')"
  echo "gcc=$(gcc --version 2>/dev/null | head -1 || true)"
  echo "run_dir=$run_dir"
} > "$run_dir/environment.txt"

set +e
xcodebuild \
  -project "$project" \
  -target ApplePMU \
  -configuration Development \
  ARCHS=ppc \
  VALID_ARCHS=ppc \
  MACOSX_DEPLOYMENT_TARGET=10.6 \
  OBJROOT="$objroot" \
  SYMROOT="$symroot" \
  build > "$run_dir/xcodebuild.log" 2>&1
build_status=$?
set -e

cat "$run_dir/xcodebuild.log"
if [ "$build_status" -ne 0 ]; then
  echo "xcodebuild failed with status $build_status" >&2
  exit "$build_status"
fi

binary=$(find "$symroot" -type f -path '*/ApplePMU.kext/Contents/MacOS/ApplePMU' -print | head -1)
[ -n "$binary" ] && [ -f "$binary" ] || {
  echo "ApplePMU KEXT executable not found below $symroot" >&2
  exit 1
}

file "$binary" | tee "$run_dir/file.txt"
lipo_info=$(lipo -info "$binary")
printf '%s\n' "$lipo_info" | tee "$run_dir/lipo.txt"
case "$lipo_info" in
  *" is architecture: ppc") ;;
  *)
    echo "expected a thin ppc ApplePMU KEXT executable" >&2
    exit 1
    ;;
esac

otool -hv "$binary" | tee "$run_dir/otool-header.txt"
nm -u "$binary" > "$run_dir/undefined-symbols.txt" || true

{
  echo "binary=$binary"
  echo "binary_sha1=$(shasum "$binary" | awk '{print $1}')"
  echo "result=PASS"
  echo "load_test=not_performed"
  echo "hardware_runtime=not_performed"
} > "$run_dir/result.txt"

printf '%s\n' "NATIVE_APPLEPMU_PPC_BUILD_PASS"
printf '%s\n' "evidence_dir=$run_dir"
