from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('cases/', include('cases.urls')),
    path('admin/', admin.site.urls),
    path('stats/', include('stats.urls')),
    path('traps/', include('traps.urls')),
    path('users/', include('users.urls')),
    path('users/', include('django.contrib.auth.urls')),
]
