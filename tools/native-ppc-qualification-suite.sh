#!/bin/sh
# Aggregate native Darwin 10 PowerPC qualification entrypoint.
#
# This orchestrates the already bounded native gates. It does not load KEXTs,
# mutate hardware, or promote any source candidate.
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

for tool in git sh uname sw_vers sysctl mktemp; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "required tool missing: $tool" >&2
    exit 1
  }
done

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(CDPATH= cd -- "$script_dir/.." && pwd)

base_workdir=${SLPPC_WORKDIR:-"$HOME/slppc-native-qualification"}
mkdir -p "$base_workdir"
[ -d "$base_workdir" ] && [ ! -L "$base_workdir" ] || {
  echo "unsafe SLPPC_WORKDIR" >&2
  exit 1
}

suite_dir=$(mktemp -d "$base_workdir/suite.XXXXXXXX")
logs_dir="$suite_dir/logs"
gate_workdir="$suite_dir/gate-work"
mkdir -p "$logs_dir" "$gate_workdir"

summary="$suite_dir/summary.tsv"
manifest="$suite_dir/manifest.txt"
: > "$summary"

{
  echo "suite=NATIVE_PPC_DARWIN10_QUALIFICATION_SUITE"
  echo "source_revision=$(git -C "$repo_root" rev-parse HEAD)"
  echo "source_branch=$(git -C "$repo_root" rev-parse --abbrev-ref HEAD 2>/dev/null || true)"
  echo "uname=$(uname -a)"
  echo "processor=$(uname -p)"
  echo "product=$(sw_vers -productVersion 2>/dev/null || true)"
  echo "build=$(sw_vers -buildVersion 2>/dev/null || true)"
  echo "xcodebuild=$(xcodebuild -version 2>&1 | tr '\n' ';' 2>/dev/null || true)"
} > "$manifest"

failures=0
gate_count=0

run_gate()
{
  gate_label=$1
  gate_script=$2
  gate_path="$repo_root/$gate_script"
  gate_log="$logs_dir/$gate_label.log"

  gate_count=$((gate_count + 1))

  if [ ! -f "$gate_path" ]; then
    printf 'FAIL\t%s\t%s\tmissing-script\n' "$gate_label" "$gate_script" >> "$summary"
    echo "FAIL $gate_label: missing $gate_script" >&2
    failures=$((failures + 1))
    return
  fi

  echo "RUN  $gate_label ($gate_script)"
  if SLPPC_WORKDIR="$gate_workdir" sh "$gate_path" > "$gate_log" 2>&1; then
    printf 'PASS\t%s\t%s\t0\n' "$gate_label" "$gate_script" >> "$summary"
    echo "PASS $gate_label"
  else
    gate_rc=$?
    printf 'FAIL\t%s\t%s\t%s\n' "$gate_label" "$gate_script" "$gate_rc" >> "$summary"
    echo "FAIL $gate_label (exit $gate_rc); see $gate_log" >&2
    tail -n 40 "$gate_log" >&2 || true
    failures=$((failures + 1))
  fi
}

# Base execution/toolchain canary first.
run_gate smoke tools/native-ppc-darwin10-smoke.sh

# Prepared PPC32 compile/link gates.
run_gate macrisc2-pfparse tools/native-applemacrisc2pe-pfparse-ppc-build.sh
run_gate macrisc2-platform tools/native-applemacrisc2pe-ppc-build.sh
run_gate libauto-ppc32 tools/native-libauto-141.2-ppc-build.sh
run_gate appleusbaudio tools/native-appleusbaudio-273-ppc-build.sh
run_gate configd-desktop tools/native-configd-293.8-ppc-build.sh
run_gate autofs tools/native-autofs-154-ppc-build.sh
run_gate apple16x50serial tools/native-apple16x50serial-24-ppc-build.sh
run_gate ioatafamily-downstream tools/native-ioatafamily-251.0.1-downstream-ppc-build.sh
run_gate usbtracer tools/native-usbtracer-424.4.1-ppc-build.sh
run_gate appleraid tools/native-appleraid-4.0.6-ppc-build.sh
run_gate applepmu tools/native-applepmu-ppc-build.sh
run_gate ioadb-pmu-consumer tools/native-ioadbfamily-6-pmu-adb-ppc-build.sh
run_gate pccard-pmu-eject tools/native-iopccardfamily-48-pmu-eject-ppc-build.sh
run_gate aoa-missing-codecs tools/native-aoa-missing-codecs-ppc-build.sh

include_ppc64=${SLPPC_INCLUDE_PPC64:-auto}
run_ppc64=0
case "$include_ppc64" in
  1|yes|true)
    run_ppc64=1
    ;;
  0|no|false)
    run_ppc64=0
    ;;
  auto)
    for key in hw.cpu64bit_capable hw.optional.64bitops; do
      value=$(sysctl -n "$key" 2>/dev/null || true)
      if [ "$value" = 1 ]; then
        run_ppc64=1
      fi
    done
    ;;
  *)
    echo "SLPPC_INCLUDE_PPC64 must be auto, 0, or 1" >&2
    exit 2
    ;;
esac

if [ "$run_ppc64" -eq 1 ]; then
  run_gate libauto-ppc64 tools/native-libauto-141.2-ppc64-build.sh
else
  printf 'SKIP\t%s\t%s\t%s\n'     "libauto-ppc64"     "tools/native-libauto-141.2-ppc64-build.sh"     "host-not-confirmed-ppc64" >> "$summary"
  echo "SKIP libauto-ppc64 (set SLPPC_INCLUDE_PPC64=1 to require it)"
fi

{
  echo "gate_count=$gate_count"
  echo "failures=$failures"
  echo "kext_load=not_performed"
  echo "hardware_mutation=not_performed"
  echo "candidate_promotion=not_performed"
} >> "$manifest"

if [ "$failures" -ne 0 ]; then
  {
    echo "result=FAIL"
    echo "failures=$failures"
  } > "$suite_dir/result.txt"
  echo "NATIVE_PPC_DARWIN10_QUALIFICATION_SUITE_FAIL failures=$failures" >&2
  echo "evidence_dir=$suite_dir" >&2
  exit 1
fi

{
  echo "result=PASS"
  echo "failures=0"
} > "$suite_dir/result.txt"

echo "NATIVE_PPC_DARWIN10_QUALIFICATION_SUITE_PASS"
echo "evidence_dir=$suite_dir"
