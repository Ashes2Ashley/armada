# Authorized red-operations domain findings

Collection window: 2026-12-09 UTC

This section records public-edge intelligence for the authorized scope:

- `rh420.xyz`
- `api.rh420.xyz`
- `ws.rh420.xyz`
- `runehall.com`
- `api.runehall.com`
- `cdn.runehall.com`
- `blog.runehall.com`
- `runehall.kodakgp.com`
- `api.runehall.kodakgp.com`

The assessment used low-volume DNS, TLS, HTTPS root, standard metadata, public-asset, and static JavaScript checks. It did not use credentials, authenticated requests, exploit payloads, brute force, endpoint fuzzing, WebSocket handshakes, uploads, state changes, or data extraction. Session-cookie values and secret-like candidates are excluded.

## Red-operations view of the public attack surface

The hosts form three public edge groups.

`rh420.xyz`, `api.rh420.xyz`, and `ws.rh420.xyz` share the same Cloudflare IPv4 and IPv6 address sets and the same wildcard certificate family for `rh420.xyz`. `rh420.xyz` returned HTML with HTTP 200. `api.rh420.xyz` returned JSON with HTTP 200. `ws.rh420.xyz` returned HTTP 502 with the body `error code: 502`.

`runehall.com`, `api.runehall.com`, `cdn.runehall.com`, and `blog.runehall.com` share the same Cloudflare address set. `runehall.com`, `api.runehall.com`, and `blog.runehall.com` use the `runehall.com` wildcard certificate. `cdn.runehall.com` uses a certificate for `cdn.runehall.com`. All four returned Cloudflare HTTP 403 challenge responses at the root path.

`runehall.kodakgp.com` and `api.runehall.kodakgp.com` share a separate Cloudflare address set. They use separate certificates under the `kodakgp.com` certificate family. The web host returned HTML with HTTP 200. The API host returned JSON with HTTP 200.

Shared Cloudflare addresses identify CDN edge infrastructure. They do not identify origin IPs, origin ownership, internal load balancers, or shared application hosting.

## Host response matrix

| Host | TLS identity | Root result | Observed edge behavior |
|---|---|---|---|
| `rh420.xyz` | `CN=rh420.xyz`, SAN `rh420.xyz`, `*.rh420.xyz` | 200 HTML | Cloudflare; public application page |
| `api.rh420.xyz` | Same `rh420.xyz` wildcard family | 200 JSON | Cloudflare; public date-style response |
| `ws.rh420.xyz` | Same `rh420.xyz` wildcard family | 502 text | Cloudflare edge reached; upstream or route health needs review |
| `runehall.com` | `CN=runehall.com`, SAN wildcard | 403 HTML | Cloudflare challenge |
| `api.runehall.com` | Same `runehall.com` wildcard family | 403 HTML | Cloudflare challenge |
| `cdn.runehall.com` | `CN=cdn.runehall.com` | 403 HTML | Cloudflare challenge |
| `blog.runehall.com` | `CN=runehall.com`, SAN wildcard | 403 HTML | Cloudflare challenge |
| `runehall.kodakgp.com` | `CN=kodakgp.com`, SAN includes host | 200 HTML | Cloudflare; page title `murk` |
| `api.runehall.kodakgp.com` | `CN=kodakgp.com`, SAN includes API host | 200 JSON | Cloudflare; date response and anonymous session issuance |

Observed certificate dates were checked during collection. Certificate monitoring should alert before each observed expiry window.

## HTTP security-policy observations

### `rh420.xyz`

The root response included `X-Frame-Options: SAMEORIGIN`, `X-XSS-Protection: 1; mode=block`, and `X-Content-Type-Options: nosniff`. HSTS, CSP, Referrer-Policy, and Permissions-Policy were not observed in the selected response.

The root page referenced external assets and services including unpkg nprogress CSS and JavaScript, Google Fonts, Google Tag Manager, reCAPTCHA, Cloudflare Turnstile, Intercom, and other public integrations. Review ownership, version pinning, integrity controls, and CSP compatibility.

