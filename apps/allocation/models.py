from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.core.models import TimeStampedModel, StatusMixin
from apps.facilities.models import Facility
from apps.inventory.models import Stock, Warehouse
from apps.users.models import Area, Department


class AllocationRequest(TimeStampedModel, StatusMixin):
    class AllocationType(models.TextChoices):
        NEW_ALLOCATION = 'new', _('新分配')
        RE_ALLOCATION = 'reallocate', _('重新分配')
        TRANSFER = 'transfer', _('区域转移')

    request_code = models.CharField(_('申请单号'), max_length=50, unique=True, blank=True)
    title = models.CharField(_('申请标题'), max_length=200)
    
    allocation_type = models.CharField(
        _('分配类型'),
        max_length=20,
        choices=AllocationType.choices,
        default=AllocationType.NEW_ALLOCATION
    )
    
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='allocation_requests',
        verbose_name=_('申请人')
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        related_name='allocation_requests',
        verbose_name=_('申请部门'),
        blank=True,
        null=True
    )
    
    target_area = models.ForeignKey(
        Area,
        on_delete=models.PROTECT,
        related_name='allocation_requests_received',
        verbose_name=_('目标区域')
    )
    source_area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='allocation_requests_sent',
        verbose_name=_('来源区域'),
        blank=True,
        null=True,
        help_text=_('重新分配或转移时填写')
    )
    
    target_location = models.CharField(_('具体位置'), max_length=200, blank=True, null=True)
    responsible_person = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='allocation_responsibilities',
        verbose_name=_('责任人'),
        blank=True,
        null=True
    )
    
    expected_date = models.DateField(_('期望完成日期'), blank=True, null=True)
    actual_date = models.DateField(_('实际完成日期'), blank=True, null=True)
    
    reason = models.TextField(_('分配原因'), blank=True, null=True)
    remarks = models.TextField(_('备注'), blank=True, null=True)
    
    rejection_reason = models.TextField(_('拒绝原因'), blank=True, null=True)
    
    class Meta:
        verbose_name = _('分配申请')
        verbose_name_plural = _('分配申请')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.request_code} - {self.title}'

    def save(self, *args, **kwargs):
        if not self.request_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'AR' + today.strftime('%Y%m%d')
            count = AllocationRequest.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.request_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)


class AllocationItem(models.Model):
    allocation_request = models.ForeignKey(
        AllocationRequest,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name=_('关联分配申请')
    )
    line_number = models.PositiveIntegerField(_('行号'))
    
    source_type = models.CharField(_('来源类型'), max_length=20, choices=[
        ('facility', _('现有设施')),
        ('stock', _('库存物资')),
    ])
    
    facility = models.ForeignKey(
        Facility,
        on_delete=models.SET_NULL,
        related_name='allocation_items',
        verbose_name=_('设施'),
        blank=True,
        null=True
    )
    stock = models.ForeignKey(
        Stock,
        on_delete=models.SET_NULL,
        related_name='allocation_items',
        verbose_name=_('库存物资'),
        blank=True,
        null=True
    )
    
    name = models.CharField(_('名称'), max_length=200)
    specification = models.CharField(_('规格型号'), max_length=200, blank=True, null=True)
    
    quantity = models.PositiveIntegerField(_('数量'), default=1)
    unit = models.CharField(_('单位'), max_length=20, default='台')
    
    remarks = models.TextField(_('备注'), blank=True, null=True)
    
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('分配明细')
        verbose_name_plural = _('分配明细')
        ordering = ['line_number']

    def __str__(self):
        return f'{self.name} x {self.quantity}'


class AllocationHistory(TimeStampedModel):
    class ActionType(models.TextChoices):
        ALLOCATED = 'allocated', _('分配')
        RE_ALLOCATED = 'reallocated', _('重新分配')
        TRANSFERRED = 'transferred', _('转移')
        RETURNED = 'returned', _('归还')

    facility = models.ForeignKey(
        Facility,
        on_delete=models.CASCADE,
        related_name='allocation_histories',
        verbose_name=_('设施')
    )
    
    action_type = models.CharField(
        _('操作类型'),
        max_length=20,
        choices=ActionType.choices
    )
    
    from_area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='allocation_histories_from',
        verbose_name=_('原区域'),
        blank=True,
        null=True
    )
    to_area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='allocation_histories_to',
        verbose_name=_('新区域'),
        blank=True,
        null=True
    )
    
    from_responsible = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='allocation_histories_from',
        verbose_name=_('原责任人'),
        blank=True,
        null=True
    )
    to_responsible = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='allocation_histories_to',
        verbose_name=_('新责任人'),
        blank=True,
        null=True
    )
    
    allocation_request = models.ForeignKey(
        AllocationRequest,
        on_delete=models.SET_NULL,
        related_name='histories',
        verbose_name=_('关联分配申请'),
        blank=True,
        null=True
    )
    
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='allocation_histories',
        verbose_name=_('操作人'),
        blank=True,
        null=True
    )
    
    remarks = models.TextField(_('备注'), blank=True, null=True)

    class Meta:
        verbose_name = _('分配历史')
        verbose_name_plural = _('分配历史')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.facility} - {self.get_action_type_display()}'
