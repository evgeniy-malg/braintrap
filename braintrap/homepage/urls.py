__all__ = ('app_name', 'urlpatterns')

from django.urls import path

from homepage import views


def __dir__():
    return __all__


app_name = 'homepage'

urlpatterns = [
    path('', views.home, name='main'),
]
