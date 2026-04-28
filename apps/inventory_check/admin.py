from django.contrib import admin
from .models import (
    InventoryCheckPlan, InventoryCheckTask, InventoryCheckRecord,
    InventoryCheckDiscrepancy, InventoryCheckReport
)


class InventoryCheckRecordInline(admin.TabularInline):
    model = InventoryCheckRecord
    extra = 0
    raw_id_fields = ['facility', 'stock', 'checked_by', 'resolved_by']


class InventoryCheckDiscrepancyInline(admin.TabularInline):
    model = InventoryCheckDiscrepancy
    extra = 0
    raw_id_fields = ['check_record', 'responsible_person', 'handled_by', 'verified_by']


@admin.register(InventoryCheckPlan)
class InventoryCheckPlanAdmin(admin.ModelAdmin):
    list_display = [
        'plan_code', 'title', 'check_type', 'year', 'period',
        'area', 'warehouse', 'organizer',
        'planned_start_date', 'planned_end_date',
        'actual_start_date', 'actual_end_date',
        'is_active', 'is_completed', 'created_at'
    ]
    list_filter = [
        'check_type', 'year', 'is_active', 'is_completed',
        'planned_start_date', 'created_at'
    ]
    search_fields = [
        'plan_code', 'title', 'description', 'requirements',
        'organizer__username', 'area__name', 'warehouse__name'
    ]
    readonly_fields = ['plan_code']
    ordering = ['-created_at']
    raw_id_fields = ['area', 'warehouse', 'organizer']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('plan_code', 'title', 'check_type')
        }),
        ('时间信息', {
            'fields': ('year', 'period', 'planned_start_date', 'planned_end_date')
        }),
        ('实际时间', {
            'fields': ('actual_start_date', 'actual_end_date')
        }),
        ('范围信息', {
            'fields': ('area', 'warehouse', 'organizer')
        }),
        ('说明信息', {
            'fields': ('description', 'requirements')
        }),
        ('状态信息', {
            'fields': ('is_active', 'is_completed')
        }),
    )


@admin.register(InventoryCheckTask)
class InventoryCheckTaskAdmin(admin.ModelAdmin):
    list_display = [
        'task_code', 'plan', 'area', 'warehouse',
        'checker', 'verifier', 'status',
        'planned_date', 'actual_start_date', 'actual_end_date',
        'total_items', 'checked_items', 'progress_percentage',
        'normal_items', 'abnormal_items', 'surplus_items', 'deficit_items',
        'created_at'
    ]
    list_filter = [
        'status', 'planned_date', 'created_at', 'area', 'warehouse'
    ]
    search_fields = [
        'task_code', 'plan__title', 'checker__username', 'verifier__username',
        'remarks', 'verification_remarks'
    ]
    readonly_fields = ['task_code', 'progress_percentage']
    ordering = ['-created_at']
    inlines = [InventoryCheckRecordInline, InventoryCheckDiscrepancyInline]
    raw_id_fields = ['plan', 'area', 'warehouse', 'checker', 'verifier']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('task_code', 'plan')
        }),
        ('范围信息', {
            'fields': ('area', 'warehouse')
        }),
        ('人员信息', {
            'fields': ('checker', 'verifier')
        }),
        ('时间信息', {
            'fields': ('planned_date', 'actual_start_date', 'actual_end_date')
        }),
        ('统计信息', {
            'fields': (
                'total_items', 'checked_items', 'progress_percentage',
                'normal_items', 'abnormal_items', 'surplus_items', 'deficit_items'
            )
        }),
        ('状态信息', {
            'fields': ('status', 'remarks', 'verification_remarks')
        }),
    )


