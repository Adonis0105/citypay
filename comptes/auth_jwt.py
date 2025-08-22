from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

Utilisateur = get_user_model()


class SerializerConnexionJWT(TokenObtainPairSerializer):
    """Sérialiseur de connexion JWT acceptant `email` + `mot_de_passe`.
    """

    # Déclarer le champ français comme alias en entrée
    mot_de_passe = serializers.CharField(write_only=True, required=False, help_text=_("Alias français du champ 'password'"))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Rendre le champ 'password' non obligatoire puisque nous acceptons 'mot_de_passe'
        if 'password' in self.fields:
            self.fields['password'].required = False

    @classmethod
    def get_token(cls, user):
        return super().get_token(user)

    def validate(self, attrs):
        # Mapper l'alias français vers le champ attendu 'password'
        attrs = attrs.copy()
        if not attrs.get('password') and 'mot_de_passe' in self.initial_data:
            attrs['password'] = self.initial_data.get('mot_de_passe')
        # Assurer que l'identifiant utilise bien le USERNAME_FIELD (email)
        if 'email' in self.initial_data:
            attrs[self.username_field] = self.initial_data.get('email')
        return super().validate(attrs)


class ConnexionJWTView(TokenObtainPairView):
    serializer_class = SerializerConnexionJWT
