from django import forms
from django.contrib.auth.forms import AuthenticationForm


class LoginForm(AuthenticationForm):

    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter your username",
                "autocomplete": "username",
                "autofocus": True,
            }
        )
    )

    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter your password",
                "autocomplete": "current-password",
            }
        )
    )

from django.contrib.auth.forms import UserCreationForm
from .models import User

class ManagedUserFormMixin:
    def __init__(self, *args, actor, **kwargs):
        super().__init__(*args, **kwargs)
        choices = [(User.Role.USER, "User")]
        if actor.is_super_admin:
            choices.append((User.Role.ADMIN, "Admin"))
        self.fields["role"].choices = choices
        for field in self.fields.values():
            if not isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "ui-input"

class ManagedUserCreateForm(ManagedUserFormMixin, UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name", "phone_number", "role", "is_active")

class ManagedUserUpdateForm(ManagedUserFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ManagedUserCreateForm.Meta.fields
