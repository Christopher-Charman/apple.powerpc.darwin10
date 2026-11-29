# PowerManagement-211.14: restore PPC SimonSays architectures

The `SimonSays/PMSimonSays` generic validation project was still byte-identical to the 10.6.8 snapshot and selected `ARCHS_STANDARD_32_BIT` in Debug and Release.

This patch selects `ARCHS = ppc` in those two configurations. It intentionally does **not** change the separate `AppleSmartBatteryManager` target, whose `VALID_ARCHS = i386` reflects Intel-specific hardware scope.

Upstream `PowerManagement-211.14` commit: `79f149793c566fbacc205fca3b74a6f55980bc0f`; pristine release tree: `e1c94ddbaaad0a053bb6b290d1bcf9da927f97b7`.

No compilation or power-management runtime testing is performed on PowerPC-Darwin.org.
