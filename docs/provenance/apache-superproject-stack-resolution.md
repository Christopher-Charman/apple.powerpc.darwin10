# Historical Apache superproject pins: Snow 10.6.8 stack closure

## Release transition

The archived Darwin 10.6.8 superproject retains seven older Apache-era project links. They are historical source lineage, not seven missing Snow components.

Apple's release manifests make the transition explicit. Mac OS X 10.5.8 still selected `apache1`, `apache_mod_perl1`, `apache_mod_php4` and a separately packaged `apache_mod_ssl` alongside the newer Apache stack. The 10.6 release removes those legacy projects. Snow 10.6.8 selects:

- `apache-747.3` (Apache httpd 2.2.17 packaging);
- `apache_mod_bonjour-12`;
- `apache_mod_perl-104` (mod_perl 2.0.4);
- `apache_mod_php-53.4` (PHP 5.3.4);
- the already tracked FastCGI/HFS modules.

The older `apache2-19`, `apache_mod_dav-10` and `apache_mod_rendezvous_apple-8` generations had already disappeared as separate release members before Leopard 10.5.8.

## Integrated functionality

Snow's `apache-747.3` source contains Apache's in-tree DAV implementation at `httpd/modules/dav/` and SSL implementation at `httpd/modules/ssl/`; separate `apache_mod_dav` and `apache_mod_ssl` source projects are therefore not required as duplicate active components.

The Bonjour module is a direct functional continuation of the older Rendezvous module. Both implement the same `RegisterDefaultSite`, `RegisterUserSite`, and `RegisterResource` configuration surface; the Snow source is updated for Bonjour/DNS-SD and Apache 2.2.

The Perl and PHP transitions are generation replacements rather than byte-identical renames: Snow uses mod_perl 2.0.4 and PHP 5.3.4, not the old Apache-1/mod_perl1 and PHP4 packages.

## Resolution

The seven stale links are accounted for as follows:

- `apache1-696`: retired by the Snow Apache 2 stack;
- `apache2-19`: covered by the later `apache-747.3` release generation;
- `apache_mod_dav-10`: integrated into Apache 2;
- `apache_mod_ssl-689`: integrated into Apache 2;
- `apache_mod_rendezvous_apple-8`: renamed/updated to `apache_mod_bonjour-12`;
- `apache_mod_perl1-16`: retired by the Apache 2 mod_perl generation;
- `apache_mod_php4-30`: retired by the PHP 5 Apache module generation.

None is copied into `src/powerpc/` as a second implementation. A future old-generation-only consumer would have to be demonstrated explicitly before reopening one of these boundaries.

This follows the project objective: reconstruct the official Snow Leopard base system, not preserve Leopard's web stack or adapt it for modern MacPorts.

## Validation boundary

This is source/dependency lineage closure only. Existing active Snow Apache components retain their own source state. No compilation, module loading, HTTP serving, TLS, DAV, PHP or Perl runtime behavior is claimed here.
