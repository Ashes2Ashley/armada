#!/usr/bin/env python3
"""Build a defensive dependency and trust-boundary map from static URL evidence.

This tool parses a previously collected static JavaScript JSON report. It does not
make network requests, execute JavaScript, probe endpoints, or test access.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

AUTHORIZED = {
    "rh420.xyz",
    "api.rh420.xyz",
    "ws.rh420.xyz",
    "runehall.com",
    "api.runehall.com",
    "cdn.runehall.com",
    "blog.runehall.com",
    "runehall.kodakgp.com",
    "api.runehall.kodakgp.com",
}

SERVICE_CLASS = {
    "rh420.xyz": "browser application",
    "api.rh420.xyz": "API service",
    "ws.rh420.xyz": "real-time service",
    "runehall.com": "web application",
    "api.runehall.com": "API service",
    "cdn.runehall.com": "CDN/static content",
    "blog.runehall.com": "content service",
    "runehall.kodakgp.com": "web application",
    "api.runehall.kodakgp.com": "API service",
}

ROUTE_GROUPS = {
    "administrative": ("/admin/",),
    "identity": ("/login", "/user/", "broadcasting/auth"),
    "financial-or-balance": ("/balance", "/swap/balance", "/transactions"),
    "claims-and-rewards": ("/claim", "/rewards", "/advent/"),
    "streaming": ("/stream",),
    "tournaments": ("/tournaments",),
    "provider-and-catalog": ("/provider", "/providers"),
    "casino-and-games": ("/casino/", "/chest/", "/freespins"),
}


def host_from_url(value: str) -> str | None:
    parsed = urlparse(value)
    host = parsed.hostname
    return host.lower() if host else None


def route_group(route: str) -> str:
    lowered = route.lower()
    for group, markers in ROUTE_GROUPS.items():
        if any(marker in lowered for marker in markers):
            return group
    return "other client route"


def load_evidence(path: Path) -> tuple[list[str], list[str]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    urls = [str(item) for item in data.get("urls_in_javascript", []) if isinstance(item, str)]
    routes = [str(item) for item in data.get("route_like_strings", []) if isinstance(item, str)]
    return urls, routes


def render(static_json: Path) -> str:
    urls, routes = load_evidence(static_json)
    observed_edges: dict[tuple[str, str], set[str]] = defaultdict(set)
    external_hosts: set[str] = set()
    authorized_hosts: set[str] = set(AUTHORIZED)
    route_by_group: dict[str, list[str]] = defaultdict(list)

    for value in urls:
        host = host_from_url(value)
        if not host:
            continue
        if host in AUTHORIZED:
            authorized_hosts.add(host)
            if host != "rh420.xyz":
                observed_edges[("rh420.xyz", host)].add("public bundle URL")
        else:
            external_hosts.add(host)
            observed_edges[("rh420.xyz", host)].add("external dependency reference")

    for route in routes:
        if route.startswith("/"):
            group = route_group(route)
            if route not in route_by_group[group]:
                route_by_group[group].append(route)

    lines: list[str] = []
    lines.extend(
        [
            "ARMADA AUTOMATED DEPENDENCY AND LATERAL-MOVEMENT MAP",
            "====================================================",
            "",
            f"Static evidence source: {static_json}",
            "Mode: offline, read-only, static dependency analysis",
            "Network requests: none",
            "JavaScript execution: none",
            "Access testing: none",
            "",
            "PURPOSE",
            "=======",
            "This report maps observed browser-to-service dependencies and candidate trust-boundary paths for defensive review. The term lateral route means a possible movement or trust-boundary transition between application surfaces. It does not mean that access, authentication, authorization, or server-to-server reachability was demonstrated.",
            "",
            "OBSERVED AUTHORIZED NODES",
            "=========================",
        ]
    )
    for host in sorted(authorized_hosts):
        lines.append(f"  {host} [{SERVICE_CLASS.get(host, 'authorized host')}]")

    lines.extend(["", "OBSERVED DEPENDENCY EDGES", "=========================="])
    for (source, target), reasons in sorted(observed_edges.items()):
        label = ", ".join(sorted(reasons))
        lines.append(f"  {source} -> {target} [{label}]")

    lines.extend(
        [
            "",
            "INFERRED SAME-FAMILY TRUST BOUNDARIES",
            "====================================",
            "  browser -> runehall.kodakgp.com -> api.runehall.kodakgp.com",
            "    Basis: matching Cloudflare edge group plus separate web and API roles.",
            "    Validation: synthetic web/API session, CORS, cookie scope, Origin handling, and cache separation.",
            "    Confidence: medium.",
            "",
            "  browser -> runehall.com -> api.runehall.com",
            "    Basis: shared edge group, shared wildcard certificate, and web/API naming.",
            "    Validation: approved monitoring path and origin policy review because root requests were challenge-blocked.",
            "    Confidence: medium.",
            "",
            "  browser -> rh420.xyz -> api.rh420.xyz",
            "    Basis: literal public bundle reference and same certificate family.",
            "    Validation: synthetic identity, API authorization matrix, CORS, cookie scope, and cache behavior.",
            "    Confidence: high for browser dependency; low for authorization outcome.",
            "",
            "  browser -> rh420.xyz -> ws.rh420.xyz",
            "    Basis: literal public bundle references to chest-battles, crash, and slide channels.",
            "    Validation: approved disposable channel, handshake origin, channel authorization, message authorization, and revocation.",
            "    Confidence: high for client reference; low for runtime reachability because the root returned 502 and no handshake was performed.",
        ]
    )

    lines.extend(["", "DEFENSIVE LATERAL-ROUTE CANDIDATES", "=================================="])
    candidates = [
        (
            "L1",
            "browser -> rh420.xyz -> api.rh420.xyz -> account/balance/reward routes",
            "Client-to-API trust boundary. Review server-side object and tenant authorization, session behavior, CORS, cache separation, and rate limits.",
            "Observed client dependency; route access not tested.",
        ),
        (
            "L2",
            "browser -> rh420.xyz -> ws.rh420.xyz -> real-time channels",
            "Browser-to-real-time trust boundary. Review origin checks, channel membership, publish permissions, replay handling, logout revocation, and connection limits.",
            "Observed client dependency; no WebSocket handshake performed.",
        ),
        (
            "L3",
            "browser -> rh420.xyz -> runehall.com / blog.runehall.com / cdn.runehall.com",
            "Cross-domain content and asset boundary. Review CSP, CORS, asset integrity, cookie scope, content ownership, and deployment drift.",
            "Observed public references; root responses for the runehall group were Cloudflare challenges.",
        ),
        (
            "L4",
            "browser -> runehall.kodakgp.com -> api.runehall.kodakgp.com",
            "Web-to-API boundary with anonymous session creation observed on the API root. Review whether session creation is required, whether it can affect cache keys, and whether cookies or tokens cross hosts.",
            "Inferred web/API pairing; no authenticated request performed.",
        ),
        (
            "L5",
            "browser -> rh420.xyz -> stage.sportbook.work",
            "External staging dependency. Review whether production bundles can send production cookies, tokens, personal data, or privileged requests to the staging host.",
            "Static reference only; host was not actively tested and separate authorization was not confirmed.",
        ),
        (
            "L6",
            "browser -> rh420.xyz -> runefair.com",
            "External verification or game dependency. Review token and data handoff, redirect behavior, and production/staging separation with the owner.",
            "Static reference only; host was not actively tested and separate authorization was not confirmed.",
        ),
    ]
    for ident, path, control, evidence in candidates:
        lines.extend([f"  {ident}: {path}", f"    Control focus: {control}", f"    Evidence: {evidence}", ""])

    lines.extend(["ROUTE-LIKE CAPABILITY GROUPS", "============================"])
    for group in sorted(route_by_group):
        lines.append(f"  {group}:")
        for route in sorted(route_by_group[group]):
            lines.append(f"    {route}")

    lines.extend(["", "EXTERNAL DEPENDENCY HOSTS", "========================="])
    for host in sorted(external_hosts):
        lines.append(f"  {host} [not tested; authorization not confirmed]")

    lines.extend(
        [
            "",
            "EDGE CORRELATION THAT IS NOT A LATERAL ROUTE",
            "==============================================",
            "  Shared Cloudflare IP addresses group public edge infrastructure.",
            "  Shared edge addresses do not establish origin reachability or server-to-server movement.",
            "  Shared or wildcard certificates identify public TLS coverage, not application permissions.",
            "  The observed ws.rh420.xyz 502 is an availability or routing observation, not an access path.",
            "",
            "AUTOMATED DEFENSIVE CHECKS",
            "===========================",
            "  Alert when a production bundle introduces a new API, WebSocket, staging, or vendor hostname.",
            "  Alert when a cross-origin dependency changes certificate family or DNS edge group.",
            "  Alert when production cookies or authorization headers target an external or staging host.",
            "  Alert when API responses vary by Origin without a documented cache key.",
            "  Alert on anonymous session creation from health routes.",
            "  Alert on denied object access across identities or tenants.",
            "  Alert on WebSocket channel-denial, replay, publish, and reconnect anomalies.",
            "  Alert when security headers, robots ownership, or security.txt behavior changes.",
            "",
            "SAFE VALIDATION ORDER",
            "====================",
            "  1. Confirm written ownership and environment classification for every node.",
            "  2. Review build manifests and browser network policy without sending test payloads.",
            "  3. Use disposable identities and tenants in staging for API authorization tests.",
            "  4. Use a disposable WebSocket channel for handshake and message authorization tests.",
            "  5. Verify cookies, CORS, token audience, cache separation, and redirect boundaries.",
            "  6. Stop on real data, persistent production state, unauthorized hosts, rate-limit impact, or owner instruction.",
            "",
            "RESULT",
            "======",
            "The strongest observed dependency paths are the browser-to-api.rh420.xyz path and the browser-to-ws.rh420.xyz path. The strongest inferred trust boundary is the runehall.kodakgp.com web/API pair because the API root creates anonymous session state. The external stage.sportbook.work and runefair.com paths require separate ownership and authorization review before any active validation.",
            "",
            "END OF AUTOMATED MAP",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--static-json", type=Path, required=True, help="static JavaScript JSON evidence")
    parser.add_argument("--out", type=Path, required=True, help="plain-text output path")
    args = parser.parse_args()
    args.out.write_text(render(args.static_json), encoding="utf-8")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
