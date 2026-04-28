from django.urls import path
from . import views

app_name = 'approval'

urlpatterns = [
    path('', views.instance_list, name='list'),
    path('instances/', views.instance_list, name='instance_list'),
    path('instances/<int:pk>/', views.instance_detail, name='instance_detail'),
    path('instances/<int:pk>/approve/', views.instance_approve, name='instance_approve'),
    path('instances/<int:pk>/reject/', views.instance_reject, name='instance_reject'),
    path('instances/<int:pk>/withdraw/', views.instance_withdraw, name='instance_withdraw'),
    path('instances/<int:pk>/transfer/', views.instance_transfer, name='instance_transfer'),
    
    path('flows/', views.flow_list, name='flow_list'),
    path('flows/create/', views.flow_create, name='flow_create'),
    path('flows/<int:pk>/', views.flow_detail, name='flow_detail'),
    path('flows/<int:pk>/edit/', views.flow_edit, name='flow_edit'),
    path('flows/<int:pk>/toggle/', views.flow_toggle, name='flow_toggle'),
    
    path('my-pending/', views.my_pending, name='my_pending'),
    path('my-submitted/', views.my_submitted, name='my_submitted'),
    path('my-history/', views.my_history, name='my_history'),
    
    path('logs/', views.log_list, name='log_list'),
    path('logs/<int:pk>/', views.log_detail, name='log_detail'),
]
