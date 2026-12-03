# ipsec-93.15: correct racoon admin payload length on PPC32

## Source identity

Target: Apple's exact Snow Leopard `ipsec-93.15` source, tag commit `a2616cc0cebb03b04c3f937f59d5024107802314`, immutable 10.6.8 tree `edb006545d3867b27fbb4c3f02db7883343d992b`.

Before this correction the active `src/powerpc/ipsec-93.15` tree matched the immutable release tree exactly. The pristine `src/releases/10.6.8/` snapshot remains unchanged.

## Defect

Snow's racoon `ADMIN_LOGOUT_USER` handler computes its payload length as:

`com->ac_len - sizeof(com)`

Inside `admin_process()`, `com` is a `struct admin_com *`, so `sizeof(com)` is pointer width rather than admin-header width.

`struct admin_com` contains four consecutive 16-bit fields (`ac_len`, `ac_cmd`, `ac_errno`, `ac_proto`) and is therefore an 8-byte host-order wire header. The official `racoonctl` logout-user builder allocates `sizeof(*head) + LOGINLEN`, stores that full buffer size in `ac_len`, and always reserves `LOGINLEN` payload bytes.

On PPC32, pointer width is 4 bytes. With `LOGINLEN == 31`, the official client sends `8 + 31 = 39` bytes but the server computes `39 - 4 = 35`; the subsequent `len > LOGINLEN` guard rejects every logout-user request as malformed. On a 64-bit process the pointer happens to be 8 bytes, masking the bug.

The same pointer-width expression can also overstate the readable payload of shorter custom admin frames by four bytes on a 32-bit process.

## Correction

Subtract `sizeof(*com)` so the calculation follows the actual 8-byte admin header regardless of pointer width. This matches the rest of `admin.c`, where payload offsets and reply construction already use `sizeof(*com)`.

The corrected PPC32 calculation for the official frame is `39 - 8 = 31`, exactly the reserved login payload.

## Provenance

Apple's immediately preceding `ipsec-92.4` generation predates this Snow logout-user delta. The `ipsec-92.4...ipsec-93.15` source comparison shows the affected handler code as a Snow-era addition. No protocol layout, admin command value, login limit, or client builder is changed by this patch.

Exact delta: `patches/ipsec-93.15-ppc32-admin-payload.patch`.
Regression: `tests/test_ipsec_93_15_ppc32_admin_payload.py`.

## Verification boundary

The regression pins the pristine admin source blob, verifies the exact one-line working delta, models the 32-bit pointer-width failure, verifies the 8-byte header fields and official racoonctl frame construction, and confirms the fixed expression.

No compilation, linking, daemon execution, admin-socket traffic, VPN/IKE negotiation, packet processing or hardware validation is performed on PowerPC-Darwin.org.
