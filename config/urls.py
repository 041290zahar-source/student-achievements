from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path

from core import views

# Адреса страниц сайта.
urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", auth.LoginView.as_view(), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("", views.home, name="home"),
    path("my/", views.my_list, name="my_list"),
    path("add/", views.edit, name="add"),
    path("edit/<int:pk>/", views.edit, name="edit"),
    path("delete/<int:pk>/", views.delete, name="delete"),
    path("file/<int:pk>/", views.proof, name="proof"),
    path("queue/", views.queue, name="queue"),
    path("review/<int:pk>/", views.review, name="review"),
    path("rating/", views.rating, name="rating"),
    path("rating/csv/", views.export_csv, name="export_csv"),
    path("portfolio/<int:pk>/", views.portfolio, name="portfolio"),
]
