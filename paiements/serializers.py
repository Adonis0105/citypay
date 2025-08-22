from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from .models import Transaction


class TransactionSerializer(serializers.ModelSerializer):
    """Sérialiseur principal pour les transactions.
    Le marchand est dérivé de l’utilisateur connecté côté vue (non modifiable par le client).
    """

    marchand = serializers.CharField(source="marchand.email", read_only=True)

    class Meta:
        model = Transaction
        fields = [
            "id",
            "marchand",
            "msisdn_client",
            "montant",
            "operateur",
            "statut",
            "reference_operateur",
            "reponse_operateur",
            "description",
            "idempotency_key",
            "cree_le",
            "maj_le",
        ]
        read_only_fields = [
            "id",
            "marchand",
            "statut",
            "reference_operateur",
            "reponse_operateur",
            "idempotency_key",
            "cree_le",
            "maj_le",
        ]

    def validate_montant(self, value):
        if value <= 0:
            raise serializers.ValidationError(_("Le montant doit être strictement positif."))
        return value
