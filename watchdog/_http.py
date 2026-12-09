"""Shared httpx client factory.

Why this exists:
1. The sandbox sets a `no_proxy` env var containing bare bracketed
   IPv6 entries such as `[::1]`. httpx parses `no_proxy` when
   `trust_env=True` (the default) and crashes on those entries
   (`InvalidURL: Invalid port: ':1]'`). So we build the client with
   `trust_env=False` and pass the egress proxy explicitly instead.
2. The egress proxy MITMs TLS with its own CA. httpx defaults to the
   `certifi` bundle, which does not contain that CA, so verification
   fails. We point verification at the system CA bundle instead
   (`SSL_CERT_FILE` if set, else the sandbox egress bundle, else the
   system store).
"""

from __future__ import annotations

import os

import httpx

_CANDIDATE_CA_BUNDLES = (
    os.getenv("SSL_CERT_FILE"),
    "/run/hatch/egress-tls/ca-bundle.pem",
    "/etc/ssl/certs/ca-certificates.crt",
)


def _ca_bundle() -> str | bool:
    for candidate in _CANDIDATE_CA_BUNDLES:
        if candidate and os.path.exists(candidate):
            return candidate
    return True


def make_client(**kwargs) -> httpx.Client:
    proxy = os.getenv("HTTPS_PROXY") or os.getenv("https_proxy")
    return httpx.Client(
        trust_env=False, proxy=proxy or None, verify=_ca_bundle(), **kwargs
    )
