from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.core.models import TimeStampedModel, StatusMixin
from apps.facilities.models import Facility
from apps.users.models import Area, Department


class MaintenanceCategory(models.Model):
    name = models.CharField(_('分类名称'), max_length=100)
    code = models.CharField(_('分类代码'), max_length=50, unique=True)
    description = models.TextField(_('描述'), blank=True, null=True)
    is_active = models.BooleanField(_('是否启用'), default=True)
    sort_order = models.PositiveIntegerField(_('排序'), default=0)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('维修分类')
        verbose_name_plural = _('维修分类')
        ordering = ['sort_order', 'code']

    def __str__(self):
        return self.name


class MaintenanceRequest(TimeStampedModel, StatusMixin):
    class Priority(models.TextChoices):
        LOW = 'low', _('低')
        MEDIUM = 'medium', _('中')
        HIGH = 'high', _('高')
        URGENT = 'urgent', _('紧急')
        CRITICAL = 'critical', _('特急')

    class FaultType(models.TextChoices):
        MECHANICAL = 'mechanical', _('机械故障')
        ELECTRICAL = 'electrical', _('电气故障')
        SOFTWARE = 'software', _('软件故障')
        WEAR = 'wear', _('损耗故障')
        ACCIDENT = 'accident', _('意外损坏')
        OTHER = 'other', _('其他')

    request_code = models.CharField(_('报修单号'), max_length=50, unique=True, blank=True)
    title = models.CharField(_('报修标题'), max_length=200)
    
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='maintenance_requests_reported',
        verbose_name=_('报修人')
    )
    reporter_phone = models.CharField(_('报修人电话'), max_length=20, blank=True, null=True)
    
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        related_name='maintenance_requests',
        verbose_name=_('报修部门'),
        blank=True,
        null=True
    )
    area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='maintenance_requests',
        verbose_name=_('报修区域'),
        blank=True,
        null=True
    )
    
    facility = models.ForeignKey(
        Facility,
        on_delete=models.PROTECT,
        related_name='maintenance_requests',
        verbose_name=_('故障设施'),
        blank=True,
        null=True
    )
    
    facility_name = models.CharField(_('设施名称'), max_length=200, blank=True, null=True)
    asset_code = models.CharField(_('资产编号'), max_length=50, blank=True, null=True)
    fault_location = models.CharField(_('故障位置'), max_length=200, blank=True, null=True)
    
    category = models.ForeignKey(
        MaintenanceCategory,
        on_delete=models.SET_NULL,
        related_name='maintenance_requests',
        verbose_name=_('维修分类'),
        blank=True,
        null=True
    )
    
    fault_type = models.CharField(
        _('故障类型'),
        max_length=20,
        choices=FaultType.choices,
        default=FaultType.OTHER
    )
    
    priority = models.CharField(
        _('优先级'),
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )
    
    fault_description = models.TextField(_('故障描述'))
    fault_occurred_at = models.DateTimeField(_('故障发生时间'), blank=True, null=True)
    
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='maintenance_requests_assigned',
        verbose_name=_('指派维修人员'),
        blank=True,
        null=True
    )
    assigned_at = models.DateTimeField(_('指派时间'), blank=True, null=True)
    
    expected_completion_date = models.DateField(_('预计完成日期'), blank=True, null=True)
    actual_completion_date = models.DateField(_('实际完成日期'), blank=True, null=True)
    
    rejection_reason = models.TextField(_('拒绝原因'), blank=True, null=True)
    
    total_cost = models.DecimalField(_('维修总费用'), max_digits=12, decimal_places=2, default=0)
    labor_cost = models.DecimalField(_('人工费用'), max_digits=12, decimal_places=2, default=0)
    parts_cost = models.DecimalField(_('配件费用'), max_digits=12, decimal_places=2, default=0)
    other_cost = models.DecimalField(_('其他费用'), max_digits=12, decimal_places=2, default=0)
    
    is_emergency = models.BooleanField(_('是否紧急维修'), default=False)
    is_warranty = models.BooleanField(_('是否保修期内'), default=False)
    
    is_auto_generated = models.BooleanField(_('是否自动生成'), default=False)
    auto_generation_source = models.CharField(
        _('自动生成来源'),
        max_length=50,
        blank=True,
        null=True,
        help_text=_('如：ai_prediction, sensor_anomaly, schedule')
    )
    
    related_prediction = models.ForeignKey(
        'iot.AIPrediction',
        on_delete=models.SET_NULL,
        related_name='maintenance_requests',
        verbose_name=_('关联AI预测'),
        blank=True,
        null=True
    )
    
    remarks = models.TextField(_('备注'), blank=True, null=True)

    class Meta:
        verbose_name = _('维修申请')
        verbose_name_plural = _('维修申请')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.request_code} - {self.title}'

    def save(self, *args, **kwargs):
        if not self.request_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'MR' + today.strftime('%Y%m%d')
            count = MaintenanceRequest.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.request_code = f'{prefix}{count:04d}'
        
        self.total_cost = self.labor_cost + self.parts_cost + self.other_cost
        super().save(*args, **kwargs)

    @property
    def total_cost_display(self):
        return f'¥{self.total_cost:,.2f}'


