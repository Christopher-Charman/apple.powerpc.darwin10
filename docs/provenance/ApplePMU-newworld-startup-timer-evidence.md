# ApplePMU NewWorld startup-timer evidence

## Status

This record closes the previously unresolved ApplePMU scheduled power-on wire
mapping for the isolated Snow Leopard PowerPC reconstruction. It is
source/provenance evidence only; it does not claim compilation, KEXT loading or
hardware validation.

## Apple NewWorld ROM evidence

The decisive implementation evidence is the later Power Management plugin
binary set retained by `elliotnunn/newworld-rom`.

Pinned repository state:

- repository: `elliotnunn/newworld-rom`
- commit: `65240a0d607c1904c2d319974e2ef05274c00f6b`
- tree: `c3566589a6ddac17f2ef36e3c1bbe806eeb1ed60`

Power Management plugin blobs:

| Plugin | Blob | Size | Startup dispatch |
| --- | --- | ---: | --- |
| `pef/ndrv/PowerMgrPlugin/pmu` | `b6b5ac5a708005e9e2df5c4e2d5465983f7d2497` | 21620 | absent |
| `pef/ndrv/PowerMgrPlugin/pmu-99` | `0456d357fd4330523037237ff4085bb2dec1854b` | 61440 | present |
| `pef/ndrv/PowerMgrPlugin/pmu-2000` | `2628d463b386908e6748938f1eaf5230c4c2324c` | 60656 | present |

The repository describes these binaries as inputs to its version 9.6.1
parcels-based NewWorld Mac OS ROM reconstruction.

## Dispatch identification

The PEF dispatch-table annotations were produced with:

- repository: `elliotnunn/tbxi-patches`
- commit: `96730fe65d79c631a1aaaa38e5b9d1817d28ad1d`
- `cfmtool.py` blob:
  `3aff5afd3e3856551cd0524c5a2c90211390b603`

That tool identifies the NewWorld Power Management plugin dispatch-table
indices as:

- `0x11 GetStartupTimer`
- `0x12 SetStartupTimer`
- `0x13 GetWakeTimer`
- `0x14 SetWakeTimer`

The labels are navigation evidence only. The wire contract below comes from
independent PowerPC instruction decoding of the pinned Apple plugin blobs.

## Recovered startup protocol

Both later Apple plugins implement the same protocol.

### via-pmu-99

- `GetStartupTimer`: code offset `0x32f0`
- `SetStartupTimer`: code offset `0x337c`
- `GetWakeTimer`: code offset `0x3458`
- `SetWakeTimer`: code offset `0x34d0`

### via-pmu-2000

- `GetStartupTimer`: code offset `0x3050`
- `SetStartupTimer`: code offset `0x30e0`
- `GetWakeTimer`: code offset `0x31c0`
- `SetWakeTimer`: code offset `0x3238`

The two startup implementations independently agree on PMU command **`0x8E`**:

- selector **`0x00`** followed by a four-byte absolute time programs the
  startup timer;
- selector **`0x01`** reads the startup timer;
- selector **`0x02`** disables the startup timer.

The four-byte time is the same big-endian 1904-epoch/PMU clock representation
used by the platform RTC path.

The same plugin binaries keep wake programming separate:

- `0x80` + four-byte absolute time sets wake;
- `0x88` reads wake;
- `0x82` disables wake.

Therefore scheduled startup must **not** be mapped onto the wake-timer opcodes.

## Version/capability boundary

The older `via-pmu` plugin exposes `GetWakeTimer` and `SetWakeTimer` but
has no startup-timer dispatch entries. The later `via-pmu-99` and
`via-pmu-2000` plugins add the startup operations.

That matches the existing Power Manager capability distinction between
`kPMHasWakeupTimerMask` and `kPMHasStartupTimerMask`.

## Snow mapping

Snow's scheduler writes `kIOPMSettingAutoPowerSecondsKey` as seconds relative
to the current time. Apple's published Snow AppleCuda implementation also
treats `AutoPowerPriv` as relative seconds: `setPowerOnTime()` reads the
current RTC and adds the supplied interval before programming the controller.

The Snow ApplePMU reconstruction therefore maps a non-zero relative interval to:

1. read the current PMU RTC;
2. reject 32-bit overflow;
3. add the relative seconds;
4. encode the resulting absolute time as four explicit big-endian bytes;
5. send PMU `0x8E` with selector `0x00` and those four bytes.

A zero interval sends PMU `0x8E` with selector `0x02`.

Selector `0x01` is recorded as protocol evidence but is not required by
Snow's normal scheduling callback.

## Authority boundary

The Apple NewWorld plugin binaries are implementation evidence for the wire
protocol. `cfmtool.py` only identifies dispatch-table function boundaries;
the independent instruction decode establishes the command/subcommand and
payload behavior.

Older Apple SuperMario Power Manager source independently establishes
`0x80/0x88/0x82` as wake-only commands, strengthening the separation between
wake and startup. That corroboration is pinned at:

- repository: `elliotnunn/supermario`
- commit: `9dd3c4bef84df2ea30f5ec2c5e97b043e8267b3f`
- `Internal/Asm/PowerPrivEqu.a` blob:
  `e6045e5fdb2d69b939a5115ba9d5b1f92ff106bf`
- `OS/PowerMgr/PowerMgr.a` blob:
  `22097317c9eaa8df0f8e54d8516221a9de73b0f0`

No non-Apple implementation is used as authority for the `0x8E` startup
mapping.

## Acceptance boundary

This closes the **source-level scheduled power-on protocol**. It does not
promote ApplePMU into `src/powerpc/`, make the isolated Xcode target a
canonical build input, or claim PowerPC compile/link/runtime/hardware success.
Those remain separate acceptance stages.
