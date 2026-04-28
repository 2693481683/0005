from django.contrib import admin
from .models import MaintenanceCategory, MaintenanceRequest, MaintenanceLog, MaintenancePart


class MaintenanceLogInline(admin.TabularInline):
    model = MaintenanceLog
    extra = 0
    raw_id_fields = ['operator']


class MaintenancePartInline(admin.TabularInline):
    model = MaintenancePart
    extra = 0


@admin.register(MaintenanceCategory)
class MaintenanceCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'description', 'is_active', 'sort_order', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'code', 'description']
    ordering = ['sort_order', 'code']


@admin.register(MaintenanceRequest)
class MaintenanceRequestAdmin(admin.ModelAdmin):
    list_display = [
        'request_code', 'title', 'reporter', 'facility', 'asset_code',
        'category', 'fault_type', 'priority', 'status',
        'assigned_to', 'total_cost', 'created_at'
    ]
    list_filter = [
        'status', 'priority', 'fault_type', 'category',
        'is_emergency', 'is_warranty', 'created_at'
    ]
    search_fields = [
        'request_code', 'title', 'reporter__username',
        'facility__name', 'facility__asset_code', 'asset_code'
    ]
    readonly_fields = ['request_code', 'total_cost']
    ordering = ['-created_at']
    inlines = [MaintenanceLogInline, MaintenancePartInline]
    raw_id_fields = [
        'reporter', 'department', 'area', 'facility',
        'category', 'assigned_to'
    ]
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('request_code', 'title')
        }),
        ('报修信息', {
            'fields': ('reporter', 'reporter_phone', 'department', 'area')
        }),
        ('设施信息', {
            'fields': ('facility', 'facility_name', 'asset_code', 'fault_location')
        }),
        ('故障信息', {
            'fields': ('category', 'fault_type', 'priority', 'fault_description', 'fault_occurred_at')
        }),
        ('派单信息', {
            'fields': ('assigned_to', 'assigned_at', 'expected_completion_date', 'actual_completion_date')
        }),
        ('费用信息', {
            'fields': ('total_cost', 'labor_cost', 'parts_cost', 'other_cost')
        }),
        ('其他信息', {
            'fields': ('is_emergency', 'is_warranty', 'status', 'rejection_reason', 'remarks')
        }),
    )


@admin.register(MaintenanceLog)
class MaintenanceLogAdmin(admin.ModelAdmin):
    list_display = [
        'maintenance_request', 'action_type', 'operator',
        'before_status', 'after_status', 'created_at'
    ]
    list_filter = ['action_type', 'created_at']
    search_fields = [
        'maintenance_request__request_code', 'maintenance_request__title',
        'operator__username', 'description'
    ]
    raw_id_fields = ['maintenance_request', 'operator']
    date_hierarchy = 'created_at'


@admin.register(MaintenancePart)
class MaintenancePartAdmin(admin.ModelAdmin):
    list_display = [
        'maintenance_request', 'line_number', 'name', 'specification',
        'brand', 'quantity', 'unit', 'unit_price', 'subtotal', 'is_warranty'
    ]
    list_filter = ['is_warranty']
    search_fields = [
        'name', 'specification', 'brand', 'maintenance_request__request_code'
    ]
    readonly_fields = ['subtotal']
    raw_id_fields = ['maintenance_request']
