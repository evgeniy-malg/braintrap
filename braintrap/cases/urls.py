from django.urls import path

from cases import views

__all__ = ()


def __dir__():
    return __all__


app_name = 'cases'

urlpatterns = [
    path('', views.CaseListView.as_view(), name='list'),
    path('<int:pk>/', views.CaseDetailView.as_view(), name='detail'),
]
