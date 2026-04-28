from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.core.models import TimeStampedModel, StatusMixin
from apps.facilities.models import Facility
from apps.users.models import Area, Department


class DisposalReason(models.Model):
    name = models.CharField(_('原因名称'), max_length=100)
    code = models.CharField(_('原因代码'), max_length=50, unique=True)
    description = models.TextField(_('描述'), blank=True, null=True)
    is_active = models.BooleanField(_('是否启用'), default=True)
    sort_order = models.PositiveIntegerField(_('排序'), default=0)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('报废原因')
        verbose_name_plural = _('报废原因')
        ordering = ['sort_order', 'code']

    def __str__(self):
        return self.name


class DisposalMethod(models.Model):
    name = models.CharField(_('处置方式'), max_length=100)
    code = models.CharField(_('方式代码'), max_length=50, unique=True)
    description = models.TextField(_('描述'), blank=True, null=True)
    is_active = models.BooleanField(_('是否启用'), default=True)
    sort_order = models.PositiveIntegerField(_('排序'), default=0)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('处置方式')
        verbose_name_plural = _('处置方式')
        ordering = ['sort_order', 'code']

    def __str__(self):
        return self.name


class DisposalRequest(TimeStampedModel, StatusMixin):
    class DisposalType(models.TextChoices):
        SCRAP = 'scrap', _('报废')
        DONATE = 'donate', _('捐赠')
        SELL = 'sell', _('变卖')
        OTHER = 'other', _('其他')

    request_code = models.CharField(_('申请单号'), max_length=50, unique=True, blank=True)
    title = models.CharField(_('申请标题'), max_length=200)
    
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='disposal_requests',
        verbose_name=_('申请人')
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        related_name='disposal_requests',
        verbose_name=_('申请部门'),
        blank=True,
        null=True
    )
    area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='disposal_requests',
        verbose_name=_('所属区域'),
        blank=True,
        null=True
    )
    
    disposal_type = models.CharField(
        _('处置类型'),
        max_length=20,
        choices=DisposalType.choices,
        default=DisposalType.SCRAP
    )
    disposal_reason = models.ForeignKey(
        DisposalReason,
        on_delete=models.SET_NULL,
        related_name='disposal_requests',
        verbose_name=_('报废原因'),
        blank=True,
        null=True
    )
    disposal_method = models.ForeignKey(
        DisposalMethod,
        on_delete=models.SET_NULL,
        related_name='disposal_requests',
        verbose_name=_('处置方式'),
        blank=True,
        null=True
    )
    
    expected_date = models.DateField(_('期望完成日期'), blank=True, null=True)
    actual_date = models.DateField(_('实际完成日期'), blank=True, null=True)
    
    reason_description = models.TextField(_('报废原因说明'))
    current_condition = models.TextField(_('当前状况描述'), blank=True, null=True)
    
    estimated_value = models.DecimalField(_('预估残值'), max_digits=12, decimal_places=2, default=0)
    actual_value = models.DecimalField(_('实际处置金额'), max_digits=12, decimal_places=2, default=0)
    
    is_obsolete = models.BooleanField(_('是否老旧淘汰'), default=False)
    service_years = models.DecimalField(_('已使用年限'), max_digits=5, decimal_places=2, default=0)
    expected_lifespan = models.PositiveIntegerField(_('预期使用年限'), default=5)
    
    buyer = models.CharField(_('受让方/买家'), max_length=200, blank=True, null=True)
    contact_person = models.CharField(_('联系人'), max_length=100, blank=True, null=True)
    contact_phone = models.CharField(_('联系电话'), max_length=20, blank=True, null=True)
    
    rejection_reason = models.TextField(_('拒绝原因'), blank=True, null=True)
    approval_remarks = models.TextField(_('审批备注'), blank=True, null=True)
    
    remarks = models.TextField(_('备注'), blank=True, null=True)

    class Meta:
        verbose_name = _('报废处置申请')
        verbose_name_plural = _('报废处置申请')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.request_code} - {self.title}'

    def save(self, *args, **kwargs):
        if not self.request_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'DR' + today.strftime('%Y%m%d')
            count = DisposalRequest.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.request_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)

    @property
    def estimated_value_display(self):
        return f'¥{self.estimated_value:,.2f}' if self.estimated_value else '¥0.00'

    @property
    def actual_value_display(self):
        return f'¥{self.actual_value:,.2f}' if self.actual_value else '¥0.00'


