# gpt-7 PowerPC tool target

## Source and lineage

The working `src/powerpc/gpt-7/` tree initially matches the immutable
`src/releases/10.6.8/gpt-7/` tree byte for byte. That release tree is Apple’s
[gpt-7 tag](https://github.com/apple-oss-distributions/gpt/tree/gpt-7), commit
`ab3fe307a377e23d56a9ca3365ef8a10aa821e2b`, tree
`859d1df85a64c6dde9c6ad4b64af130c4c0f6fea`. The 10.5.8 release
manifest also names `gpt-7`; the earlier PPC-era
[gpt-5 tag](https://github.com/apple-oss-distributions/gpt/tree/gpt-5), commit
`a1f4f6548e6765e4dab7413c78b985c485839281`, is a historical comparison,
not a substituted implementation. Both Apple project generations leave target
architecture implicit. Apple’s copyright and BSD license notices remain intact.

## PowerPC correction

The Snow Leopard `gpt` tool's Development, Deployment and Default target
configurations have no architecture selection. Explicitly set `ARCHS = ppc`
and `VALID_ARCHS = ppc` in each target configuration so the tracked working
source selects a PPC32 command-line executable for G4 and G5 Darwin 10.6.8.
This is a target policy correction only; GPT parsing, disk writes and Apple’s
release snapshot are unchanged. PPC64 execution, disk behavior and hardware
boot behavior are not inferred from this source-only change.

Exact upstream-to-working delta:
`patches/gpt-7-ppc32-target.patch`.

## Source-only verification

`tests/test_gpt7_ppc32_target.py` verifies the pristine Apple project blob,
all three exact target edits and the byte-exact review patch. The source-graph
workflow runs this test. No compilation, linking, build tools or runtime tests
were used.
