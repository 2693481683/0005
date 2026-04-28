from django.urls import path
from . import views

app_name = 'iot'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    
    path('sensor-types/', views.sensor_type_list, name='sensor_type_list'),
    path('sensor-types/create/', views.sensor_type_create, name='sensor_type_create'),
    path('sensor-types/<int:pk>/', views.sensor_type_detail, name='sensor_type_detail'),
    path('sensor-types/<int:pk>/edit/', views.sensor_type_edit, name='sensor_type_edit'),
    
    path('sensors/', views.sensor_list, name='sensor_list'),
    path('sensors/create/', views.sensor_create, name='sensor_create'),
    path('sensors/<int:pk>/', views.sensor_detail, name='sensor_detail'),
    path('sensors/<int:pk>/edit/', views.sensor_edit, name='sensor_edit'),
    path('sensors/<int:pk>/data/', views.sensor_data_list, name='sensor_data_list'),
    
    path('device-status/', views.device_status_list, name='device_status_list'),
    path('device-status/<int:pk>/', views.device_status_detail, name='device_status_detail'),
    path('device-status/latest/', views.latest_device_status, name='latest_device_status'),
    
    path('predictions/', views.prediction_list, name='prediction_list'),
    path('predictions/<int:pk>/', views.prediction_detail, name='prediction_detail'),
    path('predictions/<int:pk>/acknowledge/', views.prediction_acknowledge, name='prediction_acknowledge'),
    path('predictions/unacknowledged/', views.unacknowledged_predictions, name='unacknowledged_predictions'),
    
    path('anomalies/', views.anomaly_list, name='anomaly_list'),
    path('anomalies/recent/', views.recent_anomalies, name='recent_anomalies'),
]
