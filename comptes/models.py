from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils.translation import gettext_lazy as _


class GestionnaireUtilisateur(BaseUserManager):
    """Gestionnaire pour le modèle Utilisateur avec email comme identifiant."""

    use_in_migrations = True

    def _creer_utilisateur(self, email, mot_de_passe, **extra_fields):
        if not email:
            raise ValueError("L'adresse e-mail doit être fournie")
        email = self.normalize_email(email)
        utilisateur = self.model(email=email, username=email, **extra_fields)
        utilisateur.set_password(mot_de_passe)
        utilisateur.save(using=self._db)
        return utilisateur

    def create_user(self, email, mot_de_passe=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        extra_fields.setdefault('est_marchand', True)
        return self._creer_utilisateur(email, mot_de_passe, **extra_fields)

    def create_superuser(self, email, mot_de_passe=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('est_marchand', False)
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Le superutilisateur doit avoir is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Le superutilisateur doit avoir is_superuser=True.')
        return self._creer_utilisateur(email, mot_de_passe, **extra_fields)


class Utilisateur(AbstractUser):
    """Utilisateur personnalisé pour CityPay.

    - Email unique comme identifiant de connexion
    - Champ booléen est_marchand pour distinguer les comptes marchands
    """

    username = models.CharField(_('identifiant'), max_length=150, unique=True)
    email = models.EmailField(_('email'), unique=True)
    nom = models.CharField(_('nom'), max_length=150, blank=True)
    est_marchand = models.BooleanField(_('est marchand'), default=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = GestionnaireUtilisateur()

    def __str__(self):
        return self.email or self.username

# Create your models here.
