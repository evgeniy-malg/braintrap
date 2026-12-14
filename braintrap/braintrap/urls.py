from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('', include('homepage.urls')),
    path('cases/', include('cases.urls')),
    path('admin/', admin.site.urls),
    path('stats/', include('stats.urls')),
    path('traps/', include('traps.urls')),
    path('users/', include('users.urls')),
    path('lab/', include('laboratory.urls')),
]
urlpatterns = (
    static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
    + urlpatterns
)
