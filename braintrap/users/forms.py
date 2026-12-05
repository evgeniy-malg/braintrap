__all__ = ()


import django.contrib.auth.forms
import django.forms

from django.contrib.auth.models import User


def __dir__():
    return __all__


class BootstrapFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, *kwargs)
        for field in self.visible_fields():
            field.field.widget.attrs["class"] = "form-control"


class UserCreationForm(
    BootstrapFormMixin,
    django.contrib.auth.forms.UserCreationForm,
):
    class Meta(django.contrib.auth.forms.UserCreationForm.Meta):
        model = User
        fields = (
            User.email.field.name,
            User.username.field.name,
        )


class UserLoginForm(
    BootstrapFormMixin,
    django.contrib.auth.forms.UserCreationForm,
):
    class Meta(django.contrib.auth.forms.UserCreationForm.Meta):
        model = User
        fields = (
            User.email.field.name,
            User.username.field.name,
        )
