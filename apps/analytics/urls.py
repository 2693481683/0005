from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    
    path('health/', views.health_overview, name='health_overview'),
    path('health/<int:pk>/', views.health_detail, name='health_detail'),
    path('health/trends/', views.health_trends, name='health_trends'),
    
    path('risk/', views.risk_overview, name='risk_overview'),
    path('risk/<int:pk>/', views.risk_detail, name='risk_detail'),
    path('risk/high/', views.high_risk_list, name='high_risk_list'),
    
    path('tco/', views.tco_overview, name='tco_overview'),
    path('tco/<int:pk>/', views.tco_detail, name='tco_detail'),
    path('tco/by-type/', views.tco_by_type, name='tco_by_type'),
    
    path('reports/', views.report_list, name='report_list'),
    path('reports/<str:report_type>/', views.report_generate, name='report_generate'),
    
    path('snapshots/', views.snapshot_list, name='snapshot_list'),
    path('snapshots/<int:pk>/', views.snapshot_detail, name='snapshot_detail'),
    
    path('api/health-data/', views.api_health_data, name='api_health_data'),
    path('api/risk-data/', views.api_risk_data, name='api_risk_data'),
    path('api/tco-data/', views.api_tco_data, name='api_tco_data'),
    path('api/dashboard-data/', views.api_dashboard_data, name='api_dashboard_data'),
]
