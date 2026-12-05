# libsecurity_cms-36064: explicit PowerPC32 native targets

Apple `libsecurity_cms-36064` is commit `841d95f533fdf480d352dae17ebb233a18e432e4`; predecessor `32521` is `c77fb73e6bcde2697e681f2baa773e005ad51730`. Pristine Snow tree: `51f9babd877883c1935ee7824155ec4ee27636a5`; project blob: `ebc6fe4f7b46ca11dab195d08822c99376a2811d`.

The framework and source-bearing static library each inherit architecture in Development, Deployment and Default. All six native configs now set `ARCHS = ppc` and `VALID_ARCHS = ppc`; PBXProject configs and every implementation/header/resource blob remain unchanged. The predecessor→Snow audit found no material architecture-sensitive source additions.

Resulting active tree: `10dc2157968fcde1fcc874ed56b33da94f175779`, based on `PowerPC` `36827b8d1811ca4d1be878a0865c85e710b015cb`.

No compilation, linking, CMS/SMIME operations or runtime validation is performed.
