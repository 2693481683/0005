from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.core.models import TimeStampedModel, StatusMixin, FacilityCategory, Supplier
from apps.procurement.models import PurchaseOrder


class Warehouse(models.Model):
    name = models.CharField(_('仓库名称'), max_length=100)
    code = models.CharField(_('仓库代码'), max_length=50, unique=True)
    location = models.CharField(_('具体位置'), max_length=200, blank=True, null=True)
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='managed_warehouses',
        verbose_name=_('仓库管理员'),
        blank=True,
        null=True
    )
    description = models.TextField(_('描述'), blank=True, null=True)
    is_active = models.BooleanField(_('是否启用'), default=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('仓库')
        verbose_name_plural = _('仓库')
        ordering = ['code']

    def __str__(self):
        return self.name


class InventoryRecord(TimeStampedModel, StatusMixin):
    class Type(models.TextChoices):
        PURCHASE_IN = 'purchase_in', _('采购入库')
        RETURN_IN = 'return_in', _('归还入库')
        TRANSFER_IN = 'transfer_in', _('调拨入库')
        OTHER_IN = 'other_in', _('其他入库')
        BORROW_OUT = 'borrow_out', _('借用出库')
        TRANSFER_OUT = 'transfer_out', _('调拨出库')
        SCRAP_OUT = 'scrap_out', _('报废出库')
        OTHER_OUT = 'other_out', _('其他出库')

    record_code = models.CharField(_('记录编号'), max_length=50, unique=True, blank=True)
    record_type = models.CharField(
        _('记录类型'),
        max_length=20,
        choices=Type.choices
    )
    
    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.SET_NULL,
        related_name='inventory_records',
        verbose_name=_('关联采购订单'),
        blank=True,
        null=True
    )
    
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        related_name='inventory_records',
        verbose_name=_('仓库')
    )
    
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='inventory_records',
        verbose_name=_('经办人')
    )
    
    operation_date = models.DateField(_('操作日期'))
    description = models.TextField(_('描述'), blank=True, null=True)
    attachment = models.FileField(_('附件'), upload_to='inventory/', blank=True, null=True)
    
    class Meta:
        verbose_name = _('入库记录')
        verbose_name_plural = _('入库记录')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.record_code} - {self.get_record_type_display()}'

    def save(self, *args, **kwargs):
        if not self.record_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'IR' + today.strftime('%Y%m%d')
            count = InventoryRecord.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.record_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)

    @property
    def is_inbound(self):
        return self.record_type in [
            self.Type.PURCHASE_IN,
            self.Type.RETURN_IN,
            self.Type.TRANSFER_IN,
            self.Type.OTHER_IN
        ]

    @property
    def is_outbound(self):
        return not self.is_inbound


class InventoryItem(models.Model):
    inventory_record = models.ForeignKey(
        InventoryRecord,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name=_('关联入库记录')
    )
    line_number = models.PositiveIntegerField(_('行号'))
    
    category = models.ForeignKey(
        FacilityCategory,
        on_delete=models.PROTECT,
        related_name='inventory_items',
        verbose_name=_('物资分类')
    )
    name = models.CharField(_('物资名称'), max_length=200)
    specification = models.CharField(_('规格型号'), max_length=200, blank=True, null=True)
    brand = models.CharField(_('品牌'), max_length=100, blank=True, null=True)
    
    quantity = models.PositiveIntegerField(_('数量'), default=1)
    unit = models.CharField(_('单位'), max_length=20, default='台')
    unit_price = models.DecimalField(_('单价'), max_digits=12, decimal_places=2, default=0)
    
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.SET_NULL,
        related_name='inventory_items',
        verbose_name=_('供应商'),
        blank=True,
        null=True
    )
    
    batch_number = models.CharField(_('批次号'), max_length=50, blank=True, null=True)
    production_date = models.DateField(_('生产日期'), blank=True, null=True)
    warranty_months = models.PositiveIntegerField(_('保修期限(月)'), blank=True, null=True)
    
    location_in_warehouse = models.CharField(_('库位'), max_length=100, blank=True, null=True)
    remarks = models.TextField(_('备注'), blank=True, null=True)
    
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('入库明细')
        verbose_name_plural = _('入库明细')
        ordering = ['line_number']

    def __str__(self):
        return f'{self.name} x {self.quantity}'

    @property
    def subtotal(self):
        return self.quantity * self.unit_price


class Stock(models.Model):
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        related_name='stocks',
        verbose_name=_('仓库')
    )
    category = models.ForeignKey(
        FacilityCategory,
        on_delete=models.PROTECT,
        related_name='stocks',
        verbose_name=_('物资分类')
    )
    
    name = models.CharField(_('物资名称'), max_length=200)
    specification = models.CharField(_('规格型号'), max_length=200, blank=True, null=True)
    brand = models.CharField(_('品牌'), max_length=100, blank=True, null=True)
    
    quantity = models.PositiveIntegerField(_('库存数量'), default=0)
    unit = models.CharField(_('单位'), max_length=20, default='台')
    unit_price = models.DecimalField(_('单价'), max_digits=12, decimal_places=2, default=0)
    
    minimum_stock = models.PositiveIntegerField(_('最低库存'), default=0)
    location_in_warehouse = models.CharField(_('库位'), max_length=100, blank=True, null=True)
    
    last_inbound_date = models.DateField(_('最后入库日期'), blank=True, null=True)
    last_outbound_date = models.DateField(_('最后出库日期'), blank=True, null=True)
    
    is_active = models.BooleanField(_('是否启用'), default=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('库存')
        verbose_name_plural = _('库存')
        unique_together = ['warehouse', 'name', 'specification']
        ordering = ['category', 'name']

    def __str__(self):
        return f'{self.name} ({self.warehouse.name}) - {self.quantity}'

    @property
    def is_low_stock(self):
        return self.quantity <= self.minimum_stock

    @property
    def total_value(self):
        return self.quantity * self.unit_price
