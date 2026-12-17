#!/bin/sh
# Native Darwin 10 PowerPC compile/link qualification for AppleUSBAudio-273.4.1.
# This gate must not load the KEXT or perform USB/audio I/O.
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
source_tree="$repo_root/src/powerpc/AppleUSBAudio-273.4.1"
project="$source_tree/AppleUSBAudio.xcodeproj"

[ -d "$project" ] || { echo "AppleUSBAudio project missing" >&2; exit 1; }

: "${SLPPC_WORKDIR:=$HOME/slppc-native-qualification}"
mkdir -p "$SLPPC_WORKDIR"
[ -d "$SLPPC_WORKDIR" ] && [ ! -L "$SLPPC_WORKDIR" ] || {
  echo "unsafe SLPPC_WORKDIR" >&2
  exit 1
}

run_dir=$(mktemp -d "$SLPPC_WORKDIR/appleusbaudio-273-build.XXXXXXXX")
objroot="$run_dir/obj"
symroot="$run_dir/sym"
mkdir -p "$objroot" "$symroot"

{
  echo "gate=NATIVE_APPLEUSBAUDIO_273_PPC_BUILD"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "source_tree=$(git -C "$repo_root" rev-parse HEAD:src/powerpc/AppleUSBAudio-273.4.1)"
  echo "uname=$(uname -a)"
  echo "processor=$(uname -p)"
  echo "product=$(sw_vers -productVersion 2>/dev/null || true)"
  echo "xcodebuild=$(xcodebuild -version 2>&1 | tr '\n' ';')"
  echo "run_dir=$run_dir"
} > "$run_dir/environment.txt"

xcodebuild \
  -project "$project" \
  -target "AppleUSBAudio (Kernel Extension)" \
  -configuration Deployment \
  ARCHS=ppc \
  VALID_ARCHS=ppc \
  MACOSX_DEPLOYMENT_TARGET=10.6 \
  OBJROOT="$objroot" \
  SYMROOT="$symroot" \
  build > "$run_dir/xcodebuild.log" 2>&1

cat "$run_dir/xcodebuild.log"

kext_binary=$(find "$symroot" -type f -path '*/AppleUSBAudio.kext/Contents/MacOS/AppleUSBAudio' -print | head -1)
float_lib=$(find "$symroot" -type f -name 'libAppleUSBAudioFloatLib.a' -print | head -1)

[ -n "$kext_binary" ] && [ -f "$kext_binary" ] || {
  echo "AppleUSBAudio KEXT executable not found" >&2
  exit 1
}
[ -n "$float_lib" ] && [ -f "$float_lib" ] || {
  echo "AppleUSBAudioFloatLib product not found" >&2
  exit 1
}

for item in "kext:$kext_binary" "floatlib:$float_lib"; do
  name=${item%%:*}
  binary=${item#*:}
  file "$binary" | tee "$run_dir/$name-file.txt"
  lipo_info=$(lipo -info "$binary")
  printf '%s\n' "$lipo_info" | tee "$run_dir/$name-lipo.txt"
  case "$lipo_info" in
    *" is architecture: ppc") ;;
    *)
      echo "expected thin ppc product for $name" >&2
      exit 1
      ;;
  esac
  shasum "$binary" > "$run_dir/$name-sha1.txt"
done

otool -hv "$kext_binary" > "$run_dir/kext-otool-header.txt"
nm -u "$kext_binary" > "$run_dir/kext-undefined-symbols.txt" || true
nm "$float_lib" > "$run_dir/floatlib-symbols.txt" || true

{
  echo "result=PASS"
  echo "kext_binary=$kext_binary"
  echo "float_library=$float_lib"
  echo "load_test=not_performed"
  echo "usb_runtime=not_performed"
  echo "audio_runtime=not_performed"
} > "$run_dir/result.txt"

printf '%s\n' "NATIVE_APPLEUSBAUDIO_273_PPC_BUILD_PASS"
printf '%s\n' "evidence_dir=$run_dir"
