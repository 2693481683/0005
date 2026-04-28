from django.urls import path
from . import views

app_name = 'maintenance'

urlpatterns = [
    path('', views.request_list, name='list'),
    path('create/', views.request_create, name='create'),
    path('<int:pk>/', views.request_detail, name='detail'),
    path('<int:pk>/edit/', views.request_edit, name='edit'),
    path('<int:pk>/submit/', views.request_submit, name='submit'),
    path('<int:pk>/withdraw/', views.request_withdraw, name='withdraw'),
    path('<int:pk>/assign/', views.request_assign, name='assign'),
    path('<int:pk>/start/', views.request_start, name='start'),
    path('<int:pk>/pause/', views.request_pause, name='pause'),
    path('<int:pk>/complete/', views.request_complete, name='complete'),
    path('<int:pk>/verify/', views.request_verify, name='verify'),
    path('<int:pk>/approve/', views.request_approve, name='approve'),
    path('<int:pk>/reject/', views.request_reject, name='reject'),
    
    path('categories/', views.category_list, name='category_list'),
    path('my-tasks/', views.my_tasks, name='my_tasks'),
    path('logs/', views.log_list, name='log_list'),
]
