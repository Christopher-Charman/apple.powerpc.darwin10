# llvmCore-2120: reviewed unchanged PowerPC source

## Source identity

Apple's annotated `llvmCore-2120` tag object is
`4b09142b90fe8c923c0bccbf9983399dc4154f96` and resolves to commit
`e8fc70185bfaa552fe0174726a98ae1f95232f21`. The exact 10.6.8 release
snapshot and the active PowerPC copy are the same Git tree:

```
src/releases/10.6.8/llvmCore-2120  5518b8dbe1bb7b1582cc478b6b576577dfa0e950
src/powerpc/llvmCore-2120           5518b8dbe1bb7b1582cc478b6b576577dfa0e950
```

Key reviewed blobs match the Apple public tag exactly:

- `GNUmakefile`: `6e5131254cb0ee999c6797d91f83d19122ebe177`
- `autoconf/configure.ac`: `9847b44a1834033dc1ad8b3c001e034cc5072f87`
- `lib/Target/PowerPC/Makefile`: `db688970e9e7169fc02b62ac92efde7789c743c2`
- `lib/CodeGen/SelectionDAG/LegalizeVectorTypes.cpp`: `6174edb8b212fc6b9c26e02d3569551aa8f45f49`
- `lib/Transforms/Scalar/InstructionCombining.cpp`: `43b8b27cbc69130c46fab9e6f977c825f531a35b`

## PowerPC build path

The Apple wrapper is not Intel-only. `GNUmakefile` sets
`RC_ARCHS := ppc i386`, derives `HOSTS` and `TARGETS` from that list,
and invokes `build_llvm` with the same architecture set. It also documents
`TARGETS=ppc` as a supported single-target build selection.

LLVM configure identifies `powerpc*` triples as `PowerPC`. Host-only
target selection maps PowerPC to `TARGETS_TO_BUILD="PowerPC"`; explicit
target selection accepts `powerpc`; and the PowerPC host enables the JIT
path. The backend makefile names `LLVMPowerPCCodeGen` and `TARGET = PPC`.
The source tree also carries Darwin PowerPC codegen tests including
`powerpc-apple-darwin10` coverage.

## 2118 to 2120 delta

The predecessor `llvmCore-2118` resolves to
`46d522508823ce24bf5c24be01c8668a7d8021e7`. The 2120 tag is one commit
ahead. The upstream changed-file set is:

- `lib/CodeGen/SelectionDAG/LegalizeTypes.h`
- `lib/CodeGen/SelectionDAG/LegalizeVectorTypes.cpp`
- `lib/Target/X86/X86ISelLowering.cpp`
- `lib/Transforms/Scalar/InstructionCombining.cpp`
- `test/CodeGen/X86/scalar-extract.ll`
- `test/CodeGen/X86/widen_load-0.ll`
- `test/CodeGen/X86/widen_load-1.ll`
- `test/Transforms/InstCombine/vec_extract_elt2.ll`

The delta updates generic type/vector legalization and instruction combining,
plus X86-specific lowering/tests. It does not alter the PowerPC backend,
PowerPC target registration, Apple `RC_ARCHS` selection, or the Darwin
PowerPC target mapping. The generic update is therefore retained as the
canonical Snow source rather than reverted merely because it postdates 2118.

## Acceptance

Mutation: **none**. The exact Snow source is accepted as the PowerPC working
source for this component. This is static source/build-policy reconciliation
only. It does not claim successful compilation, linking, LLVM tool execution,
JIT execution, generated-code inspection, ABI validation or runtime
execution.

No compilation or linking is performed on PowerPC-Darwin.org.
