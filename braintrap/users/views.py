__all__ = ()

from django.contrib.auth import login
import django.shortcuts
import django.urls

import users.forms


def __dir__():
    return __all__


def signup(request):
    form = users.forms.UserCreationForm(request.POST or None)
    context = {'form': form}

    if request.method == 'POST' and form.is_valid():
        user = form.save()
        user.is_active = True
        user.save()

        login(request, user)

        return django.shortcuts.redirect(django.urls.reverse('stats:profile'))

    return django.shortcuts.render(request, 'users/signup.html', context)
