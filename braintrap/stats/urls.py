from django.urls import path

from stats.views import profile_view

__all__ = ('app_name', 'urlpatterns')


def __dir__():
    return __all__


app_name = 'stats'

urlpatterns = [
    path('profile/', profile_view, name='profile'),
]
