# AppleOnboardAudio-258.3.1: DACA and Texas-family PPC32 codec targets

## Incremental identity

This reconciliation starts from PowerPC commit `e57dc266a763ccd03468980ed7a19cf79b8e18bb`, active audio tree `396e0c65be580c4ca738b9cf1b6c638ebfd806b5`.

The resulting active tree is `a3b1bafb8c40897b55d000857b85aa0c88c8d8f5`. The immutable Leopard donor remains upstream commit `46f2f8a643cc36e1332feece6e39dd42a37302ab`, donor tree `88fd23eb2748bfbdd0899d62fc01358f627c56a7`.

All implementation source remains donor-identical. The incremental project delta adds `VALID_ARCHS = ppc` to four configurations each for AppleDACAAudio, AppleTexasAudio and AppleTexas2Audio.

## Accepted PPC32 targets

Each target contains one codec source file and PBX-depends on the already-accepted AudioI2SControl target. Their bundle metadata requires Apple02Audio, Apple02DBDMAAudio and AudioI2SControl. The legacy DBDMA and I2S-control layers are represented; Apple02Audio remains the runtime superclass/provider boundary.

All three inherit Apple02Audio and use PPCI2CInterface to open the I2C bus, select polling mode, write codec registers and close the bus. Active AppleI2C-400.0.3 retains those methods.

Texas and Texas2 dynamically subscribe for AppleDallasDriver publication; that PPC32 helper is already accepted. They also use KUNCUserNotificationDisplayNotice, which remains declared by Snow XNU's KUNCUserNotifications header.

DACA/Texas source paths use the accepted AudioI2SControl interface and the KeyLargo I2S power platform function; active AppleKeyLargo/K2 source retains `keyLargo_powerI2S`.

## Runtime boundary

Apple02Audio remains unaccepted. These codec targets are therefore accepted for PPC32 source/build-policy coverage only; no runtime loading claim is made until the superclass/provider target is reconciled.

## Acceptance boundary

No compilation, linking, KEXT loading, Apple02Audio attachment, codec I2C transaction, Dallas EEPROM access, I2S register access, user notification display, audio I/O, sleep/wake exercise or hardware validation is performed on PowerPC-Darwin.org.

Incremental delta: `patches/AppleOnboardAudio-258.3.1-daca-texas-ppc32.patch`.
Manifest: `patches/AppleOnboardAudio-258.3.1-daca-texas-ppc32.json`.
