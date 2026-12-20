#!/bin/sh
# Native Darwin 10 PowerPC compile/link qualification for accepted autofs-154.
# Builds/inspects only: no install, KEXT load, automount mutation, mount or network action.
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
source_tree="$repo_root/src/powerpc/autofs-154"
project="$source_tree/autofs.xcode"

[ -d "$project" ] || { echo "autofs Xcode project missing" >&2; exit 1; }

: "${SLPPC_WORKDIR:=$HOME/slppc-native-qualification}"
mkdir -p "$SLPPC_WORKDIR"
[ -d "$SLPPC_WORKDIR" ] && [ ! -L "$SLPPC_WORKDIR" ] || {
  echo "unsafe SLPPC_WORKDIR" >&2
  exit 1
}

run_dir=$(mktemp -d "$SLPPC_WORKDIR/autofs-154-build.XXXXXXXX")
objroot="$run_dir/obj"
symroot="$run_dir/sym"
mkdir -p "$objroot" "$symroot"

{
  echo "gate=NATIVE_AUTOFS_154_PPC_BUILD"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "source_tree=$(git -C "$repo_root" rev-parse HEAD:src/powerpc/autofs-154)"
  echo "uname=$(uname -a)"
  echo "processor=$(uname -p)"
  echo "product=$(sw_vers -productVersion 2>/dev/null || true)"
  echo "xcodebuild=$(xcodebuild -version 2>&1 | tr '\n' ';')"
} > "$run_dir/environment.txt"

if ! xcodebuild \
    -project "$project" \
    -target "autofs" \
    -configuration Release \
    SDKROOT=macosx10.6 \
    MACOSX_DEPLOYMENT_TARGET=10.6 \
    ARCHS=ppc \
    VALID_ARCHS=ppc \
    ONLY_ACTIVE_ARCH=NO \
    OBJROOT="$objroot" \
    SYMROOT="$symroot" \
    build > "$run_dir/xcodebuild.log" 2>&1; then
  rc=$?
  tail -n 60 "$run_dir/xcodebuild.log" >&2 || true
  echo "NATIVE_AUTOFS_154_PPC_BUILD_FAIL build_exit=$rc" >&2
  echo "evidence_dir=$run_dir" >&2
  exit "$rc"
fi

failures=0
inspect_binary()
{
  label=$1
  pattern=$2
  artifact=$(find "$symroot" -type f -path "$pattern" -print | head -1)
  [ -n "$artifact" ] || {
    echo "expected product not found: $label ($pattern)" >&2
    failures=$((failures + 1))
    return
  }
  file "$artifact" > "$run_dir/$label-file.txt"
  info=$(lipo -info "$artifact" 2>&1) || {
    printf '%s\n' "$info" > "$run_dir/$label-lipo.txt"
    failures=$((failures + 1))
    return
  }
  printf '%s\n' "$info" > "$run_dir/$label-lipo.txt"
  case "$info" in
    *" is architecture: ppc") ;;
    *)
      echo "expected thin ppc product: $artifact" >&2
      failures=$((failures + 1))
      ;;
  esac
  shasum "$artifact" > "$run_dir/$label-sha1.txt"
}

inspect_binary autofs-kext '*/autofs.kext/Contents/MacOS/autofs'
inspect_binary mount_autofs '*/mount_autofs'
inspect_binary mount_url '*/mount_url'
inspect_binary automountd '*/automountd'
inspect_binary automount '*/automount'
inspect_binary autofsd '*/autofsd'

{
  echo "result=$([ "$failures" -eq 0 ] && echo PASS || echo FAIL)"
  echo "failures=$failures"
  echo "install=not_performed"
  echo "kext_load=not_performed"
  echo "automount_configuration=not_modified"
  echo "runtime_mount=not_performed"
  echo "directory_network_services=not_contacted"
  echo "netfs_nfs_traffic=not_performed"
} > "$run_dir/result.txt"

if [ "$failures" -ne 0 ]; then
  echo "NATIVE_AUTOFS_154_PPC_BUILD_FAIL failures=$failures" >&2
  echo "evidence_dir=$run_dir" >&2
  exit 1
fi

echo "NATIVE_AUTOFS_154_PPC_BUILD_PASS"
echo "evidence_dir=$run_dir"