class MaintenanceLog(TimeStampedModel):
    class ActionType(models.TextChoices):
        CREATE = 'create', _('创建报修')
        ASSIGN = 'assign', _('指派维修')
        START = 'start', _('开始维修')
        PAUSE = 'pause', _('暂停维修')
        RESUME = 'resume', _('恢复维修')
        COMPLETE = 'complete', _('完成维修')
        VERIFY = 'verify', _('验收确认')
        REJECT = 'reject', _('拒绝')
        CANCEL = 'cancel', _('取消')
        REMARK = 'remark', _('添加备注')

    maintenance_request = models.ForeignKey(
        MaintenanceRequest,
        on_delete=models.CASCADE,
        related_name='logs',
        verbose_name=_('关联维修申请')
    )
    
    action_type = models.CharField(
        _('操作类型'),
        max_length=20,
        choices=ActionType.choices
    )
    
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='maintenance_logs',
        verbose_name=_('操作人'),
        blank=True,
        null=True
    )
    
    description = models.TextField(_('操作描述'))
    remarks = models.TextField(_('备注'), blank=True, null=True)
    
    before_status = models.CharField(
        _('操作前状态'),
        max_length=20,
        choices=MaintenanceRequest.Status.choices,
        blank=True,
        null=True
    )
    after_status = models.CharField(
        _('操作后状态'),
        max_length=20,
        choices=MaintenanceRequest.Status.choices,
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = _('维修日志')
        verbose_name_plural = _('维修日志')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.maintenance_request} - {self.get_action_type_display()}'


class MaintenancePart(models.Model):
    maintenance_request = models.ForeignKey(
        MaintenanceRequest,
        on_delete=models.CASCADE,
        related_name='parts',
        verbose_name=_('关联维修申请')
    )
    line_number = models.PositiveIntegerField(_('行号'))
    
    name = models.CharField(_('配件名称'), max_length=200)
    specification = models.CharField(_('规格型号'), max_length=200, blank=True, null=True)
    brand = models.CharField(_('品牌'), max_length=100, blank=True, null=True)
    
    quantity = models.PositiveIntegerField(_('数量'), default=1)
    unit = models.CharField(_('单位'), max_length=20, default='个')
    unit_price = models.DecimalField(_('单价'), max_digits=12, decimal_places=2)
    
    supplier = models.CharField(_('供应商'), max_length=200, blank=True, null=True)
    is_warranty = models.BooleanField(_('是否保修配件'), default=False)
    
    remarks = models.TextField(_('备注'), blank=True, null=True)
    
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('维修配件')
        verbose_name_plural = _('维修配件')
        ordering = ['line_number']

    def __str__(self):
        return f'{self.name} x {self.quantity}'

    @property
    def subtotal(self):
        return self.quantity * self.unit_price
