from django.urls import path
from . import views

app_name = 'inspection'

urlpatterns = [
    path('', views.plan_list, name='plan_list'),
    path('plans/create/', views.plan_create, name='plan_create'),
    path('plans/<int:pk>/', views.plan_detail, name='plan_detail'),
    path('plans/<int:pk>/edit/', views.plan_edit, name='plan_edit'),
    path('plans/<int:pk>/activate/', views.plan_activate, name='plan_activate'),
    path('plans/<int:pk>/deactivate/', views.plan_deactivate, name='plan_deactivate'),
    
    path('tasks/', views.task_list, name='task_list'),
    path('tasks/<int:pk>/', views.task_detail, name='task_detail'),
    path('tasks/<int:pk>/start/', views.task_start, name='task_start'),
    path('tasks/<int:pk>/complete/', views.task_complete, name='task_complete'),
    path('tasks/<int:pk>/verify/', views.task_verify, name='task_verify'),
    
    path('records/', views.record_list, name='record_list'),
    path('records/<int:pk>/', views.record_detail, name='record_detail'),
    path('records/<int:pk>/edit/', views.record_edit, name='record_edit'),
    
    path('maintenance-plans/', views.maintenance_plan_list, name='maintenance_plan_list'),
    path('maintenance-plans/create/', views.maintenance_plan_create, name='maintenance_plan_create'),
    path('maintenance-plans/<int:pk>/', views.maintenance_plan_detail, name='maintenance_plan_detail'),
    path('maintenance-plans/<int:pk>/edit/', views.maintenance_plan_edit, name='maintenance_plan_edit'),
    
    path('maintenance-records/', views.maintenance_record_list, name='maintenance_record_list'),
    path('maintenance-records/create/', views.maintenance_record_create, name='maintenance_record_create'),
    path('maintenance-records/<int:pk>/', views.maintenance_record_detail, name='maintenance_record_detail'),
    
    path('items/', views.item_list, name='item_list'),
    path('items/create/', views.item_create, name='item_create'),
    path('items/<int:pk>/', views.item_detail, name='item_detail'),
    path('items/<int:pk>/edit/', views.item_edit, name='item_edit'),
    
    path('types/', views.type_list, name='type_list'),
    
    path('my-tasks/', views.my_tasks, name='my_tasks'),
    path('upcoming/', views.upcoming_tasks, name='upcoming_tasks'),
]
