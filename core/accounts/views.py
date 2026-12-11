from django.contrib.auth import views as auth_views
from django.views.generic import CreateView
from django.urls import reverse_lazy

from .forms import LoginForm, SignUpForm


class LoginView(auth_views.LoginView):
    template_name = "accounts/login.html"
    form = LoginForm
    redirect_authenticated_user = True


class SignUpView(CreateView):
    template_name = "accounts/signup.html"
    success_url = reverse_lazy("accounts:login")
    form_class = SignUpForm
