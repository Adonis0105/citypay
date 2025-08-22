from dataclasses import dataclass
from typing import Dict, Any
import uuid
import hmac
import hashlib


@dataclass
class ReponseOperateur:
    ok: bool
    reference: str | None
    payload: Dict[str, Any]


class OperateurClient:
    """Interface simple pour un client opérateur."""

    nom: str = "operateur"

    def envoyer_demande_paiement(self, msisdn: str, montant: int, description: str | None = None) -> ReponseOperateur:
        raise NotImplementedError

    def valider_signature(self, request) -> bool:
        # Pour les stubs, on considère valide par défaut
        return True


def verifier_signature_hmac(request, secret: str) -> bool:
    """Vérifie une signature HMAC-SHA256 transmise via l'en-tête 'X-Signature'.

    Format attendu: 'sha256=HEX_DIGEST'. Si aucun secret n'est configuré, on autorise (mode stub).
    """
    if not secret:
        return True
    signature = request.headers.get("X-Signature") or request.headers.get("x-signature")
    if not signature or not signature.startswith("sha256="):
        return False
    provided = signature.split("=", 1)[1]
    computed = hmac.new(secret.encode("utf-8"), request.body or b"", hashlib.sha256).hexdigest()
    return hmac.compare_digest(provided, computed)


class FloozStubClient(OperateurClient):
    nom = "flooz"

    def envoyer_demande_paiement(self, msisdn: str, montant: int, description: str | None = None) -> ReponseOperateur:
        ref = f"SIM-FLOOZ-{uuid.uuid4().hex[:12].upper()}"
        return ReponseOperateur(ok=True, reference=ref, payload={
            "message": "Demande simulée Flooz",
            "msisdn": msisdn,
            "montant": montant,
            "description": description,
        })


class TmoneyStubClient(OperateurClient):
    nom = "tmoney"

    def envoyer_demande_paiement(self, msisdn: str, montant: int, description: str | None = None) -> ReponseOperateur:
        ref = f"SIM-TMONEY-{uuid.uuid4().hex[:12].upper()}"
        return ReponseOperateur(ok=True, reference=ref, payload={
            "message": "Demande simulée TMoney",
            "msisdn": msisdn,
            "montant": montant,
            "description": description,
        })
