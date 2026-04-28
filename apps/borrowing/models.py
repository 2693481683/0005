from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.core.models import TimeStampedModel, StatusMixin
from apps.facilities.models import Facility
from apps.inventory.models import Stock
from apps.users.models import Area, Department


class BorrowRequest(TimeStampedModel, StatusMixin):
    class BorrowType(models.TextChoices):
        TEMPORARY = 'temporary', _('临时借用')
        TRANSFER = 'transfer', _('永久调拨')

    class Urgency(models.TextChoices):
        LOW = 'low', _('低')
        MEDIUM = 'medium', _('中')
        HIGH = 'high', _('高')
        URGENT = 'urgent', _('紧急')

    request_code = models.CharField(_('申请单号'), max_length=50, unique=True, blank=True)
    title = models.CharField(_('申请标题'), max_length=200)
    
    borrow_type = models.CharField(
        _('借用类型'),
        max_length=20,
        choices=BorrowType.choices,
        default=BorrowType.TEMPORARY
    )
    
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='borrow_requests',
        verbose_name=_('申请人')
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        related_name='borrow_requests',
        verbose_name=_('申请部门'),
        blank=True,
        null=True
    )
    
    source_area = models.ForeignKey(
        Area,
        on_delete=models.PROTECT,
        related_name='borrow_requests_source',
        verbose_name=_('借出区域')
    )
    target_area = models.ForeignKey(
        Area,
        on_delete=models.PROTECT,
        related_name='borrow_requests_target',
        verbose_name=_('借入区域')
    )
    
    urgency = models.CharField(
        _('紧急程度'),
        max_length=20,
        choices=Urgency.choices,
        default=Urgency.MEDIUM
    )
    
    borrow_date = models.DateField(_('借用日期'))
    expected_return_date = models.DateField(_('预计归还日期'), blank=True, null=True)
    actual_return_date = models.DateField(_('实际归还日期'), blank=True, null=True)
    
    purpose = models.TextField(_('借用用途'))
    usage_location = models.CharField(_('使用地点'), max_length=200, blank=True, null=True)
    contact_person = models.CharField(_('联系人'), max_length=100, blank=True, null=True)
    contact_phone = models.CharField(_('联系电话'), max_length=20, blank=True, null=True)
    
    remarks = models.TextField(_('备注'), blank=True, null=True)
    rejection_reason = models.TextField(_('拒绝原因'), blank=True, null=True)
    approval_remarks = models.TextField(_('审批备注'), blank=True, null=True)
    
    is_returned = models.BooleanField(_('是否已归还'), default=False)
    return_remarks = models.TextField(_('归还备注'), blank=True, null=True)

    class Meta:
        verbose_name = _('借用调拨申请')
        verbose_name_plural = _('借用调拨申请')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.request_code} - {self.title}'

    def save(self, *args, **kwargs):
        if not self.request_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'BR' + today.strftime('%Y%m%d')
            count = BorrowRequest.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.request_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        from django.utils import timezone
        today = timezone.now().date()
        if self.expected_return_date and not self.is_returned:
            return today > self.expected_return_date
        return False


class BorrowItem(models.Model):
    class ConditionCheck(models.TextChoices):
        GOOD = 'good', _('完好')
        MINOR_DAMAGE = 'minor', _('轻微损坏')
        SIGNIFICANT_DAMAGE = 'significant', _('严重损坏')
        LOST = 'lost', _('丢失')

    borrow_request = models.ForeignKey(
        BorrowRequest,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name=_('关联借用申请')
    )
    line_number = models.PositiveIntegerField(_('行号'))
    
    source_type = models.CharField(_('来源类型'), max_length=20, choices=[
        ('facility', _('在用设施')),
        ('stock', _('库存物资')),
    ])
    
    facility = models.ForeignKey(
        Facility,
        on_delete=models.SET_NULL,
        related_name='borrow_items',
        verbose_name=_('设施'),
        blank=True,
        null=True
    )
    stock = models.ForeignKey(
        Stock,
        on_delete=models.SET_NULL,
        related_name='borrow_items',
        verbose_name=_('库存物资'),
        blank=True,
        null=True
    )
    
    name = models.CharField(_('名称'), max_length=200)
    specification = models.CharField(_('规格型号'), max_length=200, blank=True, null=True)
    asset_code = models.CharField(_('资产编号'), max_length=50, blank=True, null=True)
    
    quantity = models.PositiveIntegerField(_('数量'), default=1)
    unit = models.CharField(_('单位'), max_length=20, default='台')
    
    borrow_condition = models.CharField(
        _('借出时状况'),
        max_length=20,
        choices=ConditionCheck.choices,
        default=ConditionCheck.GOOD
    )
    return_condition = models.CharField(
        _('归还时状况'),
        max_length=20,
        choices=ConditionCheck.choices,
        blank=True,
        null=True
    )
    
    remarks = models.TextField(_('备注'), blank=True, null=True)
    return_remarks = models.TextField(_('归还备注'), blank=True, null=True)
    
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('借用明细')
        verbose_name_plural = _('借用明细')
        ordering = ['line_number']

    def __str__(self):
        return f'{self.name} x {self.quantity}'


class BorrowHistory(TimeStampedModel):
    class ActionType(models.TextChoices):
        BORROWED = 'borrowed', _('借出')
        RETURNED = 'returned', _('归还')
        TRANSFERRED = 'transferred', _('调拨')

    facility = models.ForeignKey(
        Facility,
        on_delete=models.CASCADE,
        related_name='borrow_histories',
        verbose_name=_('设施'),
        blank=True,
        null=True
    )
    
    borrow_request = models.ForeignKey(
        BorrowRequest,
        on_delete=models.SET_NULL,
        related_name='histories',
        verbose_name=_('关联借用申请'),
        blank=True,
        null=True
    )
    
    action_type = models.CharField(
        _('操作类型'),
        max_length=20,
        choices=ActionType.choices
    )
    
    from_area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='borrow_histories_from',
        verbose_name=_('原区域'),
        blank=True,
        null=True
    )
    to_area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='borrow_histories_to',
        verbose_name=_('目标区域'),
        blank=True,
        null=True
    )
    
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='borrow_histories',
        verbose_name=_('操作人'),
        blank=True,
        null=True
    )
    
    borrow_date = models.DateField(_('借用日期'), blank=True, null=True)
    return_date = models.DateField(_('归还日期'), blank=True, null=True)
    expected_return_date = models.DateField(_('预计归还日期'), blank=True, null=True)
    
    quantity = models.PositiveIntegerField(_('数量'), default=1)
    
    condition_before = models.CharField(
        _('操作前状况'),
        max_length=20,
        choices=BorrowItem.ConditionCheck.choices,
        default=BorrowItem.ConditionCheck.GOOD
    )
    condition_after = models.CharField(
        _('操作后状况'),
        max_length=20,
        choices=BorrowItem.ConditionCheck.choices,
        blank=True,
        null=True
    )
    
    remarks = models.TextField(_('备注'), blank=True, null=True)

    class Meta:
        verbose_name = _('借用历史')
        verbose_name_plural = _('借用历史')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.facility} - {self.get_action_type_display()}'
