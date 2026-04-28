from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.core.models import TimeStampedModel, StatusMixin, FacilityCategory, Supplier
from apps.users.models import Area


class PurchaseRequest(TimeStampedModel, StatusMixin):
    class Priority(models.TextChoices):
        LOW = 'low', _('低')
        MEDIUM = 'medium', _('中')
        HIGH = 'high', _('高')
        URGENT = 'urgent', _('紧急')

    request_code = models.CharField(_('申请单号'), max_length=50, unique=True, blank=True)
    title = models.CharField(_('申请标题'), max_length=200)
    description = models.TextField(_('申请说明'), blank=True, null=True)
    
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='purchase_requests',
        verbose_name=_('申请人')
    )
    department = models.ForeignKey(
        'users.Department',
        on_delete=models.SET_NULL,
        related_name='purchase_requests',
        verbose_name=_('申请部门'),
        blank=True,
        null=True
    )
    area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='purchase_requests',
        verbose_name=_('所属区域'),
        blank=True,
        null=True
    )
    
    priority = models.CharField(
        _('优先级'),
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )
    
    expected_date = models.DateField(_('期望到货日期'), blank=True, null=True)
    budget_year = models.PositiveIntegerField(_('预算年度'))
    
    total_amount = models.DecimalField(_('总金额'), max_digits=14, decimal_places=2, default=0)
    is_over_budget = models.BooleanField(_('是否超预算'), default=False)
    
    rejection_reason = models.TextField(_('拒绝原因'), blank=True, null=True)
    approval_remarks = models.TextField(_('审批备注'), blank=True, null=True)
    
    class Meta:
        verbose_name = _('采购申请')
        verbose_name_plural = _('采购申请')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.request_code} - {self.title}'

    def save(self, *args, **kwargs):
        if not self.request_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'PR' + today.strftime('%Y%m%d')
            count = PurchaseRequest.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.request_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)

    @property
    def total_amount_display(self):
        return f'¥{self.total_amount:,.2f}'


class PurchaseItem(models.Model):
    purchase_request = models.ForeignKey(
        PurchaseRequest,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name=_('关联采购申请')
    )
    line_number = models.PositiveIntegerField(_('行号'))
    
    category = models.ForeignKey(
        FacilityCategory,
        on_delete=models.PROTECT,
        related_name='purchase_items',
        verbose_name=_('物资分类')
    )
    name = models.CharField(_('物资名称'), max_length=200)
    specification = models.CharField(_('规格型号'), max_length=200, blank=True, null=True)
    brand = models.CharField(_('品牌'), max_length=100, blank=True, null=True)
    
    quantity = models.PositiveIntegerField(_('数量'), default=1)
    unit = models.CharField(_('单位'), max_length=20, default='台')
    unit_price = models.DecimalField(_('单价'), max_digits=12, decimal_places=2)
    
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.SET_NULL,
        related_name='purchase_items',
        verbose_name=_('推荐供应商'),
        blank=True,
        null=True
    )
    
    purpose = models.TextField(_('采购用途'), blank=True, null=True)
    remarks = models.TextField(_('备注'), blank=True, null=True)
    
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('采购明细')
        verbose_name_plural = _('采购明细')
        ordering = ['line_number']

    def __str__(self):
        return f'{self.name} x {self.quantity}'

    @property
    def subtotal(self):
        return self.quantity * self.unit_price

    @property
    def subtotal_display(self):
        return f'¥{self.subtotal:,.2f}'


class PurchaseOrder(TimeStampedModel, StatusMixin):
    order_code = models.CharField(_('订单编号'), max_length=50, unique=True, blank=True)
    purchase_request = models.ForeignKey(
        PurchaseRequest,
        on_delete=models.PROTECT,
        related_name='purchase_orders',
        verbose_name=_('关联采购申请')
    )
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.PROTECT,
        related_name='purchase_orders',
        verbose_name=_('供应商')
    )
    
    contact_person = models.CharField(_('联系人'), max_length=100, blank=True, null=True)
    contact_phone = models.CharField(_('联系电话'), max_length=20, blank=True, null=True)
    
    order_date = models.DateField(_('下单日期'))
    expected_delivery_date = models.DateField(_('预计到货日期'), blank=True, null=True)
    actual_delivery_date = models.DateField(_('实际到货日期'), blank=True, null=True)
    
    total_amount = models.DecimalField(_('订单总金额'), max_digits=14, decimal_places=2)
    tax_amount = models.DecimalField(_('税额'), max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(_('优惠金额'), max_digits=12, decimal_places=2, default=0)
    
    delivery_address = models.CharField(_('收货地址'), max_length=500)
    receiver = models.CharField(_('收货人'), max_length=100)
    receiver_phone = models.CharField(_('联系电话'), max_length=20)
    
    remarks = models.TextField(_('备注'), blank=True, null=True)
    attachment = models.FileField(_('合同附件'), upload_to='purchase_orders/', blank=True, null=True)
    
    is_delivered = models.BooleanField(_('是否已到货'), default=False)
    is_invoiced = models.BooleanField(_('是否已开票'), default=False)
    is_paid = models.BooleanField(_('是否已付款'), default=False)
    
    class Meta:
        verbose_name = _('采购订单')
        verbose_name_plural = _('采购订单')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.order_code} - {self.supplier.name}'

    def save(self, *args, **kwargs):
        if not self.order_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'PO' + today.strftime('%Y%m%d')
            count = PurchaseOrder.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.order_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)
