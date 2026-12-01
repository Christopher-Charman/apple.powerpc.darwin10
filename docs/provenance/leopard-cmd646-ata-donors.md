# Leopard CMD646 ATA donor layer

This layer recovers the exact public Apple source available for the CMD646 PCI ATA root/controller chain. The root is stored under its verified 10.5.1 release membership; the controller, absent from Apple release manifests, is stored as a separately labelled historical candidate:

| Project | Apple tag | Commit | Exact tree | Blobs |
| --- | --- | --- | --- | ---: |
| drvAppleCMD646Root | `drvAppleCMD646Root-104.2.2` | `70365470c5b80a569584c8998c2e74923ede10e4` | `270875f3babaed99d15f944dbd508330f27fe69d` | 4 |
| CMD646ATA | `CMD646ATA-107.3.1` | `044bc62b3ccca29bcdba9c6033450ceee4d251da` | `ab338ff32772b2ab8061700e0f59c56ca439a39b` | 6 |

The materialized root subtree matches the listed Apple Git tree exactly. The controller is not materialized as release source: it is pinned as a historical gitlink at the listed Apple commit, with its upstream tree identity retained here for provenance.

## Public-source lineage

Apple's 10.5.1 OSS release inventory publishes `drvAppleCMD646Root-104.2.2`, whose source commit dates from 2007. Apple did not publish a matching 2007 `CMD646ATA` tag. The latest public controller tag is `CMD646ATA-107.3.1`, from 2005.

That version asymmetry is retained explicitly rather than hidden. The public source nevertheless provides an unambiguous dependency edge:

- `CMD646Root` matches an `IOPCIDevice` and publishes `CMD646Device` nubs representing ATA channels;
- `CMD646ATA-107.3.1` directly includes `CMD646Root.h`;
- its project matches `CMD646Device`, declares `com.apple.driver.CMD646Root`, and declares `com.apple.iokit.IOATAFamily`;
- `CMD646ATA` subclasses `IOPCIATA`.

The pair therefore captures the complete public CMD646 root/controller source path available from Apple, while preserving the fact that the controller source predates the final Leopard root update.

## Scope boundary

The root remains immutable release source at `src/releases/10.5.1/drvAppleCMD646Root-104.2.2/`; the controller remains separately labelled at `historical/10.5/CMD646ATA/CMD646ATA-107.3.1/`. The controller/root version skew makes promotion especially dependent on source-delta review. Before any active working-tree copy is created, the root/controller interface plus Snow Leopard IOATA/IOPCI KPI, timing, DMA, endian, matching and power-management paths must be reconciled.

No compilation, ATA I/O, PCI configuration, KEXT loading or hardware validation is performed on PowerPC-Darwin.org.

## Promoted working source

The immutable donor identities remain unchanged. Reviewed active copies are now materialized at `src/powerpc/drvAppleCMD646Root-104.2.2/` and `src/powerpc/CMD646ATA-107.3.1/`. The root tree remains exact to the 10.5.1 release source; the controller tree remains exact to Apple commit `044bc62b3ccca29bcdba9c6033450ceee4d251da`. No source or project mutation is introduced, and the controller is not relabelled as a release member.

See `docs/provenance/CMD646-ATA-snow-source.md`.