class DisposalItem(models.Model):
    disposal_request = models.ForeignKey(
        DisposalRequest,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name=_('关联报废申请')
    )
    line_number = models.PositiveIntegerField(_('行号'))
    
    facility = models.ForeignKey(
        Facility,
        on_delete=models.PROTECT,
        related_name='disposal_items',
        verbose_name=_('设施')
    )
    
    asset_code = models.CharField(_('资产编号'), max_length=50)
    name = models.CharField(_('设施名称'), max_length=200)
    specification = models.CharField(_('规格型号'), max_length=200, blank=True, null=True)
    brand = models.CharField(_('品牌'), max_length=100, blank=True, null=True)
    
    purchase_date = models.DateField(_('采购日期'), blank=True, null=True)
    purchase_price = models.DecimalField(_('采购价格'), max_digits=12, decimal_places=2, default=0)
    
    current_condition = models.CharField(
        _('当前状况'),
        max_length=20,
        choices=Facility.Condition.choices,
        default=Facility.Condition.POOR
    )
    
    estimated_value = models.DecimalField(_('预估残值'), max_digits=12, decimal_places=2, default=0)
    actual_value = models.DecimalField(_('实际处置金额'), max_digits=12, decimal_places=2, default=0)
    
    service_years = models.DecimalField(_('已使用年限'), max_digits=5, decimal_places=2, default=0)
    maintenance_count = models.PositiveIntegerField(_('维修次数'), default=0)
    
    disposal_remarks = models.TextField(_('处置说明'), blank=True, null=True)
    remarks = models.TextField(_('备注'), blank=True, null=True)
    
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('报废明细')
        verbose_name_plural = _('报废明细')
        ordering = ['line_number']

    def __str__(self):
        return f'{self.name} - {self.asset_code}'

    @property
    def net_value(self):
        if self.purchase_price and self.service_years:
            annual_depreciation = self.purchase_price / self.disposal_request.expected_lifespan if self.disposal_request else self.purchase_price / 5
            net = self.purchase_price - (annual_depreciation * self.service_years)
            return max(0, net)
        return self.purchase_price


class DisposalHistory(TimeStampedModel):
    class ActionType(models.TextChoices):
        SUBMIT = 'submit', _('提交申请')
        APPROVE = 'approve', _('审批通过')
        REJECT = 'reject', _('审批拒绝')
        COMPLETE = 'complete', _('完成处置')
        CANCEL = 'cancel', _('取消申请')

    disposal_request = models.ForeignKey(
        DisposalRequest,
        on_delete=models.CASCADE,
        related_name='histories',
        verbose_name=_('关联报废申请')
    )
    
    action_type = models.CharField(
        _('操作类型'),
        max_length=20,
        choices=ActionType.choices
    )
    
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='disposal_histories',
        verbose_name=_('操作人'),
        blank=True,
        null=True
    )
    
    description = models.TextField(_('操作描述'))
    remarks = models.TextField(_('备注'), blank=True, null=True)
    
    before_status = models.CharField(
        _('操作前状态'),
        max_length=20,
        choices=DisposalRequest.Status.choices,
        blank=True,
        null=True
    )
    after_status = models.CharField(
        _('操作后状态'),
        max_length=20,
        choices=DisposalRequest.Status.choices,
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = _('处置历史')
        verbose_name_plural = _('处置历史')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.disposal_request} - {self.get_action_type_display()}'
