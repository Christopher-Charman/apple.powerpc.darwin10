#!/bin/sh
# Native Darwin 10 PowerPC compile/link qualification for AppleMacRISC2PE-187.0.5.
# No KEXT is loaded by this gate.
set -eu

[ "$(uname -s)" = Darwin ] || { echo "Darwin required" >&2; exit 1; }
case "$(uname -r)" in 10.*) ;; *) echo "Darwin 10 required" >&2; exit 1 ;; esac
case "$(uname -p)" in powerpc|powerpc64) ;; *) echo "PowerPC host required" >&2; exit 1 ;; esac
for tool in git xcodebuild file lipo nm otool shasum; do
  command -v "$tool" >/dev/null 2>&1 || { echo "required tool missing: $tool" >&2; exit 1; }
done

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(CDPATH= cd -- "$script_dir/.." && pwd)
source_tree="$repo_root/src/powerpc/AppleMacRISC2PE-187.0.5"
project="$source_tree/AppleMacRISC2PE.xcodeproj"

: "${SLPPC_WORKDIR:=$HOME/slppc-native-qualification}"
mkdir -p "$SLPPC_WORKDIR"
[ -d "$SLPPC_WORKDIR" ] && [ ! -L "$SLPPC_WORKDIR" ] || { echo "unsafe SLPPC_WORKDIR" >&2; exit 1; }
run_dir=$(mktemp -d "$SLPPC_WORKDIR/macrisc2pe-ppc-build.XXXXXXXX")
objroot="$run_dir/obj"
symroot="$run_dir/sym"
mkdir -p "$objroot" "$symroot"

{
  echo "gate=NATIVE_MACRISC2PE_187_0_5_PPC_BUILD"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "source_tree=$(git -C "$repo_root" rev-parse HEAD:src/powerpc/AppleMacRISC2PE-187.0.5)"
  echo "uname=$(uname -a)"
  echo "xcodebuild=$(xcodebuild -version 2>&1 | tr '\n' ';')"
} > "$run_dir/environment.txt"

xcodebuild \
  -project "$project" \
  -target AppleMacRISC2PE \
  -configuration Deployment \
  SDKROOT=macosx10.6 \
  MACOSX_DEPLOYMENT_TARGET=10.6 \
  ARCHS=ppc VALID_ARCHS=ppc \
  OBJROOT="$objroot" SYMROOT="$symroot" \
  build > "$run_dir/xcodebuild.log" 2>&1
cat "$run_dir/xcodebuild.log"

for name in AppleMacRISC2PE IOPlatformFunction Portable_PlatformMonitor PB5_1_PlatformMonitor Portable2003_PlatformMonitor Portable2004_PlatformMonitor; do
  binary=$(find "$symroot" -type f -path "*/$name.kext/Contents/MacOS/$name" -print | head -1)
  [ -n "$binary" ] && [ -f "$binary" ] || { echo "$name executable not found" >&2; exit 1; }
  file "$binary" | tee "$run_dir/$name-file.txt"
  info=$(lipo -info "$binary")
  printf '%s\n' "$info" | tee "$run_dir/$name-lipo.txt"
  case "$info" in *" is architecture: ppc") ;; *) echo "expected thin ppc $name" >&2; exit 1 ;; esac
  nm -u "$binary" > "$run_dir/$name-undefined.txt" || true
  otool -hv "$binary" > "$run_dir/$name-otool.txt" || true
  shasum "$binary" > "$run_dir/$name-sha1.txt"
done

{
  echo "result=PASS"
  echo "kext_load=not_performed"
  echo "sleep_wake=not_performed"
  echo "dfs_thermal_hardware=not_performed"
} > "$run_dir/result.txt"

echo NATIVE_MACRISC2PE_187_0_5_PPC_BUILD_PASS
echo "evidence_dir=$run_dir"
