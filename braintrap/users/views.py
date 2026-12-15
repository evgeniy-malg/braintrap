__all__ = ('accept_invite', 'add_mutual_friends', 'signup')

from django.contrib import messages
from django.contrib.auth import login
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

import users.forms
from users.models import Friendship, UserInvite


def add_mutual_friends(user_a, user_b):
    if user_a == user_b:
        return False

    with transaction.atomic():
        _, created_a = Friendship.objects.get_or_create(
            user=user_a,
            friend=user_b,
        )
        _, created_b = Friendship.objects.get_or_create(
            user=user_b,
            friend=user_a,
        )

    return created_a or created_b


def signup(request):
    form = users.forms.UserCreationForm(request.POST or None)
    next_url = request.POST.get('next') or request.GET.get('next', '')
    context = {'form': form, 'next': next_url}

    if request.method == 'POST' and form.is_valid():
        user = form.save()
        user.is_active = True
        user.save()

        login(request, user)

        if next_url and url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
        ):
            return redirect(next_url)

        return redirect(reverse('stats:profile'))

    return render(request, 'users/signup.html', context)


def accept_invite(request, code):
    invite = get_object_or_404(UserInvite, code=code)
    is_self = (
        request.user.is_authenticated and invite.user == request.user
    )
    already_friends = (
        request.user.is_authenticated
        and not is_self
        and Friendship.objects.filter(
            user=request.user,
            friend=invite.user,
        ).exists()
    )

    if request.method == 'POST':
        if not request.user.is_authenticated:
            login_url = reverse('users:login')
            return redirect(f'{login_url}?next={request.path}')

        if is_self:
            messages.warning(request, 'Нельзя добавить самого себя в друзья.')
        elif add_mutual_friends(request.user, invite.user):
            messages.success(
                request,
                f'Детектив {invite.user.username}'
                f' добавлен в ваш список друзей!',
            )
        else:
            messages.info(request, 'Вы уже друзья.')

        return redirect('stats:profile')

    context = {
        'invite': invite,
        'is_self': is_self,
        'already_friends': already_friends,
    }
    return render(request, 'users/invite.html', context)


def __dir__():
    return __all__
