from django.shortcuts import render
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import InscriptionMarchandSerializer


class InscriptionMarchandView(generics.CreateAPIView):
    """Inscription d'un marchand.

    Accessible sans authentification. Crée un utilisateur avec `est_marchand=True`.
    """

    serializer_class = InscriptionMarchandSerializer
    permission_classes = [AllowAny]


class DeconnexionView(APIView):
    """Déconnexion: blacklist le refresh token fourni pour invalider la session."""

    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response({"detail": "Le champ 'refresh' est requis."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception:
            return Response({"detail": "Refresh token invalide ou déjà black-listé."}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"detail": "Déconnexion effectuée."}, status=status.HTTP_205_RESET_CONTENT)

# Create your views here.
