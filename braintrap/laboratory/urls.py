__all__ = ('app_name', 'urlpatterns')

from django.urls import path
from laboratory import views


def __dir__():
    return __all__


app_name = 'laboratory'

urlpatterns = [
    path('', views.laboratory, name='laboratory'),
    path('illusion/', views.illusion, name='illusion'),
    path('illusion/<int:pk>/', views.illusion_detail, name='illusion_detail'),
]
