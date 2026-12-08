# screen-19: accepted PowerPC source boundary

Apple's annotated `screen-19` tag object is
`b4f5bf651029b8bdc795edc407d6c49ebdc34875`, resolving to commit
`6f5ae52fa1edab6f0af6b9dd1df79f27121714ce`. The pristine Apple tree is
`2dd45599d05549e3080f44113074e4c3a64f57d0`.

Snow Leopard uses `screen-16` through 10.6.2 and `screen-19` from 10.6.3
through 10.6.8. Leopard uses `screen-12`.

The tracked PowerPC tree is intentionally not pristine: it is
`b26bebd0a577ca35cebc330116b95fe5cbea231c` and differs in exactly one
file, `screen.xcodeproj/project.pbxproj`. The accepted delta changes exactly
one setting:

```
ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";
→
ARCHS = ppc;
```

That correction already has an exact patch, manifest and source-only regression
under `screen-19-ppc-release-arch.*`. This review independently closes the
remaining source-compatibility boundary.

## Source review

No C/header source differs from Apple's 10.6.8 tree. Static inspection finds
no i386/x86_64/PowerPC CPU implementation selector in the Screen C/header
sources and no assembly implementation.

Apple's source already carries Darwin-specific integration:

- `screen.c` selects `_CS_DARWIN_USER_TEMP_DIR` under `__APPLE__`;
- the Xcode project defines `RUN_LOGIN`;
- `window.c` uses `/usr/bin/login` under `__APPLE__ && RUN_LOGIN` for
  Darwin's utmpx handling;
- `configure.in` probes the available PTY model, including SVR4
  `ptsname/grantpt/unlockpt` and `openpty`;
- `screen.plist` documents Apple's login/utmpx and Darwin per-user temporary
  directory modifications.

The source has no architecture-specific endian table. Telnet port conversion
uses `htons()`, and terminal/PTY state is handled through system
`termios`/ioctl interfaces.

Pinned pristine blobs:

- Xcode project: `d386d43897b3d76705aa70d7641a5f8fcc3fecfc`
- `screen/config.h`: `0b946d7649e7efaba274f60201aab3f32d69e51d`
- `screen/configure.in`: `34c9372d17fedebb34164da03e028861d87771a8`
- `screen/pty.c`: `502535252c152caaa763f7c8e9a524e25f578bde`
- `screen/screen.c`: `96a53eb318302877fd62b58bfdb7a92ec3b4534b`
- `screen/window.c`: `d09f684be9a539af1643413f021e561a6d8fc820`
- `screen/tty.c`: `688cf621b7009c1f8405d30a3a81dc2ae25f4480`

Pinned active Xcode project blob:
`5118c4b030d688b5de1d362070da131fa60154ce`.

Mutation: **existing accepted one-line Xcode architecture correction only**.
This review adds no new component source mutation. Static source/build-policy/
PTY/endian review only; no Screen compilation, linking, PTY creation, login
execution or runtime validation was performed.

No compilation is performed on PowerPC-Darwin.org.
