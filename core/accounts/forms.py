from django.contrib.auth import forms as auth_forms
from django.core.exceptions import ValidationError
from django import forms

from accounts.models import User


class BootstrapFormMixin:
    """Adds Bootstrap 5 classes to every widget of the form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class LoginForm(BootstrapFormMixin, auth_forms.AuthenticationForm):
    def confirm_login_allowed(self, user):
        super(LoginForm, self).confirm_login_allowed(user)

        if not user.is_verified:
            raise ValidationError("User is not verified")


class SignUpForm(BootstrapFormMixin, auth_forms.UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = [
            "email",
            "password1",
            "password2",
        ]


class PasswordResetForm(BootstrapFormMixin, auth_forms.PasswordResetForm):
    pass


class SetPasswordForm(BootstrapFormMixin, auth_forms.SetPasswordForm):
    pass
