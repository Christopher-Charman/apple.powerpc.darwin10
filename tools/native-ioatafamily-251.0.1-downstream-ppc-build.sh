#!/bin/sh
# Native Darwin 10 PowerPC compile/link qualification for IOATAFamily-251.0.1
# followed by the accepted IOATAPIProtocolTransport-251.0.1 downstream gate.
# Build/inspect only; no install, KEXT load, storage I/O or hardware action.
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
source_tree="$repo_root/src/powerpc/IOATAFamily-251.0.1"
project="$source_tree/IOATAFamily.xcodeproj"
target="IOATAFamily"
downstream_gate="$script_dir/native-ioatapi-251.0.1-ppc-build.sh"

[ -d "$project" ] || { echo "IOATAFamily Xcode project missing" >&2; exit 1; }
[ -f "$downstream_gate" ] || { echo "downstream IOATAPI gate missing" >&2; exit 1; }

: "${SLPPC_WORKDIR:=$HOME/slppc-native-qualification}"
mkdir -p "$SLPPC_WORKDIR"
[ -d "$SLPPC_WORKDIR" ] && [ ! -L "$SLPPC_WORKDIR" ] || {
  echo "unsafe SLPPC_WORKDIR" >&2
  exit 1
}

run_dir=$(mktemp -d "$SLPPC_WORKDIR/ioatafamily-251-downstream.XXXXXXXX")
objroot="$run_dir/obj"
symroot="$run_dir/sym"
mkdir -p "$objroot" "$symroot"

{
  echo "gate=NATIVE_IOATAFAMILY_251_DOWNSTREAM_PPC_BUILD"
  echo "target=$target"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "source_tree=$(git -C "$repo_root" rev-parse HEAD:src/powerpc/IOATAFamily-251.0.1)"
  echo "downstream_tree=$(git -C "$repo_root" rev-parse HEAD:src/powerpc/IOATAPIProtocolTransport-251.0.1)"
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
  build > "$run_dir/ioatafamily-xcodebuild.log" 2>&1
rc=$?
if [ "$rc" -ne 0 ]; then
  tail -n 80 "$run_dir/ioatafamily-xcodebuild.log" >&2 || true
  echo "NATIVE_IOATAFAMILY_251_DOWNSTREAM_PPC_BUILD_FAIL family_build_exit=$rc" >&2
  echo "evidence_dir=$run_dir" >&2
  exit "$rc"
fi

artifact=$(find "$symroot" -type f -path '*/IOATAFamily.kext/Contents/MacOS/IOATAFamily' -print | head -1)
[ -n "$artifact" ] || {
  echo "expected IOATAFamily product not found" >&2
  exit 1
}
file "$artifact" > "$run_dir/ioatafamily-file.txt"
info=$(lipo -info "$artifact" 2>&1) || {
  printf '%s\n' "$info" > "$run_dir/ioatafamily-lipo.txt"
  exit 1
}
printf '%s\n' "$info" > "$run_dir/ioatafamily-lipo.txt"
case "$info" in
  *" is architecture: ppc") ;;
  *) echo "expected thin ppc IOATAFamily product: $artifact" >&2; exit 1 ;;
esac
shasum "$artifact" > "$run_dir/ioatafamily-sha1.txt"

SLPPC_WORKDIR="$SLPPC_WORKDIR" sh "$downstream_gate" > "$run_dir/ioatapi-downstream.log" 2>&1
rc=$?
if [ "$rc" -ne 0 ]; then
  tail -n 80 "$run_dir/ioatapi-downstream.log" >&2 || true
  echo "NATIVE_IOATAFAMILY_251_DOWNSTREAM_PPC_BUILD_FAIL downstream_exit=$rc" >&2
  echo "evidence_dir=$run_dir" >&2
  exit "$rc"
fi

{
  echo "result=PASS"
  echo "install=not_performed"
  echo "kext_load=not_performed"
  echo "logger_execution=not_performed"
  echo "ata_atapi_scsi_commands=not_performed"
  echo "storage_io=not_performed"
  echo "media_mount=not_performed"
  echo "hardware_validation=not_performed"
} > "$run_dir/result.txt"

echo "NATIVE_IOATAFAMILY_251_DOWNSTREAM_PPC_BUILD_PASS"
echo "evidence_dir=$run_dir"
