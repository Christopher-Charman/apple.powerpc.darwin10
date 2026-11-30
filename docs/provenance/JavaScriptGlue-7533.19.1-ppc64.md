# JavaScriptGlue-7533.19.1: complete the PPC/PPC64 10.6 slice

Target: Apple's exact `JavaScriptGlue-7533.19.1` source in the 10.6.8 release inventory, upstream tag commit `f90d9bbd34f4a880ac12eae830edd1be2a6e5872`, pristine source tree `377a8446cee07031cf4b72b032392530a9b0fdbd`.

The earlier restoration added PPC32 to the 10.6 architecture expression. That patch remains retained as historical provenance; this note and `patches/JavaScriptGlue-7533.19.1-ppc-ppc64-arch.patch` describe the current cumulative pristine-to-working state.

## PPC64 evidence

Snow Leopard's shared `Base.xcconfig` already declares:

```
VALID_ARCHS = i386 ppc x86_64 ppc64;
```

The framework's source units contain no architecture-specific `__ppc__`, `__ppc64__`, i386 or x86_64 implementation branches and the reviewed C++ glue does not encode pointers through 32-bit scalar types.

The JavaScriptGlue framework directly links `JavaScriptCore.framework`. The current accepted JavaScriptCore 10.6 source target now selects:

```
ARCHS_macosx_1060 = ppc ppc64 $(ARCHS_STANDARD_32_64_BIT);
```

so the direct private dependency no longer forces a PPC32-only JavaScriptGlue slice.

## Restoration

The 10.6 architecture expression is now:

```
ARCHS_1060 = ppc ppc64 $(ARCHS_STANDARD_32_64_BIT);
```

The 10.4, 10.5 and 10.7 selectors are unchanged. The pristine 10.6.8 source remains untouched.

Exact cumulative delta: `patches/JavaScriptGlue-7533.19.1-ppc-ppc64-arch.patch`. Machine-readable provenance: `patches/JavaScriptGlue-7533.19.1-ppc64.json`.

The existing `tests/test_javascriptglue_ppc_arch.py` is updated to validate the final pristine-to-working line, the PPC64 valid-architecture contract and the accepted JavaScriptCore PPC64 dependency.

No compilation, framework linking, JavaScript execution, or hardware validation is performed on PowerPC-Darwin.org.
