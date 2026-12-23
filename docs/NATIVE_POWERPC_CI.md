# Native PowerPC CI integration

The comprehensive native acceptance entrypoint is:

```sh
sh tools/native-ppc-qualification-suite.sh
```

Run it only on an owned Mac running Darwin 10 with an installed
PowerPC-capable Xcode toolchain. The suite verifies the host first, preserves
all evidence under `SLPPC_WORKDIR` (default:
`$HOME/slppc-native-qualification`), runs every currently prepared PPC32
compile/link gate, and writes one aggregate `manifest.txt`, `summary.tsv`
and `result.txt` while retaining each gate's full log and every component
evidence directory that the underlying gate emits. The base smoke canary is
self-cleaning by design, so its aggregate log/result is retained rather than
its temporary executable.

The suite currently orchestrates, in order:

- the native Darwin 10 / PowerPC smoke canary;
- MacRISC2 `PFParse`;
- MacRISC2 platform/monitor targets;
- `libauto-141.2` PPC32;
- `AppleUSBAudio-273.4.1`;
- all 23 accepted `configd-293.8` desktop targets;
- `autofs-154`;
- the `Apple16X50Serial-24` core target;
- the chained `IOATAFamily-251.0.1 → IOATAPIProtocolTransport-251.0.1/ATAPILogger` producer/consumer path;
- standalone IOUSBFamily `USBTracer` (build-only; never executed by the gate);
- the `AppleRAID-4.0.6` aggregate target (KEXT, static library and `artest`);
- the isolated ApplePMU reconstruction;
- the restored IOADBFamily PMU-backed ADB consumer;
- `ApplePMUPCCardEject`;
- the non-active AppleOnboardAudio OpenOnyx/Toonie reconstruction candidates.

The suite continues after a failed component gate so the first physical run
collects the full failure set instead of hiding later incompatibilities behind
the first error. Its final exit status is failure when any required PPC32 gate
fails.

`libauto-141.2` PPC64 qualification is conditional. By default
`SLPPC_INCLUDE_PPC64=auto` checks the host's published 64-bit capability
sysctls and runs the PPC64 gate only when the machine reports support. Set
`SLPPC_INCLUDE_PPC64=1` to require that gate explicitly, or `0` to skip it.

The underlying smoke test remains available independently as
`sh tools/native-ppc-darwin10-smoke.sh`. It compiles a 32-bit PPC Mach-O
executable, verifies its architecture/header and executes that user-space
canary. Component gates compile/link and inspect their bounded products; they
do not load KEXTs, mutate hardware, or promote reconstruction candidates.

GitHub's stock Actions runner and `actions/checkout` must **not** be assumed to
execute on Mac OS X 10.6. Connect physical Macs through a compatible,
independently verified controller/transport and publish authenticated results
back to GitHub. Do not label a job `self-hosted` on a physical Mac until the
runner implementation is proven to support Darwin 10.

The planned 11-machine fleet requires individual machine inventory,
OS/SDK/toolchain qualification, authentication, isolation and result provenance
before automatic dispatch. No secrets or machine identifiers are embedded
here. Source-only CI verifies the orchestration contract on Linux; it is not a
substitute for a native PowerPC result.
