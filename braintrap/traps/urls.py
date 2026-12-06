__all__ = ('app_name', 'urlpatterns')

from django.urls import path

from traps import views


def __dir__():
    return __all__


app_name = 'traps'

urlpatterns = [
    path('', views.traps_list, name='list'),
]
