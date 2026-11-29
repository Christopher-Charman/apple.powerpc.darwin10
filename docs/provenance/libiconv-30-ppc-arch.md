# libiconv-30: restore PowerPC release architecture

Target: Apple's exact `libiconv-30` source included in the repository's 10.6.8 release snapshot, upstream tag commit `1ba549ed0e68e7dd0eb741ae5084a26eacf7eafc`, source tree `c472d4048e963885829046356260b0fabdbec717`. Before this change the tracked PowerPC working tree and pristine release snapshot had the same tree identity.

The Snow Leopard Xcode project uses `BSD.xcconfig` as its project Release base configuration. That file selects `ARCHS_STANDARD_32_64_BIT`, which is an Intel-only standard selector in Xcode 3.2 and therefore excludes PPC before target-specific source can be considered. The project Release configuration does not override `ARCHS`.

Correction: select `ARCHS = ppc` in the working `BSD.xcconfig`. No libiconv implementation files or pristine files under `src/releases/10.6.8/libiconv-30/` are changed. Exact delta: `patches/libiconv-30-ppc-arch.patch`; manifest: `patches/libiconv-30-ppc-arch.json`.

`tests/test_libiconv_ppc_arch.py` verifies the exact release-to-working delta, patch bytes, source pins and that the Xcode project still consumes the corrected shared configuration. This is source-only restoration; no compilation, linking, installation or hardware validation is performed on PowerPC-Darwin.org. Endianness, ABI and generated-config behavior remain separate validation work.
