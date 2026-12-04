from django.contrib import admin
from django.urls import include, path

# import stats.urls
# import traps.urls

urlpatterns = [
    path('admin/', admin.site.urls),
    path('users/', include('users.urls')),
    path('users/', include('django.contrib.auth.urls')),
    # path('stats/', include(stats.urls)),
    # path('traps/', include(traps.urls)),
]
