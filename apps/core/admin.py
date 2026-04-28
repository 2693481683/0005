from django.contrib import admin
from .models import ApprovalStep, FacilityCategory, Supplier


@admin.register(ApprovalStep)
class ApprovalStepAdmin(admin.ModelAdmin):
    list_display = ['step_type', 'step_order', 'name', 'approver_role', 'is_active']
    list_filter = ['step_type', 'is_active']
    search_fields = ['name']
    ordering = ['step_type', 'step_order']


@admin.register(FacilityCategory)
class FacilityCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'parent', 'inspection_cycle_days', 'maintenance_cycle_days', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'code']
    ordering = ['code']


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'contact_person', 'phone', 'rating', 'is_active']
    list_filter = ['is_active', 'rating']
    search_fields = ['name', 'code', 'contact_person']
    ordering = ['code']
