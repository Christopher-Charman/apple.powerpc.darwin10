# libarchive-14: select the Snow Leopard PowerPC32 Release target

## Source identity

Apple's Snow Leopard `libarchive-14` tag is commit `ff001a039731c49de943a06fc8e212451caf83e1`, immutable release/working baseline tree `8cfc3a973849531cd55cf551d110bc74bbde386b`. The pristine Xcode project blob is `4a45cfd114d32dc0108cfdc45c9a5a83fe13a540`.

Before this correction `src/powerpc/libarchive-14` matched the immutable 10.6.8 release tree exactly.

## Target-policy gap

`libarchive-14` replaced the earlier configure/ReleaseControl packaging with a new Xcode project containing a single project Release configuration and runtime targets for `libarchive`, `bsdtar`, and `cpio`.

The new Xcode project does not set `ARCHS` or `VALID_ARCHS` at project level or in any of those three native target Release configurations. That leaves the tracked PowerPC working tree dependent on the host/Xcode default instead of explicitly selecting the PPC32 output required by this reconstruction.

## Correction

The sole project Release configuration now sets:

- `ARCHS = ppc`;
- `VALID_ARCHS = ppc`.

All native runtime targets inherit that configuration because none overrides either setting. No C source, product name, installation path, dependency or archive behavior is changed.

The resulting active tree is `2fe442078f13744e995920ed79ca83f84873cf8c`.

Exact delta: `patches/libarchive-14-ppc32-target.patch`.
Regression: `tests/test_libarchive_14_ppc32_target.py`.

## Verification boundary

The source regression pins Apple's immutable release tree/project blob, checks the exact two-line delta, verifies the single project Release configuration selects/validates PPC, and proves the `libarchive`, `tar` and `cpio` native target configurations contain no architecture override.

No compilation, linking, archive creation/extraction, tar/cpio execution or filesystem validation is performed on PowerPC-Darwin.org.
