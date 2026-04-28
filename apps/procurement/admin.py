from django.contrib import admin
from .models import PurchaseRequest, PurchaseItem, PurchaseOrder


class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 0
    raw_id_fields = ['category', 'supplier']


@admin.register(PurchaseRequest)
class PurchaseRequestAdmin(admin.ModelAdmin):
    list_display = [
        'request_code', 'title', 'requester', 'department', 'area',
        'status', 'priority', 'total_amount', 'budget_year', 'created_at'
    ]
    list_filter = ['status', 'priority', 'budget_year', 'is_over_budget', 'created_at']
    search_fields = ['request_code', 'title', 'requester__username', 'requester__first_name']
    readonly_fields = ['request_code', 'total_amount', 'is_over_budget']
    ordering = ['-created_at']
    inlines = [PurchaseItemInline]
    raw_id_fields = ['requester', 'department', 'area']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('request_code', 'title', 'description')
        }),
        ('申请信息', {
            'fields': ('requester', 'department', 'area', 'priority')
        }),
        ('预算信息', {
            'fields': ('total_amount', 'budget_year', 'is_over_budget', 'expected_date')
        }),
        ('状态信息', {
            'fields': ('status', 'rejection_reason', 'approval_remarks')
        }),
    )


@admin.register(PurchaseItem)
class PurchaseItemAdmin(admin.ModelAdmin):
    list_display = [
        'purchase_request', 'line_number', 'name', 'category',
        'quantity', 'unit', 'unit_price', 'subtotal'
    ]
    list_filter = ['category']
    search_fields = ['name', 'purchase_request__request_code', 'purchase_request__title']
    raw_id_fields = ['purchase_request', 'category', 'supplier']
    readonly_fields = ['subtotal']


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = [
        'order_code', 'purchase_request', 'supplier', 'order_date',
        'expected_delivery_date', 'total_amount', 'status',
        'is_delivered', 'is_invoiced', 'is_paid'
    ]
    list_filter = [
        'status', 'is_delivered', 'is_invoiced', 'is_paid',
        'order_date', 'expected_delivery_date'
    ]
    search_fields = ['order_code', 'purchase_request__request_code', 'supplier__name']
    readonly_fields = ['order_code']
    ordering = ['-created_at']
    raw_id_fields = ['purchase_request', 'supplier']
    date_hierarchy = 'order_date'
