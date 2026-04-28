from django.contrib import admin
from .models import (
    InspectionType, InspectionItem, InspectionPlan, InspectionTask,
    InspectionRecord, MaintenancePlan, MaintenanceRecord
)


class InspectionItemInline(admin.TabularInline):
    model = InspectionItem
    extra = 0
    raw_id_fields = ['category', 'inspection_type']


class InspectionRecordInline(admin.TabularInline):
    model = InspectionRecord
    extra = 0
    raw_id_fields = ['facility', 'inspection_item', 'checked_by']


@admin.register(InspectionType)
class InspectionTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'description', 'is_active', 'sort_order', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'code', 'description']
    ordering = ['sort_order', 'code']


@admin.register(InspectionItem)
class InspectionItemAdmin(admin.ModelAdmin):
    list_display = [
        'category', 'inspection_type', 'name', 'code', 'check_type',
        'is_required', 'is_active', 'sort_order', 'created_at'
    ]
    list_filter = ['check_type', 'is_required', 'is_active', 'category']
    search_fields = ['name', 'code', 'description', 'options']
    readonly_fields = ['options']
    raw_id_fields = ['category', 'inspection_type']
    ordering = ['category', 'sort_order', 'code']
    fieldsets = (
        ('基本信息', {
            'fields': ('category', 'inspection_type', 'name', 'code', 'is_active', 'sort_order')
        }),
        ('检查类型', {
            'fields': ('check_type', 'is_required')
        }),
        ('选项设置', {
            'fields': ('options', 'min_value', 'max_value', 'unit')
        }),
        ('阈值设置', {
            'fields': ('normal_value', 'warning_value', 'critical_value')
        }),
        ('其他信息', {
            'fields': ('description',)
        }),
    )


@admin.register(InspectionPlan)
class InspectionPlanAdmin(admin.ModelAdmin):
    list_display = [
        'plan_code', 'title', 'inspection_type', 'category', 'area',
        'frequency', 'custom_days', 'effective_date', 'expiry_date',
        'is_active', 'status', 'created_at'
    ]
    list_filter = [
        'inspection_type', 'frequency', 'is_active', 'status',
        'effective_date', 'created_at', 'area', 'category'
    ]
    search_fields = [
        'plan_code', 'title', 'description', 'requirements',
        'area__name', 'category__name'
    ]
    readonly_fields = ['plan_code']
    ordering = ['-created_at']
    raw_id_fields = ['inspection_type', 'category', 'area']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('plan_code', 'title')
        }),
        ('类型信息', {
            'fields': ('inspection_type', 'category', 'area')
        }),
        ('频率信息', {
            'fields': ('frequency', 'custom_days', 'day_of_week', 'day_of_month')
        }),
        ('时间信息', {
            'fields': ('effective_date', 'expiry_date')
        }),
        ('说明信息', {
            'fields': ('description', 'requirements', 'responsible_role')
        }),
        ('状态信息', {
            'fields': ('is_active', 'status')
        }),
    )


@admin.register(InspectionTask)
class InspectionTaskAdmin(admin.ModelAdmin):
    list_display = [
        'task_code', 'plan', 'title', 'inspection_type', 'area', 'category',
        'inspector', 'verifier', 'status',
        'scheduled_date', 'actual_start_date', 'actual_end_date',
        'total_items', 'checked_items', 'progress_percentage',
        'normal_items', 'warning_items', 'critical_items', 'abnormal_items',
        'created_at'
    ]
    list_filter = [
        'status', 'inspection_type', 'scheduled_date', 'created_at',
        'area', 'category'
    ]
    search_fields = [
        'task_code', 'title', 'plan__title', 'inspector__username',
        'verifier__username', 'description', 'inspection_remarks', 'verification_remarks'
    ]
    readonly_fields = ['task_code', 'progress_percentage']
    ordering = ['-created_at']
    inlines = [InspectionRecordInline]
    raw_id_fields = ['plan', 'inspection_type', 'area', 'category', 'inspector', 'verifier']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('task_code', 'plan', 'title')
        }),
        ('类型信息', {
            'fields': ('inspection_type', 'area', 'category')
        }),
        ('人员信息', {
            'fields': ('inspector', 'verifier')
        }),
        ('时间信息', {
            'fields': ('scheduled_date', 'actual_start_date', 'actual_end_date')
        }),
        ('统计信息', {
            'fields': (
                'total_items', 'checked_items', 'progress_percentage',
                'normal_items', 'warning_items', 'critical_items', 'abnormal_items'
            )
        }),
        ('状态信息', {
            'fields': ('status', 'description', 'inspection_remarks', 'verification_remarks')
        }),
    )


