from django.urls import path

from vault import views

app_name = "vault"

urlpatterns = [
    path("add-card/", views.add_card, name="add_card"),
    path("cards/", views.cards_list, name="cards"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("admin-dashboard/customer/add/", views.admin_add_customer, name="admin_add_customer"),
    path("admin-dashboard/card/<int:pk>/delete/", views.admin_delete_card, name="admin_delete_card"),
    path("customers/", views.customers_list, name="customers"),
]
