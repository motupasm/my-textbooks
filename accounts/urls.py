from django.urls import path
from .views import LoginView,ProtectedTestView,LogoutView

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("protected-test/", ProtectedTestView.as_view(), name="protected-test"),
    path("logout/", LogoutView.as_view(), name="logout"),
]