@admin.register(InspectionRecord)
class InspectionRecordAdmin(admin.ModelAdmin):
    list_display = [
        'task', 'line_number', 'facility', 'asset_code', 'name', 'location',
        'inspection_item', 'item_name', 'check_type',
        'boolean_value', 'option_value', 'number_value', 'text_value',
        'normal_value', 'warning_value', 'critical_value',
        'result', 'is_checked', 'checked_by', 'checked_at',
        'has_issue', 'needs_maintenance', 'created_at'
    ]
    list_filter = [
        'check_type', 'result', 'is_checked', 'has_issue', 'needs_maintenance',
        'inspection_item', 'task'
    ]
    search_fields = [
        'asset_code', 'name', 'item_name', 'task__task_code',
        'facility__name', 'checked_by__username', 'remarks', 'issue_description'
    ]
    raw_id_fields = ['task', 'facility', 'inspection_item', 'checked_by']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('task', 'line_number', 'facility')
        }),
        ('资产信息', {
            'fields': ('asset_code', 'name', 'location')
        }),
        ('检查项信息', {
            'fields': ('inspection_item', 'item_name', 'check_type')
        }),
        ('检查值', {
            'fields': ('boolean_value', 'option_value', 'number_value', 'text_value')
        }),
        ('阈值信息', {
            'fields': ('normal_value', 'warning_value', 'critical_value', 'result')
        }),
        ('检查信息', {
            'fields': ('is_checked', 'checked_by', 'checked_at', 'remarks', 'photo')
        }),
        ('问题信息', {
            'fields': ('has_issue', 'issue_description', 'needs_maintenance')
        }),
    )


@admin.register(MaintenancePlan)
class MaintenancePlanAdmin(admin.ModelAdmin):
    list_display = [
        'plan_code', 'title', 'category', 'area',
        'frequency', 'custom_days', 'effective_date', 'expiry_date',
        'is_active', 'status', 'created_at'
    ]
    list_filter = [
        'frequency', 'is_active', 'status', 'effective_date', 'created_at',
        'area', 'category'
    ]
    search_fields = [
        'plan_code', 'title', 'maintenance_items', 'description',
        'area__name', 'category__name'
    ]
    readonly_fields = ['plan_code']
    ordering = ['-created_at']
    raw_id_fields = ['category', 'area']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('plan_code', 'title')
        }),
        ('范围信息', {
            'fields': ('category', 'area')
        }),
        ('频率信息', {
            'fields': ('frequency', 'custom_days')
        }),
        ('时间信息', {
            'fields': ('effective_date', 'expiry_date')
        }),
        ('养护信息', {
            'fields': ('maintenance_items', 'description', 'responsible_role')
        }),
        ('状态信息', {
            'fields': ('is_active', 'status')
        }),
    )


@admin.register(MaintenanceRecord)
class MaintenanceRecordAdmin(admin.ModelAdmin):
    list_display = [
        'record_code', 'plan', 'facility', 'title', 'maintenance_type',
        'operator', 'scheduled_date', 'actual_date',
        'labor_hours', 'material_cost', 'labor_cost', 'total_cost',
        'status', 'created_at'
    ]
    list_filter = [
        'status', 'maintenance_type', 'scheduled_date', 'actual_date', 'created_at',
        'plan', 'facility'
    ]
    search_fields = [
        'record_code', 'title', 'maintenance_type', 'plan__title',
        'facility__name', 'operator__username', 'maintenance_items',
        'materials_used', 'result', 'remarks'
    ]
    readonly_fields = ['record_code', 'total_cost']
    ordering = ['-created_at']
    raw_id_fields = ['plan', 'facility', 'operator']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('record_code', 'plan', 'title', 'maintenance_type')
        }),
        ('设施信息', {
            'fields': ('facility',)
        }),
        ('人员信息', {
            'fields': ('operator',)
        }),
        ('时间信息', {
            'fields': ('scheduled_date', 'actual_date')
        }),
        ('养护信息', {
            'fields': ('maintenance_items', 'materials_used')
        }),
        ('费用信息', {
            'fields': ('labor_hours', 'material_cost', 'labor_cost', 'total_cost')
        }),
        ('状况信息', {
            'fields': ('before_condition', 'after_condition', 'result', 'remarks')
        }),
        ('状态信息', {
            'fields': ('status',)
        }),
    )
