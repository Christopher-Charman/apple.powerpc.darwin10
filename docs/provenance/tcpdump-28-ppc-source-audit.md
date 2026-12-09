# tcpdump-28: cumulative PowerPC source acceptance

Acceptance source base: canonical `PowerPC` commit
`efd99c37c84d65bc04b8b5250ff8a90379cf6842` after merged PR #379.
This review branch also carries the documentation synchronization prepared by
PR #380; no tcpdump source change is introduced here.

The canonical working tree already contains the PowerPC packet-alignment
correction merged by PR #260. This acceptance does **not** reapply or widen
that correction; it pins the complete current `tcpdump-28` component state
against pristine 10.6.8.

## Exact cumulative state

- pristine 10.6.8 tree: `45314e6bfba73aa82752e8c12d9cb2fe9292cf91`
- active PowerPC tree: `8a75470a8cd892ffd4397e6cdd39c9490b07b7fe`
- both trees contain 277 recursive entries
- the only differing leaf is `tcpdump/config.h`
- pristine config blob: `e8e9bd818569b5f8282402714f6600b024da1173`
- active config blob: `af82edd7c1235db46db8083f2768672ede81494d`

The active config is exactly the pristine config plus the #260 guard:

`LBL_ALIGN` is defined only when one of `__ppc__`, `__ppc64__` or
`__POWERPC__` is present. The bundled `extract.h` already provides packed
unaligned 16-bit and 32-bit accessors under `LBL_ALIGN`; without that macro
it falls back to direct pointer loads. The Xcode target defines
`HAVE_CONFIG_H`, and packet reader `print-ip.c` includes `config.h`
before `extract.h`, so the corrected generated configuration reaches the
real packet-reading path.

## Release lineage

Leopard 10.5.8 uses `tcpdump-23`. Snow Leopard 10.6 through 10.6.2 uses
`tcpdump-27`; 10.6.3 through 10.6.8 uses `tcpdump-28`. The accepted
PowerPC correction therefore belongs to the final Snow source package and is
not presented as byte-identical Leopard precedent.

The related `libpcap-23.1` assessment recorded by #260 remains NO_CHANGE;
its Apple source already contains the required BPF timeval correction.

## Acceptance

The existing #260 source correction is accepted as the complete cumulative
PowerPC working state for `tcpdump-28`. The historical patch and provenance
remain intact and are linked to this independent acceptance.

This is static source/build-path validation only. It does not claim successful
compilation, linking, packet capture, libpcap/tcpdump ABI behavior, packet
decoding correctness on hardware, or G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
