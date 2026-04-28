from django.contrib import admin
from .models import BudgetType, AreaBudget, CategoryBudget, BudgetAdjustment, BudgetTransaction, BudgetWarning


class CategoryBudgetInline(admin.TabularInline):
    model = CategoryBudget
    extra = 0
    raw_id_fields = ['category']


@admin.register(BudgetType)
class BudgetTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'description', 'is_active', 'sort_order', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'code', 'description']
    ordering = ['sort_order', 'code']


@admin.register(AreaBudget)
class AreaBudgetAdmin(admin.ModelAdmin):
    list_display = [
        'area', 'budget_type', 'year', 'period',
        'total_amount', 'allocated_amount', 'used_amount', 'frozen_amount',
        'remaining_amount', 'utilization_percentage',
        'is_warning', 'is_critical', 'is_over_budget', 'is_active'
    ]
    list_filter = ['budget_type', 'year', 'is_active', 'area']
    search_fields = ['area__name', 'budget_type__name', 'description']
    readonly_fields = [
        'remaining_amount', 'available_amount', 'utilization_percentage',
        'allocation_percentage', 'is_warning', 'is_critical', 'is_over_budget'
    ]
    ordering = ['-year', 'area', 'budget_type']
    inlines = [CategoryBudgetInline]
    raw_id_fields = ['area', 'budget_type']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('area', 'budget_type', 'year', 'period', 'is_active')
        }),
        ('金额信息', {
            'fields': ('total_amount', 'allocated_amount', 'used_amount', 'frozen_amount')
        }),
        ('计算字段', {
            'fields': ('remaining_amount', 'available_amount', 'utilization_percentage', 'allocation_percentage')
        }),
        ('预警设置', {
            'fields': ('warning_threshold', 'critical_threshold')
        }),
        ('预警状态', {
            'fields': ('is_warning', 'is_critical', 'is_over_budget')
        }),
        ('其他信息', {
            'fields': ('description',)
        }),
    )


@admin.register(CategoryBudget)
class CategoryBudgetAdmin(admin.ModelAdmin):
    list_display = [
        'area_budget', 'category', 'total_amount', 'used_amount', 'frozen_amount',
        'remaining_amount', 'utilization_percentage', 'is_warning', 'is_active'
    ]
    list_filter = ['is_active']
    search_fields = ['area_budget__area__name', 'category__name']
    readonly_fields = ['remaining_amount', 'utilization_percentage', 'is_warning']
    raw_id_fields = ['area_budget', 'category']


@admin.register(BudgetAdjustment)
class BudgetAdjustmentAdmin(admin.ModelAdmin):
    list_display = [
        'adjustment_code', 'adjustment_type', 'amount',
        'source_area_budget', 'target_area_budget',
        'requester', 'status', 'created_at'
    ]
    list_filter = ['adjustment_type', 'status', 'created_at']
    search_fields = [
        'adjustment_code', 'reason', 'requester__username',
        'source_area_budget__area__name', 'target_area_budget__area__name'
    ]
    readonly_fields = ['adjustment_code']
    ordering = ['-created_at']
    raw_id_fields = ['source_area_budget', 'target_area_budget', 'requester']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('adjustment_code', 'adjustment_type')
        }),
        ('调整信息', {
            'fields': ('source_area_budget', 'target_area_budget', 'amount')
        }),
        ('申请信息', {
            'fields': ('requester', 'reason', 'attachment')
        }),
        ('状态信息', {
            'fields': ('status', 'rejection_reason', 'approval_remarks')
        }),
    )


@admin.register(BudgetTransaction)
class BudgetTransactionAdmin(admin.ModelAdmin):
    list_display = [
        'transaction_code', 'transaction_type', 'area_budget', 'category_budget',
        'amount', 'is_debit', 'description', 'operator', 'created_at'
    ]
    list_filter = ['transaction_type', 'is_debit', 'created_at']
    search_fields = [
        'transaction_code', 'description', 'operator__username',
        'area_budget__area__name'
    ]
    readonly_fields = ['transaction_code']
    ordering = ['-created_at']
    raw_id_fields = ['area_budget', 'category_budget', 'operator']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('transaction_code', 'transaction_type')
        }),
        ('关联预算', {
            'fields': ('area_budget', 'category_budget')
        }),
        ('交易信息', {
            'fields': ('amount', 'is_debit', 'related_model', 'related_id', 'description', 'operator')
        }),
        ('余额信息', {
            'fields': ('before_amount', 'after_amount')
        }),
    )


@admin.register(BudgetWarning)
class BudgetWarningAdmin(admin.ModelAdmin):
    list_display = [
        'area_budget', 'category_budget', 'warning_level',
        'utilization_percentage', 'threshold', 'is_read',
        'is_handled', 'handled_by', 'handled_at', 'created_at'
    ]
    list_filter = ['warning_level', 'is_read', 'is_handled', 'created_at']
    search_fields = [
        'area_budget__area__name', 'message', 'handled_by__username'
    ]
    raw_id_fields = ['area_budget', 'category_budget', 'handled_by']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('area_budget', 'category_budget', 'warning_level')
        }),
        ('预警信息', {
            'fields': ('message', 'utilization_percentage', 'threshold')
        }),
        ('关联信息', {
            'fields': ('related_model', 'related_id', 'trigger_date', 'due_date', 'count')
        }),
        ('处理信息', {
            'fields': ('is_read', 'is_handled', 'handled_by', 'handled_at', 'handling_remarks')
        }),
        ('通知信息', {
            'fields': ('is_sent', 'sent_at')
        }),
    )
