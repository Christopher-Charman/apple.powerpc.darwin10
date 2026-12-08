# sudo-46: PowerPC32 target and per-slice long-width configuration

Acceptance base: canonical `PowerPC` commit
`bf03eaded895b94e921e30f95308508ee4bb6317`, immediately after merged
PR #370.

Apple's pristine 10.6.8 `sudo-46` tree is
`1fe1d8854b9c767707d4a942c1c7a1ccb42388f5`. The package records upstream
sudo 1.7.0 with SHA-1 `77bb230148b305e8608a3e552f1747507a84a55c`.

The Snow Xcode project contains native `sudo` and `visudo` targets but no
project or target `ARCHS` / `VALID_ARCHS` setting. Its checked-in
`src/config.h` also contains `LONG_IS_QUAD 1`, a configure result stating
that `sizeof(long) == sizeof(long long)`.

## Historical PowerPC boundary

The repository's Darwin 9A581 build manifest records global
`RC_ARCHS = "ppc i386"` and `sudo = { ... version = 28; }` without a
sudo-specific architecture override. This is direct evidence for a Leopard
PPC32 sudo product; it is not evidence for PPC64.

The Snow working project therefore makes the reconstructed target explicit in
the single project Release configuration:

- `ARCHS = ppc;`
- `VALID_ARCHS = ppc;`

Both native targets inherit that project configuration; neither target adds a
different architecture setting. This is deliberately PPC32-only.

## Checked-in configuration ABI correction

The Xcode project directly references `src/config.h`; it does not invoke or
reference the checked-in `config.status` / `configure` path. That
`config.status` records an old `i386-apple-darwin10.0.0d5` configure host,
so its generated LP64 result cannot be treated as a universal per-slice
configuration.

On Darwin PPC32, `long` is 32-bit while `long long` is 64-bit. Leaving
`LONG_IS_QUAD` enabled selects sudo's shortcut in `snprintf.c` that casts
an `unsigned long long` to `unsigned long` before conversion. The ordinary
fallback implements the conversion with an `unsigned long long` parameter.

The working `config.h` therefore defines `LONG_IS_QUAD` only under
`__LP64__`. For the selected PPC32 target it remains undefined and the
64-bit-safe fallback is used. This does not add a PPC64 product claim; it
makes the checked-in width result slice-aware instead of LP64-hard-coded.

The exact two-file source delta is
`patches/sudo-46-ppc32-arch-config.patch`. The active component tree after
the correction is `cd866e7a022c37f084e0f041ffa8a0b1d44b4c11`.

## Acceptance boundary

The source-only regression pins the pristine and active tree/blob identities,
checks the exact patch, confirms project-level PPC32 inheritance, confirms
the direct Xcode `config.h` path and the `LONG_IS_QUAD` / `snprintf`
relationship, and pins the Leopard PPC32 predecessor evidence.

No compilation, privilege transition, sudoers parsing, PAM/authentication,
command execution or PowerPC runtime validation is performed on
powerpc-darwin.org.
