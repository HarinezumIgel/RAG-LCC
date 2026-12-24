"""Provider TLS verification settings and opt-in request diagnostics."""

import hashlib
import os
import ssl
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Generator
from urllib.parse import urlsplit

import requests

from Commons.Exceptions import ConfigurationError
from Config.Config import Config
from Gui.Colors import RED
from Gui.PrettyWriter import PrettyWriter
from Helpers.DebugHelper import DebugHelper


def resolve_tls_verification(
    https_settings: dict[str, object],
    use_tls: bool,
    cfg: Config,
    pretty: PrettyWriter,
    is_safe_path: Callable[[str], bool],
) -> bool | str:
    """Resolve requests' verification setting, enforcing CA bundle path safety."""
    cert_check_value = https_settings.get("CERT_CHECK")
    if not isinstance(cert_check_value, bool):
        raise ConfigurationError("CONNECTION.HTTPS.CERT_CHECK must be True or False.")
    if not use_tls:
        return True
    if not cert_check_value:
        return False

    ca_bundle_value = https_settings.get("CA_BUNDLE_PATH")
    if not isinstance(ca_bundle_value, str) or not ca_bundle_value.strip():
        raise ConfigurationError(
            "CONNECTION.HTTPS.CA_BUNDLE_PATH is required when " "CERT_CHECK is True."
        )
    ca_bundle = str(
        Path(cfg.get_str("_ABSOLUTE_PATH"))
        .joinpath(ca_bundle_value.strip().replace("/", os.sep).replace("\\", os.sep))
        .resolve()
    )
    if not is_safe_path(ca_bundle):
        pretty.write(
            "E",
            "TLS CA bundle",
            "CA_BUNDLE_PATH is outside the configured project root.",
            color=RED,
        )
        raise SystemExit(1)
    if not Path(ca_bundle).is_file():
        raise ConfigurationError(
            "CONNECTION.HTTPS.CA_BUNDLE_PATH must point to an existing "
            f"PEM bundle file; not found: {ca_bundle}."
        )
    return ca_bundle


@contextmanager
def tls_diagnostics(
    cfg: Config, pretty: PrettyWriter, url: str, verify: bool | str
) -> Generator[None, None, None]:
    """Log TLS configuration and failures without making a second connection."""
    if not url.lower().startswith("https://") or not DebugHelper.check(cfg, 8100):
        yield
        return

    try:
        parsed = urlsplit(url)
        endpoint = f"{parsed.hostname}:{parsed.port or 443}"
    except ValueError:
        endpoint = "<invalid HTTPS endpoint>"
    pretty.write(
        "D",
        "TLS",
        f"Endpoint: {endpoint}; verify: {verify}; "
        f"UTC: {datetime.now(timezone.utc).isoformat()}; {ssl.OPENSSL_VERSION}",
    )
    env_names = (
        "HTTPS_PROXY",
        "HTTP_PROXY",
        "NO_PROXY",
        "REQUESTS_CA_BUNDLE",
        "CURL_CA_BUNDLE",
        "SSL_CERT_FILE",
    )
    present = [
        name
        for name in env_names
        if os.environ.get(name) or os.environ.get(name.lower())
    ]
    pretty.write(
        "D",
        "TLS",
        f"TLS/proxy environment variables set: {', '.join(present) or 'none'}",
    )

    if isinstance(verify, str) and os.path.isfile(verify):
        try:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            context.load_verify_locations(cafile=verify)
            certs = context.get_ca_certs()
            binary_certs = context.get_ca_certs(binary_form=True)
            for cert, binary in zip(certs, binary_certs):
                pretty.write(
                    "D",
                    "TLS",
                    f"CA subject: {cert.get('subject')}; issuer: {cert.get('issuer')}; "
                    f"valid: {cert.get('notBefore')} to {cert.get('notAfter')}; "
                    f"SHA-256: {hashlib.sha256(binary).hexdigest()}",
                )
        except (OSError, ssl.SSLError) as exc:
            pretty.write(
                "D", "TLS", f"CA bundle inspection failed: {type(exc).__name__}"
            )

    try:
        yield
    except (requests.RequestException, OSError) as exc:
        pending: list[object] = [exc]
        seen: set[int] = set()
        while pending:
            item = pending.pop()
            if not isinstance(item, BaseException) or id(item) in seen:
                continue
            seen.add(id(item))
            pretty.write(
                "D",
                "TLS",
                f"Failure cause: {type(item).__module__}.{type(item).__name__}",
            )
            if isinstance(item, ssl.SSLCertVerificationError):
                pretty.write(
                    "D",
                    "TLS",
                    f"Certificate verification: code={item.verify_code}; {item.verify_message}",
                )
            elif isinstance(item, ssl.SSLError):
                pretty.write(
                    "D", "TLS", f"SSL library={item.library}; reason={item.reason}"
                )
            pending.extend(item.args)
            pending.extend(
                (item.__cause__, item.__context__, getattr(item, "reason", None))
            )
        raise
    else:
        pretty.write("D", "TLS", "HTTPS request received a response.")
