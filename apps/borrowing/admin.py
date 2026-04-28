from django.contrib import admin
from .models import BorrowRequest, BorrowItem, BorrowHistory


class BorrowItemInline(admin.TabularInline):
    model = BorrowItem
    extra = 0
    raw_id_fields = ['facility', 'stock']


@admin.register(BorrowRequest)
class BorrowRequestAdmin(admin.ModelAdmin):
    list_display = [
        'request_code', 'title', 'borrow_type', 'requester',
        'department', 'source_area', 'target_area',
        'status', 'urgency', 'borrow_date', 'expected_return_date',
        'actual_return_date', 'is_returned', 'is_overdue'
    ]
    list_filter = [
        'borrow_type', 'status', 'urgency', 'is_returned',
        'borrow_date', 'expected_return_date', 'created_at'
    ]
    search_fields = [
        'request_code', 'title', 'requester__username',
        'requester__first_name', 'purpose'
    ]
    readonly_fields = ['request_code', 'is_overdue']
    ordering = ['-created_at']
    inlines = [BorrowItemInline]
    raw_id_fields = [
        'requester', 'department', 'source_area', 'target_area'
    ]
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('request_code', 'title', 'borrow_type', 'urgency')
        }),
        ('申请信息', {
            'fields': ('requester', 'department')
        }),
        ('借用信息', {
            'fields': (
                'source_area', 'target_area', 'usage_location',
                'contact_person', 'contact_phone', 'purpose'
            )
        }),
        ('时间信息', {
            'fields': (
                'borrow_date', 'expected_return_date',
                'actual_return_date', 'is_returned'
            )
        }),
        ('状态信息', {
            'fields': ('status', 'remarks', 'rejection_reason', 'approval_remarks', 'return_remarks')
        }),
    )


@admin.register(BorrowItem)
class BorrowItemAdmin(admin.ModelAdmin):
    list_display = [
        'borrow_request', 'line_number', 'source_type',
        'name', 'specification', 'asset_code', 'quantity', 'unit',
        'borrow_condition', 'return_condition'
    ]
    list_filter = ['source_type', 'borrow_condition', 'return_condition']
    search_fields = [
        'name', 'asset_code', 'borrow_request__request_code'
    ]
    raw_id_fields = ['borrow_request', 'facility', 'stock']


@admin.register(BorrowHistory)
class BorrowHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'facility', 'action_type', 'from_area', 'to_area',
        'borrow_date', 'return_date', 'expected_return_date',
        'operator', 'created_at'
    ]
    list_filter = ['action_type', 'borrow_date', 'created_at']
    search_fields = [
        'facility__name', 'facility__asset_code', 'operator__username'
    ]
    raw_id_fields = [
        'facility', 'borrow_request', 'from_area', 'to_area', 'operator'
    ]
    date_hierarchy = 'created_at'
