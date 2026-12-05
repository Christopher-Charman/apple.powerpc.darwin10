# libsecurity_cdsa_utils-36064: explicit PowerPC32 native targets

Apple tag `libsecurity_cdsa_utils-36064` is commit `1f0bd3522b01fb8eed0fba11156eb551ef01ca77`; predecessor `32586` is `5cb64ec76779dcfef89b5ad7289af84403680c41`. The pristine Snow tree is `9d02fdcd38794737a8e77391a871cae3b0ab2cfc`; project blob `c4654ec6527a8573d70c4ead02746d35e7b1b412`.

The framework and source-bearing static library each inherit architecture in Development, Deployment and Default. All six native configurations now set `ARCHS = ppc` and `VALID_ARCHS = ppc`; the three PBXProject configs remain unchanged. Every implementation/header/resource blob is unchanged.

The predecessor→Snow audit found no material architecture-sensitive source addition; the only broad-filter hit was structure-local zero-initialization.

Resulting active tree: `fea237d6db90a3ed6bc2c62a2f250435dbf6ab29`, based on `PowerPC` `f9c03aca3a6c6e4a429455c92d8a5df0658ca8ff`.

No compilation or runtime validation is performed.
