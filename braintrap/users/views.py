__all__ = ()

from django.contrib.auth import authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render
import django
import django.urls
import users.forms


def __dir__():
    return __all__


def signup(request):
    form = users.forms.UserCreationForm(request.POST or None)
    context = {"form": form}

    if request.method == "POST" and form.is_valid():
        user = form.save()
        user.save()
        login(request)

        return django.shortcuts.redirect(django.urls.reverse("stats:profile"))

    return django.shortcuts.render(request, "users/signup.html", context)


def login(request):
    form = users.forms.UserLoginForm(request.POST or None)
    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        username = form.cleaned_data['username']
        password = form.cleaned_data['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return django.shortcuts.redirect(django.urls.reverse("stats:profile"))

    return django.shortcuts.render(request, "users/login.html", context)

