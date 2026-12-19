# configd-293.8 desktop dependency closure

## Scope

This follow-on closes the source/dependency classification left open by the
earlier PPC32 desktop-target acceptance for `configd-293.8`. It does not
modify the active configd source tree.

The accepted component remains:

- active tree: `bd7319c67eb751a0c744d2761526664c04461c5f`;
- pristine 10.6.8 tree: `4464e775e1623031a5a749ec1c93a35b9907d32e`;
- only active-tree delta: `configd.xcodeproj/project.pbxproj`;
- accepted scope: the 23 desktop source-producing targets already constrained
  to PPC32 by the prior acceptance.

## AppleInternal xcconfig boundary

The project retains two AppleInternal configuration-file references:

- `AppleInternal/XcodeConfig/AspenSDK.xcconfig`;
- `/AppleInternal/Indigo/IndigoSDK.xcconfig`.

Neither is consumed by the accepted desktop Debug/Release configurations.
Every one of the 46 accepted desktop target configurations has no
`baseConfigurationReference`. Aspen and Indigo are attached to the separately
deferred embedded / embedded-simulator target configurations.

The missing AppleInternal xcconfig files are therefore **not** desktop PPC
source dependencies and do not block source acceptance. They remain outside the
accepted embedded scope.

## PPP controller dependency

The desktop `SystemConfiguration.framework` source consumes:

- `<ppp/ppp_msg.h>`;
- `<ppp/pppcontroller_types.h>`;
- `<ppp/pppcontroller.defs>`.

Those inputs are not private or missing. They are present in the exact active
Snow baseline component `src/powerpc/ppp-412.5/Controller/`. Configd imports
the PPP MIG definition and generates its local `pppcontroller.h` client
interface from the same contract.

This closes the previously deferred external PPP-header/MIG source edge without
copying or editing either component.

## Desktop framework and library dependency classification

The accepted desktop targets link the following finite external set.

### Source represented in the active tree

- `CoreFoundation.framework` -> `src/powerpc/CF-550.43`;
- `IOKit.framework` -> `src/powerpc/IOKitUser-514.16.50`;
- `Security.framework` -> `src/powerpc/Security-55002`;
- `libedit.dylib` -> `src/powerpc/libedit-13`;
- `libbsm.dylib` -> `src/powerpc/OpenBSM-21`;
- the dynamically loaded `AppleTalk.framework` used by `ATconfig.bundle`
  -> `src/powerpc/AppleTalk-95`, whose Apple Project Builder makefile declares
  `PROJECT_TYPE = Framework`.

The project-built `SystemConfiguration.framework` plus the `IPMonitor`, `InterfaceNamer`, `KernelEventMonitor`, `LinkConfiguration`, `NetworkIdentification` and `PreferencesMonitor` static-library targets are internal dependencies of the same configd source tree, not external source gaps.

### Snow SDK / system interface boundary

- `ApplicationServices.framework`, consumed by `SCMonitor`, is a Snow system
  framework interface and is not represented by one source-complete Apple OSS
  project in this repository;
- several accepted targets use
  `$(SYSTEM_LIBRARY_DIR)/Frameworks/System.framework/PrivateHeaders`;
- libc/libSystem-level interfaces such as dispatch, notify, DNS/resolver, Mach
  and BSD networking are supplied through the Snow SDK/system build
  environment.

These are compile/link toolchain interfaces, not absent configd implementation
source. Their compatibility is therefore tested by the native Darwin 10
PowerPC gate rather than filled by invented replacement source.

## Native qualification boundary

`tools/native-configd-293.8-ppc-build.sh` builds every one of the 23 accepted
desktop targets in Release configuration with:

- Darwin 10 host;
- PowerPC host;
- `SDKROOT=macosx10.6`;
- `MACOSX_DEPLOYMENT_TARGET=10.6`;
- `ARCHS=ppc`;
- `VALID_ARCHS=ppc`.

The gate attempts the complete desktop target set before reporting failure,
records per-target logs and an aggregate summary, and inspects representative
framework/tool/plugin Mach-O products for thin PPC architecture.

It does not build the deferred embedded targets, install products, modify the
running system, load kernel extensions, alter networking, or exercise
SystemConfiguration runtime behavior.

## Acceptance boundary

Accepted here:

- source closure of configd's PPP controller headers/MIG dependency against
  active Snow `ppp-412.5`;
- source classification of the desktop linked framework/library set;
- proof that Aspen/Indigo AppleInternal xcconfigs are outside accepted desktop
  configurations;
- explicit classification of remaining private/system headers and
  ApplicationServices as Snow SDK compile/link interfaces;
- a native PPC32 compile/link gate for the complete accepted desktop target set.

Not claimed:

- native compilation/linking has run;
- the Snow SDK/private headers are source-reconstructed;
- embedded/embedded-simulator configd targets are accepted;
- SystemConfiguration/configd runtime behavior is validated;
- network configuration, PPP sessions, AppleTalk, preferences or security state
  are exercised.

No runtime or hardware action is performed on PowerPC-Darwin.org.
