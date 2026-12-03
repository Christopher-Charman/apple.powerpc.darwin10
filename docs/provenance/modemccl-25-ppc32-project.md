# modemccl-25: restore the PowerPC32 project architecture

## Source identity

Apple's Snow Leopard `modemccl-25` tag is commit `ce910bd55972007a07a48c4724eb9503908344f3`. The immutable 10.6.8 release/baseline tree is `f4235867227329590f33fa91a9024ddb7623edb6`; its Xcode project blob is `ad407f4f9539bcdaa89a211cb10dd241a2becc04`.

The immediately preceding Apple release is `modemccl-24`, commit `12527215082735845ccf7baeed5ff8eb1216c859`.

## Snow target-policy regression

The `24 -> 25` source delta is architecture-neutral: `CCLEngine.c` changes SIGHUP handling during disconnect and `cclparser.h` changes comments. The material build change is in `modemccl.xcodeproj/project.pbxproj`: Snow adds an explicit project-level architecture list to Development, Deployment and Default containing only `i386` and `x86_64`.

The preceding PPC-era project had no architecture override. Because the new setting is at PBXProject configuration level, it is inherited by the `CCLEngine` native target and the `ccl` static-library target, neither of which supplies its own `ARCHS` override. This removes the PowerPC slice from otherwise architecture-neutral source.

`CCLEngine` installs under `/System/Library/Extensions/PPPSerial.ppp/Contents/PlugIns`; the active `ppp-412.5` project does not impose an Intel-only architecture override on that host path.

## Correction

Development, Deployment and Default retain Apple's Intel slices and add `ppc` to their project-level `ARCHS` arrays:

- `i386`;
- `x86_64`;
- `ppc`.

No `ppc64` slice is claimed by this correction. No C/Objective-C source, target dependency, install path, product name, GC policy, Rez setting or framework linkage changes.

The resulting active tree is `d75fdcb7ac02acee30a78c3fd7092912cb69f1b3`.

Exact delta: `patches/modemccl-25-ppc32-project.patch`.
Regression: `tests/test_modemccl_25_ppc32_project.py`.

## Verification boundary

The static regression pins the immutable release tree/project blob, proves the release contains exactly the three Snow-added Intel-only project architecture arrays, verifies the working source adds exactly one `ppc` entry to each, and verifies the CCLEngine/libccl target configurations do not override the project architecture.

No compilation, linking, PPPSerial loading, modem-script execution, serial I/O, PPP negotiation or hardware validation is performed on PowerPC-Darwin.org.
