__all__ = ('app_name', 'urlpatterns')

from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from users import views


def __dir__():
    return __all__


app_name = 'users'

urlpatterns = [
    path('signup/', views.signup, name='signup'),
    path(
        'logout/',
        LogoutView.as_view(template_name='users/logout.html'),
        name='logout',
    ),
    path(
        'login/',
        LoginView.as_view(template_name='users/login.html'),
        name='login',
    ),
]
