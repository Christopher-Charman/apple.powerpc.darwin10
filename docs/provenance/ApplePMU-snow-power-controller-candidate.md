# ApplePMU Snow power-controller reconstruction candidate

## Objective

Recover the later closed ApplePMU power-controller/lifecycle boundary as
reviewable Snow Leopard source without promoting ApplePMU into
`src/powerpc/` or claiming a build/runtime result.

This increment adapts the historical Apple `IOPMUPwrController` donor in
place. The Darwin-era superclass `IOPwrController` no longer exists in Snow,
so the candidate is reconstructed as an `IOService` that owns the PMU
environment-event and power-source lifecycle.

## Apple Snow/XNU authority

The controller uses published Apple Snow interfaces rather than retaining the
obsolete Darwin 1.0 power-controller API.

Snow XNU `IOPMDeprecated.h`, blob
`3bee01a3b0908c2183e67bbcd1cc1620dbfe1b99`, retains the PowerPC event and
feature masks used by the later PMU controller:

- `kClamshellClosedEventMask`
- `kACPlugEventMask`
- `kFrontPanelButtonEventMask`
- `kBatteryStatusEventMask`
- `kPMOpenLidPreventsSleepMask`
- `kPMClosedLidCausesSleepMask`
- `kPMEnvironEventsPolledMask`

Snow `RootDomain.h`, blob
`2de4d289c9158aee7413c797506661f25be5b2d0`, supplies
`IOPMrootDomain::receivePowerNotification`.

Snow `IOPMPowerSourceList` is pinned at:

- header `cb1c8ea37e387081e2a1b93c2707d91b3237cc0f`
- implementation `a933ebf767eea42c866e5c98967e8f28088dd663`

Snow's AppleSmartBattery source, blob
`2391947148b576904cf5bd076f92498184720788`, establishes the root-domain
AC-adapter notification semantics used here: connected adds
`kIOPMSetValue`; disconnected sends the bare
`kIOPMSetACAdaptorConnected` flag.

The platform expert remains the Apple authority for
`numBatteriesSupported()`, `hasPrivPMFeature()`, and the machine-specific
PowerPC feature set.

## Later closed behavior evidence

OpenDarwin/XPostFacto's later `OpenPMUPwrController` is pinned only as
behavioral evidence for the closed ApplePMU controller shape:

- `OpenPMUPwrController.cpp`:
  `ad3eba3197d8e6b6e1421b947dbd65c23f1b7115`
- `OpenPMUPwrController.h`:
  `e7e9a8eecaf63c667cf2714d024c89e8a343f0b4`

It corroborates use of `numBatteriesSupported()`, PMU environment
interrupts, `kPMUreadExtSwitches`, the PowerPC event masks and root-domain
notifications. It is not treated as Snow source authority.

## Power-source lifecycle

The candidate creates one reconstructed `IOPMUPowerSource` for each battery
reported by the platform expert, bounded to selectors 1 and 2 because those
are the selectors recovered from Apple's historical PMU protocol.

Snow's own AppleSmartBatteryManager provides the IOServices lifecycle
precedent: a power-source child is initialized, attached to its manager,
started, registered, and then published. The candidate follows that sequence
and tracks the children through Snow's `IOPMPowerSourceList`.

Each source is refreshed before environment decisions. A machine with no
installed battery source is not forced to emergency sleep merely because the
battery list is empty; the running machine is assumed to have another active
power source. Installed sources with neither external power nor remaining
capacity are treated as depleted.

## Environment-event behavior

On interrupt-driven machines the candidate registers for
`kPMUenvironmentInt` through the reconstructed ApplePMU multi-client
interface. The callback validates mask, client, buffer and length before using
the first environment byte.

The initial switch byte is read using Apple's `kPMUreadExtSwitches` command,
stored as the comparison baseline, and published as
`AppleExtSwitchBootState`.

Environment handling is bounded to published Apple semantics:

- clamshell close allows sleep and requests immediate sleep only when the
  platform advertises `kPMClosedLidCausesSleepMask`;
- clamshell open prevents sleep when the platform advertises
  `kPMOpenLidPreventsSleepMask`;
- front-panel button state requests immediate sleep;
- battery-status changes refresh the power sources and request sleep only if
  installed power sources are depleted;
- AC changes refresh the sources, then notify the Snow root domain using the
  same connected/disconnected bit pattern as AppleSmartBattery.

## Polled-environment boundary

Some Apple PowerPC platforms advertise
`kPMEnvironEventsPolledMask`. The existence of that feature is Apple source
authority, but the published Apple source does not establish the closed
ApplePMU polling interval/cadence.

The candidate therefore does **not** invent a timer. On those machines it
publishes `ApplePMUEnvironmentPollingRequired = true` and deliberately does
not register the interrupt-driven environment client. Polling remains an
explicit unresolved source boundary.

## Teardown

The controller deregisters its PMU environment client, stops and detaches its
power-source children, removes them from the Snow power-source list, and
releases the list. This keeps the non-active candidate lifecycle bounded
instead of relying on process lifetime.

## Acceptance boundary

`IOPMUPwrController` is still **not constructed by ApplePMU**. The source
remains under `historical/reconstructions/`, and the provider still lacks:

- provider-side construction/wiring of this controller;
- the ApplePMU environment polling cadence for platforms that require polling;
- the distinct scheduled-power-on/startup-timer wire mapping;
- an explicit non-active KEXT build target/personality;
- compile/link/runtime/hardware validation.

No active provider, KEXT load, battery event, lid event, AC transition, sleep
transition or PowerPC hardware result is claimed.
