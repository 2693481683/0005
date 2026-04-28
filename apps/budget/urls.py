from django.urls import path
from . import views

app_name = 'budget'

urlpatterns = [
    path('', views.budget_list, name='list'),
    path('<int:year>/', views.budget_year_list, name='year_list'),
    path('create/', views.budget_create, name='create'),
    path('<int:pk>/', views.budget_detail, name='detail'),
    path('<int:pk>/edit/', views.budget_edit, name='edit'),
    
    path('categories/', views.category_budget_list, name='category_list'),
    path('categories/create/', views.category_budget_create, name='category_create'),
    path('categories/<int:pk>/', views.category_budget_detail, name='category_detail'),
    
    path('adjustments/', views.adjustment_list, name='adjustment_list'),
    path('adjustments/create/', views.adjustment_create, name='adjustment_create'),
    path('adjustments/<int:pk>/', views.adjustment_detail, name='adjustment_detail'),
    path('adjustments/<int:pk>/approve/', views.adjustment_approve, name='adjustment_approve'),
    path('adjustments/<int:pk>/reject/', views.adjustment_reject, name='adjustment_reject'),
    
    path('transactions/', views.transaction_list, name='transaction_list'),
    path('transactions/<int:pk>/', views.transaction_detail, name='transaction_detail'),
    
    path('warnings/', views.warning_list, name='warning_list'),
    path('warnings/<int:pk>/handle/', views.warning_handle, name='warning_handle'),
    
    path('overview/', views.budget_overview, name='overview'),
]
