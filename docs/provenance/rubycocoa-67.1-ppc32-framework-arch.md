# RubyCocoa-67.1: select PPC32 for the Darwin 10 framework target

## Source pins and comparison

- Apple's official [RubyCocoa-67.1](https://github.com/apple-oss-distributions/RubyCocoa/tree/RubyCocoa-67.1) tag resolves to commit `c93e9fb14d84e1eb7b9298d95e3aa0819e882f31`, root tree `2b29a0889fd7275819636158d516f3ea834be66a`, and `RubyCocoa/` subtree `b99d75f3cc4ed630e9937bedb58cd86c12027f57`. Both the pristine `src/releases/10.6.8/RubyCocoa-67.1/RubyCocoa/` and initial working subtree have that same Git tree ID. The original framework `project.pbxproj` is blob `6649ffcd741ef6e8c3884a73d685176d0d6d66d0`.
- The PPC-era [RubyCocoa-57.2](https://github.com/apple-oss-distributions/RubyCocoa/tree/RubyCocoa-57.2) predecessor resolves to commit `e88863b5fdad9050ca23a362d02f10f4ed28a047`, root tree `3fa4796c08177cb84c0bda11ae5688504a861e0b`, and `RubyCocoa/` subtree `a9fa2402c9e0c6c9ea605712bbd7f713e5040a1c`. Its framework target likewise leaves `ARCHS` and `VALID_ARCHS` implicit. PPC support is present in the source and its configuration code; this is an explicit architecture selection for the Darwin 10 restoration, not a rollback of RubyCocoa implementation changes.

## Correction

The 10.6.8 recipe invokes `install.rb config --build-universal=false`, then `install.rb setup`. Its framework is an Xcode target with Development, Deployment and Default configurations, none of which selects PowerPC. On a Darwin 10 build host, inherited Xcode architecture defaults do not establish that the framework is built for PPC. The active source now sets `ARCHS = ppc` and `VALID_ARCHS = ppc` on those three target configurations. The exact six-line delta is `patches/RubyCocoa-67.1-ppc32-framework-arch.patch`.

This change is intentionally PPC32. The 10.6 recipe is not a universal build, and the source's 10.6 universal branch does not itself request PPC64. PPC64 Ruby/framework ABI and the native extension remain separate integration questions. The official release snapshot, bundled archive, RubyCocoa implementation and existing Apple packaging patches are unchanged.

## Source-only verification

`python3 -m unittest discover -s tests -p 'test_rubycocoa_ppc32_framework_arch.py' -v` checks the original Apple blob, the exact source delta and patch, all three framework target configurations, and the non-universal recipe. Dedicated CI executes only this Python source test. No compile, link, build tool, native extension, image or hardware test was run.
