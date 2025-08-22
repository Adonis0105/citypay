from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _

from .models import Utilisateur


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    ordering = ("email",)
    list_display = ("email", "nom", "est_marchand", "is_active", "is_staff")
    search_fields = ("email", "nom")

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (_("Informations personnelles"), {"fields": ("nom",)}),
        (_("Permissions"), {"fields": ("est_marchand", "is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        (_("Dates importantes"), {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "password1", "password2", "est_marchand", "is_staff", "is_superuser"),
        }),
    )

    # Utiliser email comme identifiant d'affichage
    def get_fieldsets(self, request, obj=None):
        return super().get_fieldsets(request, obj)

# Register your models here.
