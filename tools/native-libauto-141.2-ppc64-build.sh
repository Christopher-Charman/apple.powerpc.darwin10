#!/bin/sh
# Native Darwin 10 PowerPC64 compile/link qualification for libauto-141.2.
# Builds the Snow LibSystem aggregate dependencies only; no runtime test.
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

for tool in git xcodebuild file lipo nm otool shasum; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "required tool missing: $tool" >&2
    exit 1
  }
done

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(CDPATH= cd -- "$script_dir/.." && pwd)
source_tree="$repo_root/src/powerpc/libauto-141.2"
project="$source_tree/auto.xcodeproj"

[ -d "$project" ] || { echo "libauto Xcode project missing" >&2; exit 1; }

: "${SLPPC_WORKDIR:=$HOME/slppc-native-qualification}"
mkdir -p "$SLPPC_WORKDIR"
[ -d "$SLPPC_WORKDIR" ] && [ ! -L "$SLPPC_WORKDIR" ] || {
  echo "unsafe SLPPC_WORKDIR" >&2
  exit 1
}

run_dir=$(mktemp -d "$SLPPC_WORKDIR/libauto-141.2-ppc64-build.XXXXXXXX")
objroot="$run_dir/obj"
symroot="$run_dir/sym"
mkdir -p "$objroot" "$symroot"

{
  echo "gate=NATIVE_LIBAUTO_141_2_PPC64_BUILD"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "source_tree=$(git -C "$repo_root" rev-parse HEAD:src/powerpc/libauto-141.2)"
  echo "uname=$(uname -a)"
  echo "processor=$(uname -p)"
  echo "product=$(sw_vers -productVersion 2>/dev/null || true)"
  echo "xcodebuild=$(xcodebuild -version 2>&1 | tr '\n' ';')"
  echo "run_dir=$run_dir"
} > "$run_dir/environment.txt"

xcodebuild \
  -project "$project" \
  -target LibSystem \
  -configuration Release \
  ARCHS=ppc64 \
  VALID_ARCHS=ppc64 \
  OBJROOT="$objroot" \
  SYMROOT="$symroot" \
  build > "$run_dir/xcodebuild.log" 2>&1

cat "$run_dir/xcodebuild.log"

static_lib=$(find "$symroot" -type f -name 'libauto.a' -print | head -1)
compat_dylib=$(find "$symroot" -type f -name 'libauto.dylib' -print | head -1)

[ -n "$static_lib" ] && [ -f "$static_lib" ] || {
  echo "libauto.a product not found" >&2
  exit 1
}
[ -n "$compat_dylib" ] && [ -f "$compat_dylib" ] || {
  echo "libauto compatibility dylib not found" >&2
  exit 1
}

for item in "static:$static_lib" "compat:$compat_dylib"; do
  name=${item%%:*}
  binary=${item#*:}
  file "$binary" | tee "$run_dir/$name-file.txt"
  lipo_info=$(lipo -info "$binary")
  printf '%s\n' "$lipo_info" | tee "$run_dir/$name-lipo.txt"
  case "$lipo_info" in
    *" is architecture: ppc64") ;;
    *)
      echo "expected thin ppc64 product for $name" >&2
      exit 1
      ;;
  esac
  shasum "$binary" > "$run_dir/$name-sha1.txt"
  nm "$binary" > "$run_dir/$name-symbols.txt" || true
done

otool -L "$compat_dylib" > "$run_dir/compat-otool-libraries.txt" || true

{
  echo "result=PASS"
  echo "static_library=$static_lib"
  echo "compatibility_dylib=$compat_dylib"
  echo "libsystem_integration=not_performed"
  echo "objc_gc_runtime=not_performed"
} > "$run_dir/result.txt"

printf '%s\n' "NATIVE_LIBAUTO_141_2_PPC64_BUILD_PASS"
printf '%s\n' "evidence_dir=$run_dir"
