from django.urls import path
from . import views

app_name = 'inventory_check'

urlpatterns = [
    path('', views.plan_list, name='plan_list'),
    path('plans/create/', views.plan_create, name='plan_create'),
    path('plans/<int:pk>/', views.plan_detail, name='plan_detail'),
    path('plans/<int:pk>/edit/', views.plan_edit, name='plan_edit'),
    path('plans/<int:pk>/start/', views.plan_start, name='plan_start'),
    
    path('tasks/', views.task_list, name='task_list'),
    path('tasks/<int:pk>/', views.task_detail, name='task_detail'),
    path('tasks/<int:pk>/start/', views.task_start, name='task_start'),
    path('tasks/<int:pk>/complete/', views.task_complete, name='task_complete'),
    path('tasks/<int:pk>/verify/', views.task_verify, name='task_verify'),
    
    path('records/', views.record_list, name='record_list'),
    path('records/<int:pk>/', views.record_detail, name='record_detail'),
    path('records/<int:pk>/edit/', views.record_edit, name='record_edit'),
    
    path('discrepancies/', views.discrepancy_list, name='discrepancy_list'),
    path('discrepancies/<int:pk>/', views.discrepancy_detail, name='discrepancy_detail'),
    path('discrepancies/<int:pk>/handle/', views.discrepancy_handle, name='discrepancy_handle'),
    path('discrepancies/<int:pk>/resolve/', views.discrepancy_resolve, name='discrepancy_resolve'),
    
    path('reports/', views.report_list, name='report_list'),
    path('reports/create/', views.report_create, name='report_create'),
    path('reports/<int:pk>/', views.report_detail, name='report_detail'),
    path('reports/<int:pk>/export/', views.report_export, name='report_export'),
    
    path('my-tasks/', views.my_tasks, name='my_tasks'),
]
