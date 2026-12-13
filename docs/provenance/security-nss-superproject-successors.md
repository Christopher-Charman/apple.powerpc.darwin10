# SecurityNss superproject links: 10.6.8 release-successor closure

## Scope

The archived Darwin 10.6.8 superproject contains three historical security project names that are not separate members of the 326-project 10.6.8 release manifest:

- `SecurityNssAsn1` at `a76a5c9b12ceb7f89b14e0c402619f3f6a337a67` (`SecurityNssAsn1-11`);
- `SecurityNssPkcs12` at `3725d4db874f94eaf38d49013e3791f3c6fe265f` (`SecurityNssPkcs12-6`);
- `SecurityNssSmime` at `6db8f04ac249d6fd042a5d6c59c98f98bc1f667d` (`SecurityNssSmime-10`).

They are retained as source-lineage pins, but the official Snow Leopard 10.6.8 release manifest selects the later project identities `libsecurity_asn1-36064`, `libsecurity_pkcs12-40627`, and `libsecurity_smime-36873`. Those three release projects already exist in the canonical working tree and already have explicit PPC32 source/build-policy acceptance records.

## Successor evidence

### SecurityNssAsn1 → libsecurity_asn1

The old `SecurityNssAsn1-11` NSPR CPU configuration survives byte-identically in the Snow `libsecurity_asn1-36064` lineage. The active Snow header declares big-endian data, four-byte `long`/word widths and four-byte pointer alignment. The existing Snow acceptance therefore deliberately constrains the native targets to PPC32 rather than inventing PPC64 compatibility.

### SecurityNssPkcs12 → libsecurity_pkcs12

The Snow `libsecurity_pkcs12-40627` Xcode project still names its remote header target `SecurityNssPkcs12 Headers`. Apple continued evolving the implementation, so the old tree is not byte-identical to the Snow tree; the retained target identity is lineage evidence, while the 10.6.8 release manifest supplies the authoritative current generation.

### SecurityNssSmime → libsecurity_smime

The Snow `libsecurity_smime-36873` project still emits the static product `libSecurityNssSmime.a`. Again, the implementation evolved between generations; the official 10.6.8 release project, not the older superproject snapshot, is the active source generation.

## Resolution rule

These three superproject links are classified as **covered by 10.6.8 release successors**. They must not be copied into `src/powerpc/` as duplicate active components solely because their historical names differ from the release-manifest projects. If a future dependency analysis identifies a Snow build consumer that requires an old-generation-only interface not present in the release successor, that is a new explicit dependency case and must be proved separately.

This resolution preserves the project objective: reconstruct the official Snow Leopard base system rather than accumulating every historical source generation or substituting image/MacPorts compatibility work.

## Validation boundary

This is source-graph lineage closure. No new binary target is introduced and no compilation, linking, installation or runtime behavior is claimed. Existing PPC32 acceptance records for the three Snow successor projects remain authoritative for their active source state.
