from django.urls import path

from illusions import views

__all__ = ('app_name', 'urlpatterns')


def __dir__():
    return __all__


app_name = 'illusions'

urlpatterns = [
    path('', views.illusion_list, name='list'),
    path('<int:pk>/', views.illusion_detail, name='detail'),
]
