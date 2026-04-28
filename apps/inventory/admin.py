from django.contrib import admin
from .models import Warehouse, InventoryRecord, InventoryItem, Stock


class InventoryItemInline(admin.TabularInline):
    model = InventoryItem
    extra = 0
    raw_id_fields = ['category', 'supplier']


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'location', 'manager', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'code', 'location']
    raw_id_fields = ['manager']
    ordering = ['code']


@admin.register(InventoryRecord)
class InventoryRecordAdmin(admin.ModelAdmin):
    list_display = [
        'record_code', 'record_type', 'warehouse', 'operator',
        'operation_date', 'status', 'created_at'
    ]
    list_filter = ['record_type', 'status', 'operation_date', 'created_at']
    search_fields = ['record_code', 'operator__username', 'operator__first_name']
    readonly_fields = ['record_code']
    ordering = ['-created_at']
    inlines = [InventoryItemInline]
    raw_id_fields = ['warehouse', 'operator', 'purchase_order']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('record_code', 'record_type', 'purchase_order')
        }),
        ('操作信息', {
            'fields': ('warehouse', 'operator', 'operation_date')
        }),
        ('状态信息', {
            'fields': ('status', 'description', 'attachment')
        }),
    )


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = [
        'inventory_record', 'line_number', 'name', 'category',
        'quantity', 'unit', 'unit_price', 'batch_number'
    ]
    list_filter = ['category']
    search_fields = ['name', 'batch_number', 'inventory_record__record_code']
    raw_id_fields = ['inventory_record', 'category', 'supplier']


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = [
        'warehouse', 'name', 'specification', 'brand',
        'quantity', 'unit', 'unit_price', 'total_value',
        'is_low_stock', 'is_active'
    ]
    list_filter = ['warehouse', 'category', 'is_active']
    search_fields = ['name', 'specification', 'brand']
    readonly_fields = ['total_value']
    ordering = ['warehouse', 'category', 'name']
    raw_id_fields = ['warehouse', 'category']
    fieldsets = (
        ('基本信息', {
            'fields': ('warehouse', 'category', 'is_active')
        }),
        ('物资信息', {
            'fields': ('name', 'specification', 'brand', 'unit', 'unit_price')
        }),
        ('库存信息', {
            'fields': ('quantity', 'minimum_stock', 'location_in_warehouse', 'total_value')
        }),
        ('记录信息', {
            'fields': ('last_inbound_date', 'last_outbound_date')
        }),
    )
