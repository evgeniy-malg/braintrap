__all__ = ('accept_invite', 'add_mutual_friends', 'signup')

from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

import users.forms
from users.models import Friendship, UserInvite


def add_mutual_friends(user_a, user_b):
    if user_a == user_b:
        return False

    Friendship.objects.get_or_create(user=user_a, friend=user_b)
    Friendship.objects.get_or_create(user=user_b, friend=user_a)
    return True


def signup(request):
    form = users.forms.UserCreationForm(request.POST or None)
    context = {'form': form}

    if request.method == 'POST' and form.is_valid():
        user = form.save()
        user.is_active = True
        user.save()

        login(request, user)

        invite_code = request.session.pop('invite_code', None)
        if invite_code:
            invite = UserInvite.objects.filter(code=invite_code).first()
            if invite and add_mutual_friends(user, invite.user):
                messages.success(
                    request,
                    f'Вы и {invite.user.username} теперь в списке друзей!',
                )

        return redirect(reverse('stats:profile'))

    return render(request, 'users/signup.html', context)


def accept_invite(request, code):
    invite = get_object_or_404(UserInvite, code=code)

    if not request.user.is_authenticated:
        request.session['invite_code'] = code
        messages.info(
            request,
            f'Войдите или зарегистрируйтесь,'
            f' чтобы добавить {invite.user.username} в друзья.',
        )
        login_url = reverse('users:login')
        return redirect(f'{login_url}?next={request.path}')

    request.session.pop('invite_code', None)

    if invite.user == request.user:
        messages.warning(request, 'Нельзя добавить самого себя в друзья.')
    elif add_mutual_friends(request.user, invite.user):
        messages.success(
            request,
            f'Детектив {invite.user.username} добавлен в ваш список друзей!',
        )

    return redirect('stats:profile')


def __dir__():
    return __all__
