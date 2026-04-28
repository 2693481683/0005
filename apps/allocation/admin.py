from django.contrib import admin
from .models import AllocationRequest, AllocationItem, AllocationHistory


class AllocationItemInline(admin.TabularInline):
    model = AllocationItem
    extra = 0
    raw_id_fields = ['facility', 'stock']


@admin.register(AllocationRequest)
class AllocationRequestAdmin(admin.ModelAdmin):
    list_display = [
        'request_code', 'title', 'allocation_type', 'requester',
        'department', 'target_area', 'source_area',
        'status', 'expected_date', 'actual_date', 'created_at'
    ]
    list_filter = ['allocation_type', 'status', 'target_area', 'created_at']
    search_fields = ['request_code', 'title', 'requester__username', 'requester__first_name']
    readonly_fields = ['request_code']
    ordering = ['-created_at']
    inlines = [AllocationItemInline]
    raw_id_fields = [
        'requester', 'department', 'target_area', 'source_area',
        'responsible_person'
    ]
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('request_code', 'title', 'allocation_type')
        }),
        ('申请信息', {
            'fields': ('requester', 'department')
        }),
        ('分配信息', {
            'fields': (
                'target_area', 'target_location', 'responsible_person',
                'source_area', 'expected_date', 'actual_date'
            )
        }),
        ('状态信息', {
            'fields': ('status', 'reason', 'remarks', 'rejection_reason')
        }),
    )


@admin.register(AllocationItem)
class AllocationItemAdmin(admin.ModelAdmin):
    list_display = [
        'allocation_request', 'line_number', 'source_type',
        'name', 'specification', 'quantity', 'unit'
    ]
    list_filter = ['source_type']
    search_fields = ['name', 'allocation_request__request_code']
    raw_id_fields = ['allocation_request', 'facility', 'stock']


@admin.register(AllocationHistory)
class AllocationHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'facility', 'action_type', 'from_area', 'to_area',
        'from_responsible', 'to_responsible', 'operator', 'created_at'
    ]
    list_filter = ['action_type', 'created_at']
    search_fields = ['facility__name', 'facility__asset_code', 'operator__username']
    raw_id_fields = [
        'facility', 'from_area', 'to_area',
        'from_responsible', 'to_responsible',
        'allocation_request', 'operator'
    ]
    date_hierarchy = 'created_at'
