from django.urls import path

from cases import views

__all__ = ()


def __dir__():
    return __all__


app_name = 'cases'

urlpatterns = [
    path('', views.CaseListView.as_view(), name='list'),
]
