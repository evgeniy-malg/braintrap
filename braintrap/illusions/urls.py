__all__ = ('app_name', 'urlpatterns')

from django.urls import path
from illusions import views


def __dir__():
    return __all__


app_name = 'illusions'

urlpatterns = [
    path('', views.illusion, name='list'),
    path('<int:pk>/', views.illusion_detail, name='detail'),
]
