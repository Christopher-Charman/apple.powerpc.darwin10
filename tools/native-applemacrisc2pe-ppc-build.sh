#!/bin/sh
# Native Darwin 10 PowerPC compile/link qualification for AppleMacRISC2PE.
# This gate builds and inspects the KEXT graph; it must not load any KEXT.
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
source_tree="$repo_root/src/powerpc/AppleMacRISC2PE-187.0.5"
project="$source_tree/AppleMacRISC2PE.xcodeproj"

[ -d "$project" ] || { echo "AppleMacRISC2PE project missing" >&2; exit 1; }

: "${SLPPC_WORKDIR:=$HOME/slppc-native-qualification}"
mkdir -p "$SLPPC_WORKDIR"
[ -d "$SLPPC_WORKDIR" ] && [ ! -L "$SLPPC_WORKDIR" ] || {
  echo "unsafe SLPPC_WORKDIR" >&2
  exit 1
}

run_dir=$(mktemp -d "$SLPPC_WORKDIR/applemacrisc2pe-build.XXXXXXXX")
objroot="$run_dir/obj"
symroot="$run_dir/sym"
mkdir -p "$objroot" "$symroot"

{
  echo "gate=NATIVE_APPLEMACRISC2PE_PPC_BUILD"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "source_tree=$(git -C "$repo_root" rev-parse HEAD:src/powerpc/AppleMacRISC2PE-187.0.5)"
  echo "uname=$(uname -a)"
  echo "processor=$(uname -p)"
  echo "product=$(sw_vers -productVersion 2>/dev/null || true)"
  echo "xcodebuild=$(xcodebuild -version 2>&1 | tr '\n' ';')"
} > "$run_dir/environment.txt"

xcodebuild \
  -project "$project" \
  -target AppleMacRISC2PE \
  -configuration Deployment \
  ARCHS=ppc \
  VALID_ARCHS=ppc \
  MACOSX_DEPLOYMENT_TARGET=10.6 \
  OBJROOT="$objroot" \
  SYMROOT="$symroot" \
  build > "$run_dir/xcodebuild.log" 2>&1

cat "$run_dir/xcodebuild.log"

found_main=0
for name in \
  AppleMacRISC2PE \
  Portable_PlatformMonitor \
  PB5_1_PlatformMonitor \
  Portable2003_PlatformMonitor \
  Portable2004_PlatformMonitor
do
  binary=$(find "$symroot" -type f -path "*/$name.kext/Contents/MacOS/$name" -print | head -1)
  if [ -z "$binary" ]; then
    if [ "$name" = AppleMacRISC2PE ]; then
      echo "AppleMacRISC2PE KEXT executable not found" >&2
      exit 1
    fi
    echo "dependency_binary_not_emitted=$name" >> "$run_dir/result.txt"
    continue
  fi

  [ "$name" != AppleMacRISC2PE ] || found_main=1
  file "$binary" | tee "$run_dir/$name-file.txt"
  info=$(lipo -info "$binary")
  printf '%s\n' "$info" | tee "$run_dir/$name-lipo.txt"
  case "$info" in
    *" is architecture: ppc") ;;
    *)
      echo "expected thin ppc executable for $name" >&2
      exit 1
      ;;
  esac
  otool -hv "$binary" > "$run_dir/$name-otool-header.txt"
  nm -u "$binary" > "$run_dir/$name-undefined-symbols.txt" || true
  shasum "$binary" > "$run_dir/$name-sha1.txt"
done

[ "$found_main" -eq 1 ] || exit 1

{
  echo "result=PASS"
  echo "load_test=not_performed"
  echo "applepmu_runtime=not_performed"
  echo "hardware_runtime=not_performed"
} >> "$run_dir/result.txt"

printf '%s\n' "NATIVE_APPLEMACRISC2PE_PPC_BUILD_PASS"
printf '%s\n' "evidence_dir=$run_dir"
