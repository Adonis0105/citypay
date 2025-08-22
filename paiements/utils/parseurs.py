import json
import re
from typing import Optional

MSISDN_REGEX = re.compile(r"(228\d{8,9})")  # tolère 228 + 8-9 chiffres


def extraire_msisdn(msisdn: Optional[str] = None, qr_payload: Optional[str] = None, nfc_payload: Optional[str] = None) -> Optional[str]:
    """Retourne un MSISDN extrait des différentes sources.
    Priorité: msisdn direct > qr_payload > nfc_payload.
    Formats supportés:
      - URI: flooz:2289XXXXXXXX ou tmoney:2289XXXXXXXX
      - JSON: {"msisdn":"..."} ou imbriqué
      - Brute: motif 228XXXXXXXXX dans la chaîne
    """
    if msisdn:
        return _nettoyer_msisdn(msisdn)

    for payload in (qr_payload, nfc_payload):
        if not payload:
            continue
        # 1) URI simple
        if payload.startswith("flooz:") or payload.startswith("tmoney:"):
            candidate = payload.split(":", 1)[1]
            num = _nettoyer_msisdn(candidate)
            if num:
                return num
        # 2) JSON
        try:
            data = json.loads(payload)
            # chemins possibles
            for path in (["msisdn"], ["data", "msisdn"], ["client", "msisdn"]):
                node = data
                ok = True
                for k in path:
                    if isinstance(node, dict) and k in node:
                        node = node[k]
                    else:
                        ok = False
                        break
                if ok and isinstance(node, str):
                    num = _nettoyer_msisdn(node)
                    if num:
                        return num
        except Exception:
            pass
        # 3) Extraction brute
        m = MSISDN_REGEX.search(payload)
        if m:
            return _nettoyer_msisdn(m.group(1))

    return None


def _nettoyer_msisdn(value: str) -> Optional[str]:
    value = re.sub(r"\D", "", value or "")  # garder chiffres
    if value.startswith("228") and 11 <= len(value) <= 12:
        return value
    # tolérer 9 chiffres locaux (ex: 9XXXXXXXX) -> préfixer 228
    if len(value) in (8, 9) and value.isdigit():
        return f"228{value}"
    return None
