__all__ = ('app_name', 'urlpatterns')

from django.urls import path

from users import views


def __dir__():
    return __all__


app_name = 'users'

urlpatterns = [
    path('', views.start, name='home'),
    path('profile/', views.profile_view, name='profile'),
]