@admin.register(InventoryCheckRecord)
class InventoryCheckRecordAdmin(admin.ModelAdmin):
    list_display = [
        'task', 'line_number', 'source_type', 'asset_code', 'name', 'specification',
        'book_quantity', 'actual_quantity', 'quantity_difference',
        'book_condition', 'actual_condition',
        'check_result', 'is_checked', 'checked_by', 'checked_at',
        'is_resolved', 'resolved_by', 'resolved_at'
    ]
    list_filter = [
        'source_type', 'check_result', 'is_checked', 'is_resolved',
        'book_condition', 'actual_condition'
    ]
    search_fields = [
        'asset_code', 'name', 'specification', 'task__task_code',
        'checked_by__username', 'resolved_by__username'
    ]
    readonly_fields = ['quantity_difference']
    raw_id_fields = ['task', 'facility', 'stock', 'checked_by', 'resolved_by']
    fieldsets = (
        ('基本信息', {
            'fields': ('task', 'line_number', 'source_type', 'facility', 'stock')
        }),
        ('资产信息', {
            'fields': ('asset_code', 'name', 'specification')
        }),
        ('账面信息', {
            'fields': ('book_quantity', 'book_condition', 'book_location')
        }),
        ('实际信息', {
            'fields': ('actual_quantity', 'actual_condition', 'actual_location')
        }),
        ('差异信息', {
            'fields': ('quantity_difference', 'condition_difference', 'check_result')
        }),
        ('盘点信息', {
            'fields': ('is_checked', 'checked_by', 'checked_at', 'check_remarks', 'photo')
        }),
        ('处理信息', {
            'fields': ('is_resolved', 'resolved_by', 'resolved_at', 'resolution_remarks')
        }),
    )


@admin.register(InventoryCheckDiscrepancy)
class InventoryCheckDiscrepancyAdmin(admin.ModelAdmin):
    list_display = [
        'task', 'check_record', 'discrepancy_type', 'severity', 'status',
        'asset_code', 'name', 'quantity_difference', 'estimated_loss',
        'root_cause', 'responsible_person',
        'handling_measures', 'deadline', 'handled_by', 'handled_at',
        'is_verified', 'verified_by', 'created_at'
    ]
    list_filter = [
        'discrepancy_type', 'severity', 'status', 'is_verified', 'created_at'
    ]
    search_fields = [
        'asset_code', 'name', 'task__task_code', 'root_cause',
        'responsible_person__username', 'handled_by__username'
    ]
    raw_id_fields = [
        'task', 'check_record', 'responsible_person', 'handled_by', 'verified_by'
    ]
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('task', 'check_record')
        }),
        ('资产信息', {
            'fields': ('asset_code', 'name')
        }),
        ('差异信息', {
            'fields': (
                'discrepancy_type', 'severity', 'status',
                'book_value', 'actual_value', 'difference',
                'quantity_difference', 'estimated_loss'
            )
        }),
        ('原因信息', {
            'fields': ('root_cause', 'responsible_person')
        }),
        ('处理信息', {
            'fields': (
                'handling_measures', 'deadline', 'handled_by', 'handled_at', 'handling_result'
            )
        }),
        ('验证信息', {
            'fields': ('is_verified', 'verified_by')
        }),
        ('其他信息', {
            'fields': ('remarks',)
        }),
    )


@admin.register(InventoryCheckReport)
class InventoryCheckReportAdmin(admin.ModelAdmin):
    list_display = [
        'report_code', 'plan', 'task', 'report_type',
        'year', 'period', 'area',
        'total_assets', 'checked_assets', 'normal_assets', 'abnormal_assets',
        'surplus_count', 'surplus_amount', 'deficit_count', 'deficit_amount',
        'check_rate', 'accuracy_rate',
        'generated_by', 'generated_at',
        'is_approved', 'approved_by', 'approved_at'
    ]
    list_filter = [
        'report_type', 'year', 'is_approved', 'generated_at', 'area'
    ]
    search_fields = [
        'report_code', 'plan__title', 'task__task_code',
        'summary', 'problems', 'suggestions',
        'generated_by__username', 'approved_by__username'
    ]
    readonly_fields = ['report_code']
    ordering = ['-created_at']
    raw_id_fields = ['plan', 'task', 'area', 'generated_by', 'approved_by']
    date_hierarchy = 'generated_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('report_code', 'plan', 'task', 'report_type')
        }),
        ('时间范围', {
            'fields': ('year', 'period', 'area')
        }),
        ('统计信息', {
            'fields': (
                'total_assets', 'checked_assets', 'normal_assets', 'abnormal_assets',
                'surplus_count', 'surplus_amount', 'deficit_count', 'deficit_amount',
                'check_rate', 'accuracy_rate'
            )
        }),
        ('报告内容', {
            'fields': ('summary', 'problems', 'suggestions')
        }),
        ('生成信息', {
            'fields': ('generated_by', 'generated_at')
        }),
        ('审批信息', {
            'fields': ('is_approved', 'approved_by', 'approved_at')
        }),
    )
