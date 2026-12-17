#!/bin/sh
# Native Darwin 10 PowerPC compile/link qualification for non-active
# AppleOnboardAudio Onyx/Toonie reconstruction candidates.
# This gate must not load either KEXT.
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

for tool in git xcodebuild make gcc-4.0 g++-4.0 file lipo otool nm shasum; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "required tool missing: $tool" >&2
    exit 1
  }
done

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(CDPATH= cd -- "$script_dir/.." && pwd)
active="$repo_root/src/powerpc/AppleOnboardAudio-258.3.1"
recon="$repo_root/historical/reconstructions/AppleOnboardAudio-258.3.1"
toonie="$recon/AppleToonieAudio"
onyx="$recon/OpenOnyx"

for path in "$active/AppleOnboardAudio.xcodeproj" "$toonie/AppleToonieAudio.cpp" "$toonie/AppleToonieAudio.h" "$onyx/Makefile"; do
  [ -e "$path" ] || { echo "required source missing: $path" >&2; exit 1; }
done

: "${SLPPC_WORKDIR:=$HOME/slppc-native-qualification}"
mkdir -p "$SLPPC_WORKDIR"
[ -d "$SLPPC_WORKDIR" ] && [ ! -L "$SLPPC_WORKDIR" ] || {
  echo "unsafe SLPPC_WORKDIR" >&2
  exit 1
}

run_dir=$(mktemp -d "$SLPPC_WORKDIR/aoa-codecs-build.XXXXXXXX")
toonie_tree="$run_dir/AppleOnboardAudio-258.3.1"
toonie_obj="$run_dir/toonie-obj"
toonie_sym="$run_dir/toonie-sym"
onyx_obj="$run_dir/onyx-obj"
onyx_sym="$run_dir/onyx-sym"
onyx_dst="$run_dir/onyx-dst"

cp -R "$active" "$toonie_tree"
cp "$toonie/AppleToonieAudio.cpp" "$toonie_tree/AppleOnboardAudio/AppleToonieAudio/AppleToonieAudio.cpp"
cp "$toonie/AppleToonieAudio.h" "$toonie_tree/AppleOnboardAudio/AppleToonieAudio/AppleToonieAudio.h"
mkdir -p "$toonie_obj" "$toonie_sym" "$onyx_obj" "$onyx_sym" "$onyx_dst"

{
  echo "gate=NATIVE_AOA_MISSING_CODECS_PPC_BUILD"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "uname=$(uname -a)"
  echo "processor=$(uname -p)"
  echo "product=$(sw_vers -productVersion 2>/dev/null || true)"
  echo "xcodebuild=$(xcodebuild -version 2>&1 | tr '\n' ';')"
  echo "run_dir=$run_dir"
} > "$run_dir/environment.txt"

xcodebuild \
  -project "$toonie_tree/AppleOnboardAudio.xcodeproj" \
  -target AppleToonieAudio \
  -configuration Release \
  ARCHS=ppc \
  VALID_ARCHS=ppc \
  MACOSX_DEPLOYMENT_TARGET=10.6 \
  OBJROOT="$toonie_obj" \
  SYMROOT="$toonie_sym" \
  build > "$run_dir/toonie-xcodebuild.log" 2>&1

cat "$run_dir/toonie-xcodebuild.log"

toonie_binary=$(find "$toonie_sym" -type f -path '*/AppleToonieAudio.kext/Contents/MacOS/AppleToonieAudio' -print | head -1)
[ -n "$toonie_binary" ] && [ -f "$toonie_binary" ] || {
  echo "AppleToonieAudio KEXT executable not found" >&2
  exit 1
}

make -C "$onyx" \
  SRCROOT="$onyx" \
  OBJROOT="$onyx_obj" \
  SYMROOT="$onyx_sym" \
  DSTROOT="$onyx_dst" \
  AOA_HEADERS="$active/AppleOnboardAudio" \
  install > "$run_dir/openonyx-build.log" 2>&1

cat "$run_dir/openonyx-build.log"

onyx_binary="$onyx_dst/System/Library/Extensions/OpenOnyx.kext/Contents/MacOS/OpenOnyx"
[ -f "$onyx_binary" ] || {
  echo "OpenOnyx KEXT executable not found" >&2
  exit 1
}

for item in "toonie:$toonie_binary" "onyx:$onyx_binary"; do
  name=${item%%:*}
  binary=${item#*:}

  file "$binary" | tee "$run_dir/$name-file.txt"
  lipo_info=$(lipo -info "$binary")
  printf '%s\n' "$lipo_info" | tee "$run_dir/$name-lipo.txt"
  case "$lipo_info" in
    *" is architecture: ppc") ;;
    *)
      echo "expected a thin ppc executable for $name" >&2
      exit 1
      ;;
  esac

  otool -hv "$binary" > "$run_dir/$name-otool-header.txt"
  nm -u "$binary" > "$run_dir/$name-undefined-symbols.txt" || true
  shasum "$binary" > "$run_dir/$name-sha1.txt"
done

{
  echo "result=PASS"
  echo "toonie_binary=$toonie_binary"
  echo "onyx_binary=$onyx_binary"
  echo "load_test=not_performed"
  echo "hardware_runtime=not_performed"
} > "$run_dir/result.txt"

printf '%s\n' "NATIVE_AOA_MISSING_CODECS_PPC_BUILD_PASS"
printf '%s\n' "evidence_dir=$run_dir"
