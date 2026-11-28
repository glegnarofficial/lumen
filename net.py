"""Gemeinsame Internet-Funktion für Lumen – mit Rückfall bei Zertifikatsproblemen.

Manche Virenscanner, Firmen-Proxys oder ältere Python-Installationen führen zu
"certificate verify failed". Dann probiert Lumen nacheinander:
  1. die normale Prüfung (Windows-Zertifikatsspeicher)
  2. truststore (nutzt direkt den Windows-Zertifikatsspeicher, falls installiert)
  3. certifi (aktuelle Mozilla-Zertifikatsliste, falls installiert)
"""
from __future__ import annotations

import ssl
import urllib.error
import urllib.request

_contexts: list = []


def _candidate_contexts():
    if _contexts:
        return _contexts
    _contexts.append(None)  # Standard
    try:
        import truststore  # type: ignore
        _contexts.append(truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT))
    except Exception:
        pass
    try:
        import certifi  # type: ignore
        _contexts.append(ssl.create_default_context(cafile=certifi.where()))
    except Exception:
        pass
    return _contexts


def _is_cert_error(exc: BaseException) -> bool:
    reason = getattr(exc, "reason", exc)
    return isinstance(reason, ssl.SSLError) or "CERTIFICATE_VERIFY_FAILED" in str(exc)


def urlopen(req, timeout: float = 15):
    """Wie urllib.request.urlopen, aber mit Zertifikats-Rückfall. Merkt sich, was funktioniert hat."""
    last = None
    for i, ctx in enumerate(list(_candidate_contexts())):
        try:
            resp = urllib.request.urlopen(req, timeout=timeout, context=ctx)
            if i:  # funktionierenden Kontext nach vorne holen
                _contexts.insert(0, _contexts.pop(i))
            return resp
        except urllib.error.HTTPError:
            raise
        except Exception as exc:  # noqa: BLE001
            last = exc
            if not _is_cert_error(exc):
                raise
    raise last


def describe(exc: BaseException) -> str:
    """Verständliche Kurzbeschreibung eines Netzwerkfehlers."""
    text = str(getattr(exc, "reason", exc))
    if _is_cert_error(exc):
        return "Zertifikatsproblem (oft Virenscanner oder Proxy, der HTTPS prüft)"
    if "getaddrinfo" in text or "Name or service not known" in text or "11001" in text:
        return "Adresse nicht gefunden – keine Internetverbindung oder DNS-Problem"
    if "timed out" in text.lower():
        return "Zeitüberschreitung – Verbindung zu langsam oder blockiert"
    if "refused" in text.lower() or "10061" in text:
        return "Verbindung abgelehnt – evtl. Firewall"
    if isinstance(exc, urllib.error.HTTPError):
        return f"Server-Fehler {exc.code}"
    return f"{type(exc).__name__}: {text[:160]}"
