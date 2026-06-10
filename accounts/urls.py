from django.urls import path

from .views import index, login_user, register_page

app_name = "accounts"

urlpatterns = [
    path("", index, name="index"),
    path("register/", register_page, name="register"),
    path("login/", login_user, name="login"),
]
