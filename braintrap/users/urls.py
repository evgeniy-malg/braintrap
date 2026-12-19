__all__ = ('app_name', 'urlpatterns')

from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from users import views


def __dir__():
    return __all__


app_name = 'users'

urlpatterns = [
    path('invite/<str:code>/', views.accept_invite, name='accept_invite'),
    path(
        'login/',
        LoginView.as_view(template_name='users/login.html'),
        name='login',
    ),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('signup/', views.signup, name='signup'),
]