### `api.rh420.xyz`

The root returned `application/json` with a small date response. It shared the `rh420.xyz` wildcard certificate and edge addresses. The API should be reviewed for intentional public health behavior, cache policy, CORS policy, rate limits, and whether an anonymous request creates state.

### `ws.rh420.xyz`

The root returned HTTP 502. This indicates an edge-to-upstream or route health problem at the tested root path. It does not establish a WebSocket vulnerability. Review the approved WebSocket handshake path, origin validation, channel authorization, message authorization, connection limits, and observability in staging.

### `runehall.com` and `api.runehall.com`

The tested root responses were Cloudflare challenge pages. The challenge responses exposed CSP, COOP, CORP, Permissions-Policy, Referrer-Policy, `X-Content-Type-Options: nosniff`, and `X-Frame-Options: SAMEORIGIN`.

These headers describe the challenge response from the edge. They do not establish the security policy of the application response behind the challenge. An approved monitoring or test path is needed to verify origin behavior.

### `runehall.kodakgp.com`

The root returned HTTP 200 HTML and exposed `Cache-Control: no-store` and `Server: cloudflare`. HSTS, CSP, Referrer-Policy, Permissions-Policy, and browser framing controls were not observed in the selected response.

The hostname should be classified as production, staging, preview, or retired. Its public page title was `murk`.

### `api.runehall.kodakgp.com`

The root returned HTTP 200 JSON with `Cache-Control: no-cache, private`, `Vary: Accept-Encoding, Origin`, `X-Content-Type-Options: nosniff`, and `X-Frame-Options: SAMEORIGIN`.

The unauthenticated root response set an `rh_session` cookie. Observed attributes were Secure, HttpOnly, SameSite=Lax, path `/`, and a two-hour lifetime. The raw value is intentionally not stored in this repository.

Review whether an anonymous API health request needs a session. Verify cache-key separation, CORS behavior, origin handling, session rotation, and token audience with synthetic accounts in staging.

## Metadata and indexing findings

The following paths were checked on `rh420.xyz`:

- `/robots.txt` returned plain text that named `https://runehall.com` as Host and `https://runehall.com/sitemap.xml` as Sitemap.
- `/sitemap.xml` returned XML containing `https://runehall.com` locations.
- `/.well-known/security.txt` returned the normal HTML application page rather than a plain-text security policy.
- `/.well-known/change-password` returned the normal HTML application page.
- `/openapi.json` and `/swagger.json` returned the normal HTML application page.
- `/api`, `/health`, and `/status` returned the normal HTML application page.

The robots and sitemap ownership mismatch is an environment and indexing configuration issue. It may cause search and monitoring systems to associate `rh420.xyz` with `runehall.com`.

A valid public `security.txt` should be served as plain text with an approved Contact and Expires policy. The same issue was observed across the tested domain group: normal application HTML, Cloudflare challenge HTML, or an application 404 was returned instead of a valid document.

## Public JavaScript attack-surface inventory

The public `rh420.xyz` bundle referenced these same-parent services:

- `https://api.rh420.xyz`
- `https://ws.rh420.xyz/chest-battles`
- `https://ws.rh420.xyz/crash`
- `https://ws.rh420.xyz/slide`
- `https://cdn.runehall.com/gallery%2Fsports-common-2026-1.png`
- `https://cdn.runehall.com/gallery%2Fsportsbook-widget.css`
- `https://blog.runehall.com/`
- `https://runehall.com/`

The bundle also referenced external services including `stage.sportbook.work`, `runefair.com`, Intercom, Google services, unpkg, QuickChart, social properties, and other vendor endpoints. These external domains were recorded as dependencies and were not treated as authorized assessment targets.

Route-like strings in the public bundle included:

