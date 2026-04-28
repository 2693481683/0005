from django.urls import path
from . import views

app_name = 'procurement'

urlpatterns = [
    path('', views.request_list, name='list'),
    path('create/', views.request_create, name='create'),
    path('<int:pk>/', views.request_detail, name='detail'),
    path('<int:pk>/edit/', views.request_edit, name='edit'),
    path('<int:pk>/submit/', views.request_submit, name='submit'),
    path('<int:pk>/withdraw/', views.request_withdraw, name='withdraw'),
    path('<int:pk>/approve/', views.request_approve, name='approve'),
    path('<int:pk>/reject/', views.request_reject, name='reject'),
    
    path('orders/', views.order_list, name='order_list'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),
    path('orders/<int:pk>/create/', views.order_create, name='order_create'),
    path('orders/<int:pk>/edit/', views.order_edit, name='order_edit'),
]
