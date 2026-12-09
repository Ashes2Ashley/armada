#!/usr/bin/env python3
"""Passive threat-intelligence enrichment for indicators in a text report.

Uses public RDAP, Google DNS-over-HTTPS, and crt.sh certificate metadata.
Does not probe services, authenticate, execute payloads, or submit indicators
into reputation platforms. TXT contents are summarized rather than retained.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import ipaddress
import json
import re
import ssl
import time
from pathlib import Path
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen

USER_AGENT = "Armada-Passive-Intel/1.0"
DNS_TYPES = ("A", "AAAA", "CNAME", "MX", "NS", "TXT", "CAA")
DOMAIN_RE = re.compile(r"(?<![\w.-])(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}(?![\w.-])", re.I)
URL_RE = re.compile(r"https?://([^/\s'\"<>`)]+)", re.I)
IP_TOKEN_RE = re.compile(r"(?<![\w:])(?:[0-9a-fA-F:]{2,})(?![\w:])|(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])")

# Known non-domain tokens that occur in filenames, route examples, or prose.
EXCLUDE_DOMAINS = {
    "api.js", "init.js", "robots.txt", "security.txt", "sitemap.xml", "openapi.json",
    "swagger.json", "site.webmanifest", "accounting.js", "nprogress.js", "nprogress.css",
    "installation.html", "webpack.html", "this.address.address", "this.game.id",
    "armada-domain-cross-correlation.json", "armada-domain-cross-correlation.txt",
    "armada-domain-intelligence-consolidated.txt", "rh420-vulnerability-assessment.json",
    "rh420-vulnerability-assessment.txt", "rh420-vulnerability-static.json",
}


def http_json(url: str, timeout: float = 12.0):
    request = Request(url, headers={"Accept": "application/json", "User-Agent": USER_AGENT})
    context = ssl.create_default_context()
    with urlopen(request, timeout=timeout, context=context) as response:
        body = response.read(2_000_000)
        return response.status, response.geturl(), json.loads(body.decode("utf-8", "replace"))


def extract_indicators(text: str):
    domains = set()
    for host in URL_RE.findall(text):
        host = host.split(":", 1)[0].strip("[]").lower().rstrip(".")
        if host and "." in host:
            domains.add(host)
    for candidate in DOMAIN_RE.findall(text.lower()):
        candidate = candidate.rstrip(".")
        if candidate not in EXCLUDE_DOMAINS and not candidate.endswith((".json", ".txt", ".html", ".js", ".css", ".gif", ".png", ".jpg", ".xml")):
            domains.add(candidate)

    ips = set()
    for token in IP_TOKEN_RE.findall(text):
        token = token.strip("[](),;\"'")
        try:
            ipaddress.ip_address(token)
        except ValueError:
            continue
        ips.add(token)
    return sorted(domains), sorted(ips, key=lambda x: (ipaddress.ip_address(x).version, int(ipaddress.ip_address(x))))


def summarize_dns(domain: str):
    result = {"domain": domain, "records": {}, "dnssec_validated": None, "errors": []}
    for rrtype in DNS_TYPES:
        url = f"https://dns.google/resolve?name={quote(domain)}&type={rrtype}&do=true"
        try:
            status, _, payload = http_json(url)
            answers = payload.get("Answer", [])
            if payload.get("AD") is True:
                result["dnssec_validated"] = True
            elif result["dnssec_validated"] is None and payload.get("AD") is False:
                result["dnssec_validated"] = False
            if rrtype == "TXT":
                # Keep only record-shape metadata and policy markers.
                values = [str(a.get("data", "")) for a in answers]
                markers = []
                for value in values:
                    low = value.lower()
                    for marker in ("v=spf1", "v=dmarc1", "v=dkim1", "google-site-verification", "cloudflare-verification", "acme-challenge"):
                        if marker in low and marker not in markers:
                            markers.append(marker)
                result["records"][rrtype] = {"count": len(answers), "policy_markers": markers}
            else:
                result["records"][rrtype] = [a.get("data") for a in answers]
            result.setdefault("statuses", {})[rrtype] = {"http": status, "rcode": payload.get("Status")}
        except Exception as exc:
            result["errors"].append(f"{rrtype}: {type(exc).__name__}")
    return result


def rdap_object(kind: str, value: str):
    url = f"https://rdap.org/{kind}/{quote(value, safe=':/')}"
    try:
        status, final_url, payload = http_json(url)
        entities = []
        for entity in payload.get("entities", []) or []:
            vcard = entity.get("vcardArray", [None, []])
            fields = vcard[1] if len(vcard) > 1 else []
            names = []
            for field in fields:
                if len(field) >= 4 and field[0] in {"fn", "org"}:
                    names.append(str(field[3]))
            if names:
                entities.extend(names)
        events = [{"action": e.get("eventAction"), "date": e.get("eventDate")} for e in payload.get("events", []) or []]
        result = {
            "http": status,
            "rdap_url": final_url,
            "handle": payload.get("handle"),
            "name": payload.get("name"),
            "start_address": payload.get("startAddress"),
            "end_address": payload.get("endAddress"),
            "ip_version": payload.get("ipVersion"),
            "entities": sorted(set(entities)),
            "events": events,
            "status": payload.get("status"),
            "rdap_conformance": payload.get("rdapConformance"),
        }
        return result
    except Exception as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}


def cert_transparency(domain: str):
    url = f"https://crt.sh/?q={quote('%.' + domain)}&output=json"
    try:
        status, final_url, payload = http_json(url, timeout=20.0)
        names = set()
        rows = payload if isinstance(payload, list) else []
        for row in rows:
            for name in str(row.get("name_value", "")).splitlines():
                name = name.strip().lower()
                if name and len(name) <= 253:
                    names.add(name)
        return {
            "http": status,
            "url": final_url,
            "rows": len(rows),
            "unique_names": sorted(names)[:500],
            "unique_name_count": len(names),
        }
    except Exception as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}


def enrich_domain(domain: str):
    result = {"indicator": domain, "kind": "domain", "dns": summarize_dns(domain), "rdap": rdap_object("domain", domain)}
    # Avoid excessive CT requests for documentation-only domains; all actual service domains are still included.
    result["certificate_transparency"] = cert_transparency(domain)
    time.sleep(0.05)
    return result


def enrich_ip(ip: str):
    return {"indicator": ip, "kind": "ip", "rdap": rdap_object("ip", ip)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    text = args.report.read_text(encoding="utf-8")
    domains, ips = extract_indicators(text)
    results = {"generated_from": str(args.report), "method": "passive RDAP, Google DoH, crt.sh CT metadata", "domains": [], "ips": [], "errors": []}
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(args.workers, 8))) as pool:
        futures = {pool.submit(enrich_domain, d): ("domain", d) for d in domains}
        futures.update({pool.submit(enrich_ip, i): ("ip", i) for i in ips})
        for future in concurrent.futures.as_completed(futures):
            kind, indicator = futures[future]
            try:
                results["domains" if kind == "domain" else "ips"].append(future.result())
            except Exception as exc:
                results["errors"].append({"indicator": indicator, "error": f"{type(exc).__name__}: {exc}"})
    results["domains"].sort(key=lambda x: x["indicator"])
    results["ips"].sort(key=lambda x: (ipaddress.ip_address(x["indicator"]).version, int(ipaddress.ip_address(x["indicator"]))))
    results["counts"] = {"domains": len(results["domains"]), "ips": len(results["ips"]), "errors": len(results["errors"])}
    args.out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(results["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
