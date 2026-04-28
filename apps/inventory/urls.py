from django.urls import path
from . import views

app_name = 'inventory'

urlpatterns = [
    path('', views.warehouse_list, name='warehouse_list'),
    path('warehouses/create/', views.warehouse_create, name='warehouse_create'),
    path('warehouses/<int:pk>/', views.warehouse_detail, name='warehouse_detail'),
    path('warehouses/<int:pk>/edit/', views.warehouse_edit, name='warehouse_edit'),
    
    path('stock/', views.stock_list, name='stock_list'),
    path('stock/<int:pk>/', views.stock_detail, name='stock_detail'),
    path('stock/<int:pk>/adjust/', views.stock_adjust, name='stock_adjust'),
    
    path('records/', views.record_list, name='record_list'),
    path('records/in/', views.record_in_list, name='record_in_list'),
    path('records/out/', views.record_out_list, name='record_out_list'),
    path('records/create-in/', views.record_in_create, name='record_in_create'),
    path('records/create-out/', views.record_out_create, name='record_out_create'),
    path('records/<int:pk>/', views.record_detail, name='record_detail'),
]