- `/admin/site-status`
- `/login-register`
- `/user/email-verified`
- `/api/balance`
- `/api/broadcasting/auth`
- `/api/casino/chests`
- `/api/casino/chests-battles/`
- `/api/casino/chests-game`
- `/api/casino/flower-poker`
- `/api/casino/live-slots/`
- `/api/challenge`
- `/api/challenge/settings`
- `/api/chest/user/favourites`
- `/api/freespins`
- `/api/provider-games/original`
- `/api/provider/game/favourites`
- `/api/provider/games`
- `/api/providers`
- `/api/rewards/vip-chest-game`
- `/api/rewards/vip-chest-keys`
- `/api/stream`, `/api/stream/start`, and `/api/stream/end`
- `/api/streamer-refill/claim`
- `/api/swap/balance`
- `/api/tournaments` and `/api/tournaments/.../winners`
- `/api/v1/advent/calendars`
- `/api/v1/advent/calendars/.../days/.../rewards/.../claim`

These strings identify possible application routes. They do not prove that a route is reachable, unauthenticated, or vulnerable. Claim, balance, transaction, stream, reward, tournament, and administrative paths require server-side authorization tests with synthetic accounts in staging.

The static scan found no confirmed hardcoded secret, private-key block, or verified JWT credential. Secret-related keywords appeared in minified code and library text. Keyword or high-entropy matches are not proof of a secret. Suspected values were redacted from local reports and were not committed.

## Red-team validation priorities

### P0: Establish asset and environment ownership

Classify every same-parent host as production, staging, preview, development, or retired. Record owner, data class, certificate, CDN policy, origin routing, monitoring path, API contract, and retirement date.

### P1: Validate API and WebSocket trust boundaries

Use synthetic users, synthetic tenants, disposable records, and a written request budget. Verify server-side authorization for object access, claims, balances, rewards, streams, tournaments, and administrative functions. Verify WebSocket origin, channel, message, replay, logout, and connection-limit controls.

### P1: Review browser and HTTP policies

Set and verify HSTS, CSP, Referrer-Policy, Permissions-Policy, frame-ancestors, MIME protection, and intentional cache behavior on application documents. Validate policies at the origin and at Cloudflare rather than relying on challenge-page headers.

### P1: Correct public metadata

Serve valid `security.txt` files. Correct the `rh420.xyz` robots and sitemap references if `runehall.com` is not the intended canonical site. Expose only intentional health and API metadata routes.

### P2: Review cross-domain data movement

Document CORS allowlists, cookie domain and SameSite behavior, token audiences, cache separation, WebSocket origin checks, and vendor request destinations. Confirm staging and vendor URLs cannot receive production credentials, tokens, personal data, or authenticated browser traffic.

### P2: Monitor drift

Alert on new SANs, certificate replacement, DNS address-set changes, public bundle URL changes, new route-like strings, newly exposed WebSocket services, and changes from 200 to 502 or 403 at approved health paths.

## Detection opportunities

- Alert when public bundles introduce a new API or WebSocket hostname.
- Alert on unexpected certificate SAN additions or certificate-family changes.
- Track Cloudflare 403 challenge rates separately from application 4xx and 5xx rates.
- Alert on repeated 502 responses from `ws.rh420.xyz` and route-specific upstream failures.
- Record anonymous session creation on API health routes.
- Monitor CORS policy changes and `Origin` values for authenticated API traffic.
- Detect access to administrative and claim-like routes from unexpected identities or tenants.
- Monitor public metadata files for domain, sitemap, and canonical-host drift.
- Track security-header regressions by host, route class, content type, and deployment version.

## Evidence and limitations

The evidence is public-edge intelligence collected from the authorized host set. Cloudflare addresses identify edge infrastructure and do not reveal origin systems. Cloudflare challenge pages may hide origin headers and application behavior. No authenticated route, state-changing workflow, WebSocket handshake, origin service, or production data path was tested.

Store raw response captures, cookies, and any future authenticated evidence in a private access-controlled location. Do not commit session values, credentials, private keys, or raw personal data.
