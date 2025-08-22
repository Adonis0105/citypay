from typing import Optional, Tuple
import uuid
from django.db import transaction as db_transaction
from .models import Transaction
from .operateurs.base import FloozStubClient, TmoneyStubClient


def initier_paiement(*, marchand, msisdn: str, montant: int, operateur: str, description: Optional[str] = None, idem_key: Optional[str] = None) -> Transaction:
    if montant <= 0:
        raise ValueError("Le montant doit être > 0")
    if operateur not in (Transaction.Operateur.FLOOZ, Transaction.Operateur.TMONEY):
        raise ValueError("Opérateur invalide")

    client = FloozStubClient() if operateur == Transaction.Operateur.FLOOZ else TmoneyStubClient()

    with db_transaction.atomic():
        # Idempotence: si une clé est fournie et correspond à une transaction existante, la renvoyer
        if idem_key:
            try:
                idem_uuid = uuid.UUID(str(idem_key))
            except Exception:
                raise ValueError("Idempotency-Key invalide (UUID requis)")
            try:
                return Transaction.objects.select_for_update().get(idempotency_key=idem_uuid, marchand=marchand)
            except Transaction.DoesNotExist:
                pass
        # créer la transaction pending
        tx = Transaction.objects.create(
            marchand=marchand,
            msisdn_client=msisdn,
            montant=montant,
            operateur=operateur,
            description=description or "",
            idempotency_key=(idem_uuid if idem_key else uuid.uuid4()),
        )
        # appeler l'opérateur (stub)
        rep = client.envoyer_demande_paiement(msisdn=msisdn, montant=montant, description=description)
        # enregistrer la référence et payload opérateur
        tx.reference_operateur = rep.reference
        tx.reponse_operateur = rep.payload
        # On laisse statut = pending (les webhooks simuleront la finalisation)
        tx.save(update_fields=["reference_operateur", "reponse_operateur", "maj_le"])
        return tx


def traiter_webhook(*, operateur: str, reference: str, statut: str, payload: dict) -> Transaction:
    """Met à jour une transaction suite à un webhook opérateur.

    - Idempotence: si déjà en success/failed, ne modifie pas et renvoie la transaction.
    - statut attendu: "success" ou "failed" (stubs)
    """
    if operateur not in (Transaction.Operateur.FLOOZ, Transaction.Operateur.TMONEY):
        raise ValueError("Opérateur invalide")
    if statut not in (Transaction.Statut.SUCCES, Transaction.Statut.ECHEC):
        raise ValueError("Statut invalide pour webhook")

    with db_transaction.atomic():
        tx = Transaction.objects.select_for_update().get(reference_operateur=reference, operateur=operateur)
        # idempotence
        if tx.statut in (Transaction.Statut.SUCCES, Transaction.Statut.ECHEC):
            # déjà finalisée
            return tx
        tx.statut = statut
        # merge payload dans reponse_operateur
        merged = dict(tx.reponse_operateur or {})
        merged.update({"webhook": payload or {}, "final": True})
        tx.reponse_operateur = merged
        tx.save(update_fields=["statut", "reponse_operateur", "maj_le"])
        return tx
