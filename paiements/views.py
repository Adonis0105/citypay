from django.shortcuts import render
from rest_framework import generics, permissions
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.utils.dateparse import parse_datetime
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.conf import settings

from .models import Transaction
from .serializers import TransactionSerializer
from .services import initier_paiement, traiter_webhook
from .utils.parseurs import extraire_msisdn
from .operateurs.base import verifier_signature_hmac


class ListeCreationTransactionsView(generics.ListCreateAPIView):
    """Lister les transactions du marchand connecté et en créer pour tests.

    - GET: liste paginée, filtrable par `statut`, `date_debut`, `date_fin` (ISO 8601).
    - POST: crée une transaction locale (statut par défaut: pending). Le `marchand` est l'utilisateur connecté.
    """

    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Transaction.objects.filter(marchand=self.request.user)
        statut = self.request.query_params.get("statut")
        date_debut = self.request.query_params.get("date_debut")
        date_fin = self.request.query_params.get("date_fin")
        if statut:
            qs = qs.filter(statut=statut)
        if date_debut:
            try:
                dt = parse_datetime(date_debut)
                if dt is not None:
                    qs = qs.filter(cree_le__gte=dt)
            except Exception:
                pass
        if date_fin:
            try:
                dt = parse_datetime(date_fin)
                if dt is not None:
                    qs = qs.filter(cree_le__lte=dt)
            except Exception:
                pass
        return qs.order_by("-cree_le")

    def perform_create(self, serializer):
        serializer.save(marchand=self.request.user)


class InitierPaiementView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        data = request.data or {}
        msisdn_direct = data.get("msisdn")
        qr_payload = data.get("qr_payload")
        nfc_payload = data.get("nfc_payload")
        montant = data.get("montant")
        operateur = data.get("operateur")
        description = data.get("description")

        # idempotency (facultatif pour l'instant, non utilisé en stub)
        idem_key = request.headers.get("Idempotency-Key")

        msisdn = extraire_msisdn(msisdn_direct, qr_payload, nfc_payload)
        if not msisdn:
            return Response({"detail": "Impossible d'extraire le numéro client (MSISDN)."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            montant = int(montant)
        except Exception:
            return Response({"detail": "Le montant est requis et doit être un entier."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            tx = initier_paiement(
                marchand=request.user,
                msisdn=msisdn,
                montant=montant,
                operateur=operateur,
                description=description,
                idem_key=idem_key,
            )
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(TransactionSerializer(tx).data, status=status.HTTP_201_CREATED)


class WebhookFloozView(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        # Signature HMAC si un secret est configuré
        if settings.FLOOZ_WEBHOOK_SECRET and not verifier_signature_hmac(request, settings.FLOOZ_WEBHOOK_SECRET):
            return Response({"detail": "Signature invalide."}, status=status.HTTP_403_FORBIDDEN)
        data = request.data or {}
        reference = data.get("reference")
        statut = data.get("statut")  # "success" | "failed"
        payload = data.get("payload") or {}
        if not reference or statut not in (Transaction.Statut.SUCCES, Transaction.Statut.ECHEC):
            return Response({"detail": "Paramètres invalides."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            tx = traiter_webhook(operateur=Transaction.Operateur.FLOOZ, reference=reference, statut=statut, payload=payload)
        except Transaction.DoesNotExist:
            return Response({"detail": "Transaction introuvable."}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"ok": True, "transaction": TransactionSerializer(tx).data})


class WebhookTmoneyView(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        # Signature HMAC si un secret est configuré
        if settings.TMONEY_WEBHOOK_SECRET and not verifier_signature_hmac(request, settings.TMONEY_WEBHOOK_SECRET):
            return Response({"detail": "Signature invalide."}, status=status.HTTP_403_FORBIDDEN)
        data = request.data or {}
        reference = data.get("reference")
        statut = data.get("statut")  # "success" | "failed"
        payload = data.get("payload") or {}
        if not reference or statut not in (Transaction.Statut.SUCCES, Transaction.Statut.ECHEC):
            return Response({"detail": "Paramètres invalides."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            tx = traiter_webhook(operateur=Transaction.Operateur.TMONEY, reference=reference, statut=statut, payload=payload)
        except Transaction.DoesNotExist:
            return Response({"detail": "Transaction introuvable."}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"ok": True, "transaction": TransactionSerializer(tx).data})

# Create your views here.
