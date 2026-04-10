from django.urls import path

from accounts import views
from accounts.views import AdminLoginView, VaultLoginView

app_name = "accounts"

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path("login/", VaultLoginView.as_view(), name="login"),
    path("admin-login/", AdminLoginView.as_view(), name="admin_login"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("manage-users/", views.manage_users, name="manage_users"),
]
