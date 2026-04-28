from django.urls import path
from . import views

app_name = 'borrowing'

urlpatterns = [
    path('', views.request_list, name='list'),
    path('create/', views.request_create, name='create'),
    path('<int:pk>/', views.request_detail, name='detail'),
    path('<int:pk>/edit/', views.request_edit, name='edit'),
    path('<int:pk>/submit/', views.request_submit, name='submit'),
    path('<int:pk>/withdraw/', views.request_withdraw, name='withdraw'),
    path('<int:pk>/approve/', views.request_approve, name='approve'),
    path('<int:pk>/reject/', views.request_reject, name='reject'),
    path('<int:pk>/execute/', views.request_execute, name='execute'),
    path('<int:pk>/return/', views.request_return, name='return'),
    
    path('overdue/', views.overdue_list, name='overdue_list'),
    path('history/', views.history_list, name='history_list'),
]
