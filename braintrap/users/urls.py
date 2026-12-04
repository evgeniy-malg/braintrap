from django.urls import path

from users.views import profile_view

__all__ = ('app_name', 'urlpatterns')


def __dir__():
    return __all__


app_name = 'users'

urlpatterns = [
    path('profile/', profile_view, name='profile'),
]
