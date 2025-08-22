from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
import uuid


class Transaction(models.Model):
    """Transaction de paiement déclenchée par un marchand.

    Toutes les valeurs et noms sont en français pour cohérence du projet.
    """

    class Operateur(models.TextChoices):
        FLOOZ = "flooz", _("Flooz (Moov)")
        TMONEY = "tmoney", _("TMoney (Togocel)")

    class Statut(models.TextChoices):
        EN_ATTENTE = "pending", _("En attente")
        SUCCES = "success", _("Succès")
        ECHEC = "failed", _("Échec")

    id = models.BigAutoField(primary_key=True)
    marchand = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="transactions",
        verbose_name=_("marchand"),
    )
    msisdn_client = models.CharField(max_length=32, verbose_name=_("numéro client"))
    montant = models.PositiveIntegerField(verbose_name=_("montant (FCFA)"))
    operateur = models.CharField(max_length=16, choices=Operateur.choices, verbose_name=_("opérateur"))
    statut = models.CharField(max_length=16, choices=Statut.choices, default=Statut.EN_ATTENTE, verbose_name=_("statut"))
    reference_operateur = models.CharField(max_length=100, null=True, blank=True, verbose_name=_("référence opérateur"))
    reponse_operateur = models.JSONField(null=True, blank=True, verbose_name=_("réponse opérateur (JSON)"))
    description = models.CharField(max_length=255, null=True, blank=True, verbose_name=_("description"))
    idempotency_key = models.UUIDField(unique=True, default=uuid.uuid4, editable=False, verbose_name=_("clé idempotence"))
    cree_le = models.DateTimeField(auto_now_add=True, verbose_name=_("créée le"))
    maj_le = models.DateTimeField(auto_now=True, verbose_name=_("mise à jour le"))

    class Meta:
        verbose_name = _("transaction")
        verbose_name_plural = _("transactions")
        ordering = ("-cree_le",)

    def __str__(self):
        return f"{self.operateur} {self.montant} → {self.msisdn_client} ({self.statut})"

# Create your models here.
