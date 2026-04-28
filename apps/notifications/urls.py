from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('', views.notification_list, name='list'),
    path('<int:pk>/', views.notification_detail, name='detail'),
    path('<int:pk>/mark-read/', views.notification_mark_read, name='mark_read'),
    path('<int:pk>/acknowledge/', views.notification_acknowledge, name='acknowledge'),
    path('<int:pk>/dismiss/', views.notification_dismiss, name='dismiss'),
    path('mark-all-read/', views.notification_mark_all_read, name='mark_all_read'),
    
    path('todos/', views.todo_list, name='todo_list'),
    path('todos/create/', views.todo_create, name='todo_create'),
    path('todos/<int:pk>/', views.todo_detail, name='todo_detail'),
    path('todos/<int:pk>/edit/', views.todo_edit, name='todo_edit'),
    path('todos/<int:pk>/complete/', views.todo_complete, name='todo_complete'),
    path('todos/<int:pk>/cancel/', views.todo_cancel, name='todo_cancel'),
    
    path('alerts/', views.alert_list, name='alert_list'),
    path('alerts/<int:pk>/', views.alert_detail, name='alert_detail'),
    path('alerts/<int:pk>/handle/', views.alert_handle, name='alert_handle'),
    
    path('templates/', views.template_list, name='template_list'),
    path('templates/create/', views.template_create, name='template_create'),
    path('templates/<int:pk>/', views.template_detail, name='template_detail'),
    path('templates/<int:pk>/edit/', views.template_edit, name='template_edit'),
    
    path('types/', views.type_list, name='type_list'),
    path('types/create/', views.type_create, name='type_create'),
    path('types/<int:pk>/', views.type_detail, name='type_detail'),
    path('types/<int:pk>/edit/', views.type_edit, name='type_edit'),
    
    path('my/', views.my_notifications, name='my_notifications'),
]
