#!/bin/sh
# Native Darwin 10 PowerPC compile/link qualification for accepted
# IOATAPIProtocolTransport-251.0.1 plus its dependent ATAPILogger target.
# Build/inspect only; no install, KEXT load, tracing, storage I/O or hardware action.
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
source_tree="$repo_root/src/powerpc/IOATAPIProtocolTransport-251.0.1"
project="$source_tree/IOATAPIProtocolTransport.xcodeproj"
target="IOATAPIProtocolTransport"

[ -d "$project" ] || { echo "IOATAPIProtocolTransport Xcode project missing" >&2; exit 1; }

: "${SLPPC_WORKDIR:=$HOME/slppc-native-qualification}"
mkdir -p "$SLPPC_WORKDIR"
[ -d "$SLPPC_WORKDIR" ] && [ ! -L "$SLPPC_WORKDIR" ] || {
  echo "unsafe SLPPC_WORKDIR" >&2
  exit 1
}

run_dir=$(mktemp -d "$SLPPC_WORKDIR/ioatapi-251-build.XXXXXXXX")
objroot="$run_dir/obj"
symroot="$run_dir/sym"
mkdir -p "$objroot" "$symroot"

{
  echo "gate=NATIVE_IOATAPI_251_PPC_BUILD"
  echo "target=$target"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "source_tree=$(git -C "$repo_root" rev-parse HEAD:src/powerpc/IOATAPIProtocolTransport-251.0.1)"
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
  tail -n 80 "$run_dir/xcodebuild.log" >&2 || true
  echo "NATIVE_IOATAPI_251_PPC_BUILD_FAIL build_exit=$rc" >&2
  echo "evidence_dir=$run_dir" >&2
  exit "$rc"
fi

inspect_thin_ppc()
{
  label=$1
  pattern=$2
  artifact=$(find "$symroot" -type f -path "$pattern" -print | head -1)
  [ -n "$artifact" ] || {
    echo "expected product not found: $label ($pattern)" >&2
    return 1
  }
  file "$artifact" > "$run_dir/$label-file.txt"
  info=$(lipo -info "$artifact" 2>&1) || {
    printf '%s\n' "$info" > "$run_dir/$label-lipo.txt"
    return 1
  }
  printf '%s\n' "$info" > "$run_dir/$label-lipo.txt"
  case "$info" in
    *" is architecture: ppc") ;;
    *) echo "expected thin ppc product: $artifact" >&2; return 1 ;;
  esac
  shasum "$artifact" > "$run_dir/$label-sha1.txt"
}

failures=0
inspect_thin_ppc ioatapi-kext '*/IOATAPIProtocolTransport.kext/Contents/MacOS/IOATAPIProtocolTransport' || failures=$((failures + 1))
inspect_thin_ppc atapi-logger '*/ATAPILogger' || failures=$((failures + 1))

{
  echo "result=$([ "$failures" -eq 0 ] && echo PASS || echo FAIL)"
  echo "failures=$failures"
  echo "install=not_performed"
  echo "kext_load=not_performed"
  echo "logger_execution=not_performed"
  echo "kdebug_sysctl_mutation=not_performed"
  echo "scsi_atapi_commands=not_performed"
  echo "storage_io=not_performed"
  echo "media_mount=not_performed"
  echo "hardware_validation=not_performed"
} > "$run_dir/result.txt"

if [ "$failures" -ne 0 ]; then
  echo "NATIVE_IOATAPI_251_PPC_BUILD_FAIL failures=$failures" >&2
  echo "evidence_dir=$run_dir" >&2
  exit 1
fi

echo "NATIVE_IOATAPI_251_PPC_BUILD_PASS"
echo "evidence_dir=$run_dir"
