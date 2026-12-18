# libauto-141.2: exact late-Snow Objective-C GC dependency source

## Exact Snow source recovery

The active dependency is now based on Apple's exact archived `libauto-141.2` source rather than the earlier `libauto-141` fallback.

The original Apple tarball was recovered from:

`https://web.archive.org/web/20111229172738if_/http://opensource.apple.com/tarballs/libauto/libauto-141.2.tar.gz`

Its SHA-256 is `8b2be345f1959fb79bacca16a7907d53eaa2bdb9ff0563bf9bbdcdc16ef067fb`. The archive contains 115 files. When imported with its original executable modes, the pristine source has Git tree `67b88e8ab6dbdf598a68347e6c7d43d46f1aa3f8`.

The immutable copy is `historical/donors/libauto-141.2/`. The editable working copy is `src/powerpc/libauto-141.2/`.

## Why 141.2 supersedes the interim 141 active tree

The repository still retains Apple OSS `libauto-141` at `src/releases/10.6/libauto-141/`, tree `af6613690cde12aba7da82927ba2c694045f5339`, as a historical 10.6 snapshot.

PR #458 temporarily promoted that same-era tree because it was the best verified source available at the time. Subsequent archive recovery established that later Snow releases used `libauto-141.2`. The exact 141.2 archive differs materially from 141: 59 entries differ/add/remove in a direct tree comparison, including source and test changes.

Accordingly, the former active `src/powerpc/libauto-141/` tree is removed rather than retained as a competing implementation. The historical 141 release snapshot remains immutable evidence.

## PPC32 LibSystem restoration on exact 141.2

The exact 141.2 Xcode project reproduces the same build-policy defect seen in 141. Its `LibSystem` aggregate depends on the compatibility shim dylib and the new `libauto.a` static target, while `libauto.a` Debug and Release `ARCHS` list only `x86_64` and `i386`.

The source still contains explicit PPC32/PPC64 implementation paths. The independently pinned Apple `autozone-77.1` predecessor also demonstrates PowerPC project policy, including `ppc` and `ppc64` in Deployment.

The active 141.2 tree therefore changes only `auto.xcodeproj/project.pbxproj`: `ppc` is appended to the two `libauto.a` architecture lists. The resulting active tree is `67e0ce4271b18296433a1488267d64e9478aad5f`.

PPC64 is intentionally not restored here. It remains a separate architecture review.

## Reproducibility

The correction is recorded at `patches/libauto-141.2-libsystem-ppc32.patch` and is replay-checked against the exact immutable 141.2 donor.

Machine-readable provenance is in `patches/libauto-141.2-libsystem-ppc32.json`.

Native qualification is prepared by `tools/native-libauto-141.2-ppc-build.sh`, which builds the Snow `LibSystem` aggregate for thin PPC and inspects `libauto.a` plus the compatibility `libauto.dylib`.

## Acceptance boundary

This establishes exact-source identity and PPC32 source/build-policy closure. It does not claim native compilation, linking into LibSystem, Objective-C GC runtime behavior, or hardware/runtime validation.


## Follow-on PPC64 closure — 18 December 2026

The PPC32 statements above are retained as the acceptance-point record for the
first exact-141.2 PowerPC increment. The separate PPC64 architecture review is
now complete at source/build-policy level.

The 141.2 source has explicit `__ppc64__` arena geometry, PowerPC64
thread-state capture, `cntlzd`, 64-bit `ldarx`/`stdcx.` atomics and
PowerPC64 stack-frame access. Apple's pinned `autozone-77.1` predecessor also
ships `ppc64` in its Deployment architecture list. The Snow compatibility
shim inherits PBXProject architectures, so PPC64 is restored not only on
`libauto.a` Debug/Release but also on PBXProject Debug/Release.

The cumulative working tree is
`75246298197b90146f0e93db3bcc01c71b6f0e5d`; the only donor delta remains
`auto.xcodeproj/project.pbxproj`. The cumulative donor patch is
`patches/libauto-141.2-libsystem-ppc64.patch`, the machine-readable record is
`patches/libauto-141.2-libsystem-ppc64.json`, and the separate native gate is
`tools/native-libauto-141.2-ppc64-build.sh`.

This follow-on does not make a native compile/link, LibSystem integration,
Objective-C GC runtime, application-compatibility or G5 hardware claim.
