# ApplePMU Snow power-source reconstruction candidate

## Objective

Recover the later closed ApplePMU battery-publication boundary as reviewable
Snow Leopard source without promoting ApplePMU into `src/powerpc/` or
claiming a build/runtime result.

This record began with the bounded PMU power-source reconstruction. The
reconstructed provider class is deliberately named `ApplePMUPowerSource` and
subclasses Snow's public `IOPMPowerSource`; using the closed component's
filename as the C++ class name would self-inherit from Snow's base class. The
separate later `IOPMUPwrController` boundary is now also reconstructed inside
the same non-active ApplePMU candidate and constructs these sources through
Snow's IOService battery-provider lifecycle.

## Apple implementation and protocol authority

Apple's historical APSL ApplePMU source defines `kPMUGetSOB == 0x6f` and
already queries battery indices 1 and 2 for legacy battery serialization.
Its response parsing establishes:

- response types 3 and 4 use byte current/max-capacity fields;
- response type 5 uses 16-bit big-endian current/max-capacity fields.

The reconstructed source keeps that command path and response family rather
than inventing a new battery protocol.

## Snow publication authority

Snow XNU's public `IOPMPowerSource` API is the publication contract. A
subclass initializes through `IOPMPowerSource::init()`, updates state with
the protected power-source setters, optionally publishes legacy battery
information, and calls `updateStatus()` to commit changed properties and
notify clients.

Snow's published `AppleSmartBattery` source independently demonstrates that
Apple battery drivers publish installed state, AC state, charging state,
capacity, time remaining, signed amperage and voltage through that interface,
then rebuild the legacy `IOBatteryInfo` view from the same properties.

Pinned Snow blobs:

- `IOPMPowerSource.h`: `ed6891819eb766ec46b9842ebc735723839a85b4`
- `IOPMPowerSource.cpp`: `e6a11fc07469d1596b08f763fe73c4aa5549c7c0`
- `AppleSmartBattery.cpp`: `2391947148b576904cf5bd076f92498184720788`

## Later closed-field interpretation

The closed later Apple provider source is unavailable. OpenDarwin/XPostFacto
is therefore pinned only as behavioral evidence for the later PMU battery
response interpretation:

- `OpenPMUPowerSource.cpp`:
  `e884673af6cb2f77763d9c2791374cddcc39ab94`
- `OpenPMUPowerSource.h`:
  `43edc37a7757d31040f68e200a34e706f0cf8508`

That evidence identifies battery response flag bits for charger presence and
battery installation and corroborates the signed current/capacity/voltage
layout. It is not treated as Snow source authority.

## Candidate behavior

`historical/reconstructions/ApplePMU-snow-adapter/IOPMUPowerSource.cpp`
now implements `ApplePMUPowerSource : public IOPMPowerSource` and:

- validates a non-zero battery index;
- sends `kPMUGetSOB` through the reconstructed Apple PMU transport;
- rejects truncated/unknown response formats;
- decodes formats 3, 4 and 5;
- makes signed-current conversion explicit for both byte and 16-bit formats;
- publishes battery-installed, external-power, charging, capacity, signed
  amperage and voltage state through Snow `IOPMPowerSource`;
- computes discharge time in **minutes**, matching Snow's public API rather
  than the older seconds-oriented helper;
- uses the corroborated ten-minute warning boundary and zero-capacity critical
  state;
- rebuilds legacy `IOBatteryInfo` from the Snow power-source properties;
- calls the Snow superclass `updateStatus()` notification path.

## Deliberate non-inferences

The corroborating response definition contains an `SMBusHighCharge` bit, but
no Apple source establishes that bit as Snow's
`ExternalChargeCapable` property. The candidate therefore does not publish
that mapping.

It also does not invent manufacturer/model/serial/cycle metadata. Battery
count/topology is now supplied by the reconstructed controller from Snow's
`IOPlatformExpert::numBatteriesSupported()`, bounded to the two selectors
present in Apple's published PMU battery path. OpenPMU remains bounded
behavioral evidence rather than Snow source authority.

## Acceptance boundary

The `ApplePMUPowerSource` class is now instantiated by the reconstructed
`IOPMUPwrController` inside `historical/reconstructions/`, and that
controller is itself wired as a provider-side ApplePMU child. The entire graph
remains non-active: it is not a build input and does not yet unblock the active
PMU ADB, PC Card, power-management or battery runtime paths.

No compilation, linking, KEXT loading, battery polling, charging-state
validation, power notification or PowerPC hardware result is claimed.
