# pam_modules-76: reviewed unchanged PowerPC Snow source

Apple's annotated `pam_modules-76` tag object is
`77246448eee97cb582ef174254f5f3651a2a625d` and resolves to commit
`c7964a37aa00e9a785f180312e4ff959c5f327dd`.

Every Snow Leopard manifest from 10.6 through 10.6.8 uses
`pam_modules-76`. The pristine and active trees are identical at
`38ffb8f6fe2216e4f0f2f93a0a5d4dcb8932ca71`.

## Explicit multi-architecture module build

The top-level `GNUmakefile`
(blob `27f858e1920d53833d54bfddbac9d252cb92cf78`) enumerates the 13
shipping PAM subprojects:

`pam_uwtmp`, `pam_serialnumber`, `pam_launchd`, `pam_sacl`,
`pam_nologin`, `pam_rootok`, `pam_env`, `pam_group`, `pam_krb5`,
`pam_opendirectory`, `pam_mount`, and `pam_self` plus the project
recurse path.

Each shipping module GNUmakefile includes the shared
`../PAMModule.defs`. That file
(blob `6fbd5f065832331d4fab005102db8711c0f160c1`) explicitly appends
`$(foreach arch,$(RC_ARCHS),-arch $(arch))` to both compile flags and
link libraries.

There is no `VALID_ARCHS` narrowing and no Intel-only source selector in
the shipping module tree. Module-specific makefiles add frameworks or include
paths, but retain the shared RC_ARCHS flags.

## Acceptance

Mutation: **none**. The exact Snow source is accepted as the PowerPC working
source. This is static source/build-policy review only. It does not claim
successful compilation, PAM loading, authentication, directory/Kerberos
interaction, or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
