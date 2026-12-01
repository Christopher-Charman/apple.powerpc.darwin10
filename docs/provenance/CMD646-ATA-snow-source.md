# CMD646 ATA: Snow Leopard PowerPC working sources

## Source identities

The public CMD646 root/controller pair is materialized unchanged under `src/powerpc/` while preserving its version skew.

- `drvAppleCMD646Root-104.2.2`: upstream commit `70365470c5b80a569584c8998c2e74923ede10e4`; donor/active tree `270875f3babaed99d15f944dbd508330f27fe69d`.
- `CMD646ATA-107.3.1`: upstream commit `044bc62b3ccca29bcdba9c6033450ceee4d251da`; upstream/active tree `ab338ff32772b2ab8061700e0f59c56ca439a39b`.

The root remains a verified 10.5.1 release member. The controller remains the latest public Apple controller source and is not relabelled as a 10.5.1/10.6.8 release member.

## Root/controller interface reconciliation

The controller embeds an older `CMD646Root.h`. After ignoring only the copyright-year line, that header is source-identical to the later 10.5.1 root header. The controller therefore consumes the same `CMD646Device` provider interface exposed by the active root.

Both legacy projects already set `VALID_ARCHS = ppc`; no build-setting mutation is needed.

## Snow Leopard API review

Active `IOATAFamily-251.0.1` retains the `IOPCIATA`/`IOATAController` contracts used by the controller, including `provideBusInfo`, `selectConfig`, `getConfig`, `configureTFPointers` and `handleDeviceInterrupt`. Active `IOPCIFamily-144` retains the PCI config, bus-master and device-memory mapping calls used by the pair.

The controller includes `IODBDMA.h` but does not call DBDMA symbols directly; the header remains present in Snow XNU. No new DBDMA runtime dependency is inferred from the unused include.

## Acceptance boundary

This promotion establishes source/API continuity and editable working source. It does not prove KEXT linkage, PCI BAR semantics, ATA timing, DMA behaviour, interrupt delivery, disk I/O or hardware compatibility. No compilation, linking, KEXT loading, PCI access, ATA I/O, DMA execution or hardware validation is performed on PowerPC-Darwin.org.
