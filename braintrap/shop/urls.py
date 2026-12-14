from django.urls import path

from shop import views

__all__ = ('app_name', 'urlpatterns')


def __dir__():
    return __all__


app_name = 'shop'

urlpatterns = [
    path('', views.shop, name='index'),
]
