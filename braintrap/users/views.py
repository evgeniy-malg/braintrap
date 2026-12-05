__all__ = ()

from django.contrib.auth.decorators import login_required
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

        return django.shortcuts.redirect(django.urls.reverse("stats:profile"))

    return django.shortcuts.render(request, "users/signup.html", context)
