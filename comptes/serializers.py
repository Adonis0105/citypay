from django.contrib.auth import get_user_model
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

Utilisateur = get_user_model()


class InscriptionMarchandSerializer(serializers.ModelSerializer):
    mot_de_passe = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = Utilisateur
        fields = ["email", "mot_de_passe", "nom"]

    def validate_email(self, value):
        if Utilisateur.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(_("Un compte avec cet e-mail existe déjà."))
        return value

    def create(self, validated_data):
        mot_de_passe = validated_data.pop("mot_de_passe")
        utilisateur = Utilisateur.objects.create_user(
            email=validated_data.get("email"),
            mot_de_passe=mot_de_passe,
            nom=validated_data.get("nom", ""),
            est_marchand=True,
        )
        return utilisateur
