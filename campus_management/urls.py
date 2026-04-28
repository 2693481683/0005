from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.core.views import dashboard, home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('dashboard/', dashboard, name='dashboard'),
    path('users/', include('apps.users.urls')),
    path('facilities/', include('apps.facilities.urls')),
    path('procurement/', include('apps.procurement.urls')),
    path('inventory/', include('apps.inventory.urls')),
    path('allocation/', include('apps.allocation.urls')),
    path('borrowing/', include('apps.borrowing.urls')),
    path('maintenance/', include('apps.maintenance.urls')),
    path('disposal/', include('apps.disposal.urls')),
    path('budget/', include('apps.budget.urls')),
    path('inventory-check/', include('apps.inventory_check.urls')),
    path('inspection/', include('apps.inspection.urls')),
    path('notifications/', include('apps.notifications.urls')),
    path('approval/', include('apps.approval.urls')),
    path('iot/', include('apps.iot.urls')),
    path('analytics/', include('apps.analytics.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
