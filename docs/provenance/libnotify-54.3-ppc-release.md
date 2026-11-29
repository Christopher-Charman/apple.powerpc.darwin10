# Libnotify-54.3 PowerPC Release architecture

The 10.6.8 Libnotify Release configuration selects `ARCHS_STANDARD_32_64_BIT`, an Intel-only standard macro in Xcode 3.2. The tracked working-source patch selects `ARCHS = ppc` for the Release target. The official source snapshot is preserved unchanged. The notification API's compatibility and its dependencies must be verified separately; no compilation on PowerPC-Darwin.org.

## Superseded current target

This note records the first conservative PPC32-only restoration. The completed 64-bit source/dependency review now restores the static library as `ppc ppc64`; see `docs/provenance/libnotify-54.3-ppc64-release.md`. The original patch remains historical provenance rather than the current canonical architecture delta.
