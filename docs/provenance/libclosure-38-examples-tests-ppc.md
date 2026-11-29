# libclosure-38: restore PPC examples/tests

The untouched 10.6.8 `libclosure-38` tree still selected `ARCHS_STANDARD_32_BIT` in four generic validation configurations:

- ArraySortExample Debug and Release
- escapeTests/btest Debug and Release

The working source changes only those selectors to `ARCHS = ppc`. The pristine snapshot is preserved unchanged.

Upstream commit: `bbad697601d83d19ecc2a830103409d00c62cd06`; pristine release tree: `431a7849ba34cd6526c332fe3fe70d544a405dcb`.

These are example/test configurations, not a claim that every blocks/closure runtime path has been natively accepted on PowerPC. No compilation occurs on PowerPC-Darwin.org.
