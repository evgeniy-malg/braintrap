from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path('', include('homepage.urls')),
    path('cases/', include('cases.urls')),
    path(
        'lab/',
        TemplateView.as_view(template_name='lab/index.html'),
        name='lab',
    ),
    path('lab/interrogations/', include('interrogations.urls')),
    path('lab/illusions/', include('illusions.urls')),
    path('shop/', include('shop.urls')),
    path('admin/', admin.site.urls),
    path('stats/', include('stats.urls')),
    path('traps/', include('traps.urls')),
    path('users/', include('users.urls')),
    path('tz_detect/', include('tz_detect.urls')),
]

urlpatterns = (
    static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
    + urlpatterns
)
