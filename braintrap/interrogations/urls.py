from django.urls import path

from interrogations import views

__all__ = ('app_name', 'urlpatterns')


def __dir__():
    return __all__


app_name = 'interrogations'

urlpatterns = [
    path('', views.interrogation_list, name='list'),
    path('<int:pk>/', views.interrogation_detail, name='detail'),
]
