from django.contrib import admin
from .models import DisposalReason, DisposalMethod, DisposalRequest, DisposalItem, DisposalHistory


class DisposalItemInline(admin.TabularInline):
    model = DisposalItem
    extra = 0
    raw_id_fields = ['facility']


class DisposalHistoryInline(admin.TabularInline):
    model = DisposalHistory
    extra = 0
    raw_id_fields = ['operator']


@admin.register(DisposalReason)
class DisposalReasonAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'description', 'is_active', 'sort_order', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'code', 'description']
    ordering = ['sort_order', 'code']


@admin.register(DisposalMethod)
class DisposalMethodAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'description', 'is_active', 'sort_order', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'code', 'description']
    ordering = ['sort_order', 'code']


@admin.register(DisposalRequest)
class DisposalRequestAdmin(admin.ModelAdmin):
    list_display = [
        'request_code', 'title', 'requester', 'department', 'area',
        'disposal_type', 'disposal_reason', 'disposal_method',
        'status', 'estimated_value', 'actual_value',
        'expected_date', 'actual_date', 'created_at'
    ]
    list_filter = [
        'disposal_type', 'disposal_reason', 'disposal_method',
        'status', 'is_obsolete', 'created_at'
    ]
    search_fields = [
        'request_code', 'title', 'requester__username',
        'reason_description', 'current_condition'
    ]
    readonly_fields = ['request_code']
    ordering = ['-created_at']
    inlines = [DisposalItemInline]
    raw_id_fields = [
        'requester', 'department', 'area', 'disposal_reason', 'disposal_method'
    ]
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('request_code', 'title')
        }),
        ('申请信息', {
            'fields': ('requester', 'department', 'area')
        }),
        ('处置信息', {
            'fields': (
                'disposal_type', 'disposal_reason', 'disposal_method',
                'reason_description', 'current_condition'
            )
        }),
        ('价值信息', {
            'fields': (
                'estimated_value', 'actual_value', 'service_years',
                'expected_lifespan', 'is_obsolete'
            )
        }),
        ('受让方信息', {
            'fields': ('buyer', 'contact_person', 'contact_phone')
        }),
        ('时间信息', {
            'fields': ('expected_date', 'actual_date')
        }),
        ('状态信息', {
            'fields': ('status', 'remarks', 'rejection_reason', 'approval_remarks')
        }),
    )


@admin.register(DisposalItem)
class DisposalItemAdmin(admin.ModelAdmin):
    list_display = [
        'disposal_request', 'line_number', 'asset_code', 'name',
        'specification', 'current_condition', 'purchase_price',
        'estimated_value', 'actual_value', 'service_years'
    ]
    list_filter = ['current_condition']
    search_fields = [
        'asset_code', 'name', 'disposal_request__request_code'
    ]
    raw_id_fields = ['disposal_request', 'facility']
    readonly_fields = ['net_value']


@admin.register(DisposalHistory)
class DisposalHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'disposal_request', 'action_type', 'operator',
        'before_status', 'after_status', 'created_at'
    ]
    list_filter = ['action_type', 'created_at']
    search_fields = [
        'disposal_request__request_code', 'disposal_request__title',
        'operator__username', 'description'
    ]
    raw_id_fields = ['disposal_request', 'operator']
    date_hierarchy = 'created_at'
