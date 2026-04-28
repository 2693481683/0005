from django.urls import path
from . import views

app_name = 'facilities'

urlpatterns = [
    path('', views.facility_list, name='list'),
    path('create/', views.facility_create, name='create'),
    path('<int:pk>/', views.facility_detail, name='detail'),
    path('<int:pk>/edit/', views.facility_edit, name='edit'),
    path('<int:pk>/delete/', views.facility_delete, name='delete'),
    path('<int:pk>/history/', views.facility_history, name='history'),
    path('search/', views.facility_search, name='search'),
    path('category/<int:pk>/', views.facility_by_category, name='by_category'),
    path('area/<int:pk>/', views.facility_by_area, name='by_area'),
]
