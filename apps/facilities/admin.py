from django.contrib import admin
from .models import Facility, FacilityAttachment


class FacilityAttachmentInline(admin.TabularInline):
    model = FacilityAttachment
    extra = 0
    readonly_fields = ['created_at', 'created_by']


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = [
        'asset_code', 'name', 'category', 'brand', 'model',
        'area', 'responsible_person', 'condition', 'usage_status',
        'purchase_date', 'maintenance_count', 'is_active'
    ]
    list_filter = [
        'category', 'condition', 'usage_status', 'is_active',
        'is_scrapped', 'area'
    ]
    search_fields = ['asset_code', 'name', 'brand', 'model', 'serial_number']
    readonly_fields = ['asset_code', 'maintenance_count', 'repair_count']
    ordering = ['-created_at']
    inlines = [FacilityAttachmentInline]
    raw_id_fields = ['category', 'area', 'responsible_person', 'supplier']
    fieldsets = (
        ('基本信息', {
            'fields': ('asset_code', 'name', 'category', 'is_active', 'is_scrapped')
        }),
        ('规格型号', {
            'fields': ('specification', 'brand', 'model', 'serial_number')
        }),
        ('采购信息', {
            'fields': ('purchase_date', 'purchase_price', 'supplier')
        }),
        ('位置信息', {
            'fields': ('area', 'location', 'responsible_person')
        }),
        ('状态信息', {
            'fields': ('condition', 'usage_status')
        }),
        ('使用年限', {
            'fields': ('expected_lifespan_years', 'last_maintenance_date', 'maintenance_count', 'repair_count')
        }),
        ('其他信息', {
            'fields': ('description', 'image', 'qr_code')
        }),
    )


@admin.register(FacilityAttachment)
class FacilityAttachmentAdmin(admin.ModelAdmin):
    list_display = ['facility', 'name', 'file', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'facility__name', 'facility__asset_code']
    raw_id_fields = ['facility']
