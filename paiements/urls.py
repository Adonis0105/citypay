from django.urls import path
from .views import ListeCreationTransactionsView, InitierPaiementView, WebhookFloozView, WebhookTmoneyView

urlpatterns = [
    path("api/transactions/", ListeCreationTransactionsView.as_view(), name="transactions-liste-creation"),
    path("api/paiements/initier/", InitierPaiementView.as_view(), name="paiements-initier"),
    path("api/webhooks/flooz/", WebhookFloozView.as_view(), name="webhook-flooz"),
    path("api/webhooks/tmoney/", WebhookTmoneyView.as_view(), name="webhook-tmoney"),
]
