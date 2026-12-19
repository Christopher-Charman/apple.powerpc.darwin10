#!/bin/sh
# Native Darwin 10 PowerPC compile/link qualification for accepted configd-293.8 desktop targets.
# This gate builds and inspects products only. It performs no install or runtime/network action.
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
source_tree="$repo_root/src/powerpc/configd-293.8"
project="$source_tree/configd.xcodeproj"

[ -d "$project" ] || { echo "configd Xcode project missing" >&2; exit 1; }

: "${SLPPC_WORKDIR:=$HOME/slppc-native-qualification}"
mkdir -p "$SLPPC_WORKDIR"
[ -d "$SLPPC_WORKDIR" ] && [ ! -L "$SLPPC_WORKDIR" ] || {
  echo "unsafe SLPPC_WORKDIR" >&2
  exit 1
}

run_dir=$(mktemp -d "$SLPPC_WORKDIR/configd-293.8-build.XXXXXXXX")
objroot="$run_dir/obj"
symroot="$run_dir/sym"
logs="$run_dir/logs"
mkdir -p "$objroot" "$symroot" "$logs"

summary="$run_dir/summary.tsv"
: > "$summary"

{
  echo "gate=NATIVE_CONFIGD_293_8_PPC_BUILD"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "source_tree=$(git -C "$repo_root" rev-parse HEAD:src/powerpc/configd-293.8)"
  echo "uname=$(uname -a)"
  echo "processor=$(uname -p)"
  echo "product=$(sw_vers -productVersion 2>/dev/null || true)"
  echo "xcodebuild=$(xcodebuild -version 2>&1 | tr '\n' ';')"
} > "$run_dir/environment.txt"

targets_file="$run_dir/targets.txt"
cat > "$targets_file" <<'TARGETS'
SystemConfiguration.framework
libsystem_configuration.a
IPMonitor.bundle
InterfaceNamer.bundle
KernelEventMonitor.a
KernelEventMonitor.bundle
LinkConfiguration.a
LinkConfiguration.bundle
NetworkIdentification.a
NetworkIdentification.bundle
PreferencesMonitor.a
PreferencesMonitor.bundle
SCMonitor
configd
scutil
scselect
scselect_10.5
get-network-info
set-network-info
SCHelper
ATconfig.bundle
net-smb-conf
sc_auth
TARGETS

failures=0
while IFS= read -r target; do
  [ -n "$target" ] || continue
  safe=$(printf '%s' "$target" | tr '/ .' '___')
  log="$logs/$safe.log"
  echo "BUILD $target"
  if xcodebuild \
      -project "$project" \
      -target "$target" \
      -configuration Release \
      SDKROOT=macosx10.6 \
      MACOSX_DEPLOYMENT_TARGET=10.6 \
      ARCHS=ppc \
      VALID_ARCHS=ppc \
      ONLY_ACTIVE_ARCH=NO \
      OBJROOT="$objroot" \
      SYMROOT="$symroot" \
      build > "$log" 2>&1; then
    printf 'PASS\t%s\t0\n' "$target" >> "$summary"
  else
    rc=$?
    printf 'FAIL\t%s\t%s\n' "$target" "$rc" >> "$summary"
    echo "FAIL $target (exit $rc); see $log" >&2
    tail -n 40 "$log" >&2 || true
    failures=$((failures + 1))
  fi
done < "$targets_file"

inspect_named()
{
  name=$1
  artifact=$(find "$symroot" -type f -name "$name" -print | head -1)
  [ -n "$artifact" ] || {
    echo "expected product not found: $name" >&2
    failures=$((failures + 1))
    return
  }

  file "$artifact" > "$run_dir/$name-file.txt"
  info=$(lipo -info "$artifact" 2>&1) || {
    echo "$info" > "$run_dir/$name-lipo.txt"
    failures=$((failures + 1))
    return
  }
  printf '%s\n' "$info" > "$run_dir/$name-lipo.txt"
  case "$info" in
    *" is architecture: ppc") ;;
    *)
      echo "expected thin ppc product: $artifact" >&2
      failures=$((failures + 1))
      ;;
  esac
  shasum "$artifact" > "$run_dir/$name-sha1.txt"
}

if [ "$failures" -eq 0 ]; then
  inspect_named SystemConfiguration
  inspect_named configd
  inspect_named scutil
  inspect_named scselect
  inspect_named SCHelper
  inspect_named SCMonitor
  inspect_named ATconfig
fi

{
  echo "targets=23"
  echo "failures=$failures"
  echo "install=not_performed"
  echo "runtime_network_actions=not_performed"
  echo "embedded_targets=not_built"
} > "$run_dir/result.txt"

if [ "$failures" -ne 0 ]; then
  echo "NATIVE_CONFIGD_293_8_PPC_BUILD_FAIL failures=$failures" >&2
  echo "evidence_dir=$run_dir" >&2
  exit 1
fi

echo "NATIVE_CONFIGD_293_8_PPC_BUILD_PASS"
echo "evidence_dir=$run_dir"
