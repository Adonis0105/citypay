from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import InscriptionMarchandView, DeconnexionView
from .auth_jwt import ConnexionJWTView

urlpatterns = [
    path("api/marchands/inscription/", InscriptionMarchandView.as_view(), name="inscription-marchand"),
    path("api/auth/connexion/", ConnexionJWTView.as_view(), name="connexion"),
    path("api/auth/rafraichir/", TokenRefreshView.as_view(), name="rafraichir"),
    path("api/auth/deconnexion/", DeconnexionView.as_view(), name="deconnexion"),
]
