from django.contrib import admin
from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("id", "marchand", "montant", "operateur", "statut", "cree_le")
    list_filter = ("operateur", "statut", "cree_le")
    search_fields = ("msisdn_client", "reference_operateur")

# Register your models here.
