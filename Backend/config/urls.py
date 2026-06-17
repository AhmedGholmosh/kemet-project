from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenRefreshView   # 🆕 ADDED

urlpatterns = [
    path('admin/',               admin.site.urls),
    path('auth/',                include('apps.user_management.urls')),
    path('auth/token/refresh/',  TokenRefreshView.as_view(), name='token_refresh'),  # 🆕 ADDED
    path('profile/',             include('apps.profile_app.profile_urls')),
    path('explore/',             include('apps.home_page.urls')),   # 🆕 ADDED
    path('places/',              include('apps.places.urls')),      # 🆕 ADDED
    path('events/',              include('apps.events.urls')),      # 🆕 ADDED
]

# 🆕 Serve uploaded media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
