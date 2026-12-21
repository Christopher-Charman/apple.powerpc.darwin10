#!/bin/sh
# Native Darwin 10 PowerPC compile/link qualification for standalone USBTracer.
# Build/inspect only. The resulting tracer is never executed by this gate.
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
source_tree="$repo_root/src/powerpc/IOUSBFamily-424.4.1"
project="$source_tree/USBProberV2/USBTracer/USBTracer.xcodeproj"
target="usbtracer"

[ -d "$project" ] || { echo "USBTracer Xcode project missing" >&2; exit 1; }

: "${SLPPC_WORKDIR:=$HOME/slppc-native-qualification}"
mkdir -p "$SLPPC_WORKDIR"
[ -d "$SLPPC_WORKDIR" ] && [ ! -L "$SLPPC_WORKDIR" ] || {
  echo "unsafe SLPPC_WORKDIR" >&2
  exit 1
}

run_dir=$(mktemp -d "$SLPPC_WORKDIR/usbtracer-424-build.XXXXXXXX")
objroot="$run_dir/obj"
symroot="$run_dir/sym"
mkdir -p "$objroot" "$symroot"

{
  echo "gate=NATIVE_USBTRACER_424_PPC_BUILD"
  echo "target=$target"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "source_tree=$(git -C "$repo_root" rev-parse HEAD:src/powerpc/IOUSBFamily-424.4.1)"
  echo "uname=$(uname -a)"
  echo "processor=$(uname -p)"
  echo "product=$(sw_vers -productVersion 2>/dev/null || true)"
  echo "xcodebuild=$(xcodebuild -version 2>&1 | tr '\n' ';')"
} > "$run_dir/environment.txt"

xcodebuild \
  -project "$project" \
  -target "$target" \
  -configuration Release \
  SDKROOT=macosx10.6 \
  MACOSX_DEPLOYMENT_TARGET=10.6 \
  ARCHS=ppc \
  VALID_ARCHS=ppc \
  ONLY_ACTIVE_ARCH=NO \
  USER_HEADER_SEARCH_PATHS="$source_tree" \
  OBJROOT="$objroot" \
  SYMROOT="$symroot" \
  build > "$run_dir/xcodebuild.log" 2>&1
rc=$?
if [ "$rc" -ne 0 ]; then
  tail -n 80 "$run_dir/xcodebuild.log" >&2 || true
  echo "NATIVE_USBTRACER_424_PPC_BUILD_FAIL build_exit=$rc" >&2
  echo "evidence_dir=$run_dir" >&2
  exit "$rc"
fi

artifact=$(find "$symroot" -type f -name usbtracer -print | head -1)
[ -n "$artifact" ] || {
  echo "usbtracer executable not found" >&2
  echo "evidence_dir=$run_dir" >&2
  exit 1
}

file "$artifact" > "$run_dir/usbtracer-file.txt"
info=$(lipo -info "$artifact" 2>&1) || {
  printf '%s\n' "$info" > "$run_dir/usbtracer-lipo.txt"
  echo "lipo inspection failed" >&2
  exit 1
}
printf '%s\n' "$info" > "$run_dir/usbtracer-lipo.txt"
case "$info" in
  *" is architecture: ppc") ;;
  *)
    echo "expected thin ppc usbtracer product" >&2
    echo "lipo=$info" >&2
    exit 1
    ;;
esac
shasum "$artifact" > "$run_dir/usbtracer-sha1.txt"

{
  echo "result=PASS"
  echo "target=$target"
  echo "architecture=ppc"
  echo "tracer_execution=not_performed"
  echo "kdebug_sysctl_mutation=not_performed"
  echo "usb_debug_flags=not_modified"
  echo "live_trace_collection=not_performed"
  echo "usb_runtime=not_performed"
  echo "hardware_validation=not_performed"
} > "$run_dir/result.txt"

echo "NATIVE_USBTRACER_424_PPC_BUILD_PASS"
echo "evidence_dir=$run_dir"
