from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.core.models import TimeStampedModel, StatusMixin
from apps.facilities.models import Facility
from apps.inventory.models import Stock, Warehouse
from apps.users.models import Area, Department


class InventoryCheckPlan(TimeStampedModel):
    class CheckType(models.TextChoices):
        PERIODIC = 'periodic', _('定期盘点')
        ANNUAL = 'annual', _('年度盘点')
        SPECIAL = 'special', _('专项盘点')
        SPOT = 'spot', _('抽查盘点')

    plan_code = models.CharField(_('计划编号'), max_length=50, unique=True, blank=True)
    title = models.CharField(_('计划标题'), max_length=200)
    
    check_type = models.CharField(
        _('盘点类型'),
        max_length=20,
        choices=CheckType.choices,
        default=CheckType.PERIODIC
    )
    
    year = models.PositiveIntegerField(_('年度'))
    period = models.CharField(_('期间'), max_length=50, blank=True, null=True)
    
    area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='check_plans',
        verbose_name=_('盘点区域'),
        blank=True,
        null=True,
        help_text=_('为空时表示全校盘点')
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.SET_NULL,
        related_name='check_plans',
        verbose_name=_('盘点仓库'),
        blank=True,
        null=True
    )
    
    planned_start_date = models.DateField(_('计划开始日期'))
    planned_end_date = models.DateField(_('计划结束日期'))
    actual_start_date = models.DateField(_('实际开始日期'), blank=True, null=True)
    actual_end_date = models.DateField(_('实际结束日期'), blank=True, null=True)
    
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='organized_check_plans',
        verbose_name=_('组织者'),
        blank=True,
        null=True
    )
    
    description = models.TextField(_('盘点说明'), blank=True, null=True)
    requirements = models.TextField(_('盘点要求'), blank=True, null=True)
    
    is_active = models.BooleanField(_('是否启用'), default=True)
    is_completed = models.BooleanField(_('是否完成'), default=False)

    class Meta:
        verbose_name = _('盘点计划')
        verbose_name_plural = _('盘点计划')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.plan_code} - {self.title}'

    def save(self, *args, **kwargs):
        if not self.plan_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'CP' + today.strftime('%Y%m%d')
            count = InventoryCheckPlan.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.plan_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)


class InventoryCheckTask(TimeStampedModel, StatusMixin):
    class Status(models.TextChoices):
        PENDING = 'pending', _('待盘点')
        IN_PROGRESS = 'in_progress', _('盘点中')
        COMPLETED = 'completed', _('已完成')
        VERIFIED = 'verified', _('已审核')

    task_code = models.CharField(_('任务编号'), max_length=50, unique=True, blank=True)
    plan = models.ForeignKey(
        InventoryCheckPlan,
        on_delete=models.CASCADE,
        related_name='tasks',
        verbose_name=_('关联盘点计划')
    )
    
    area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='check_tasks',
        verbose_name=_('盘点区域'),
        blank=True,
        null=True
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.SET_NULL,
        related_name='check_tasks',
        verbose_name=_('盘点仓库'),
        blank=True,
        null=True
    )
    
    checker = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='check_tasks',
        verbose_name=_('盘点人'),
        blank=True,
        null=True
    )
    verifier = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='verified_check_tasks',
        verbose_name=_('审核人'),
        blank=True,
        null=True
    )
    
    planned_date = models.DateField(_('计划盘点日期'), blank=True, null=True)
    actual_start_date = models.DateTimeField(_('实际开始时间'), blank=True, null=True)
    actual_end_date = models.DateTimeField(_('实际结束时间'), blank=True, null=True)
    
    total_items = models.PositiveIntegerField(_('应盘数量'), default=0)
    checked_items = models.PositiveIntegerField(_('已盘数量'), default=0)
    normal_items = models.PositiveIntegerField(_('正常数量'), default=0)
    abnormal_items = models.PositiveIntegerField(_('异常数量'), default=0)
    surplus_items = models.PositiveIntegerField(_('盘盈数量'), default=0)
    deficit_items = models.PositiveIntegerField(_('盘亏数量'), default=0)
    
    remarks = models.TextField(_('盘点备注'), blank=True, null=True)
    verification_remarks = models.TextField(_('审核备注'), blank=True, null=True)

    class Meta:
        verbose_name = _('盘点任务')
        verbose_name_plural = _('盘点任务')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.task_code} - {self.plan.title}'

    def save(self, *args, **kwargs):
        if not self.task_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'CT' + today.strftime('%Y%m%d')
            count = InventoryCheckTask.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.task_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)

    @property
    def progress_percentage(self):
        if self.total_items > 0:
            return (self.checked_items / self.total_items) * 100
        return 0


class InventoryCheckRecord(TimeStampedModel):
    class CheckResult(models.TextChoices):
        NORMAL = 'normal', _('正常')
        SURPLUS = 'surplus', _('盘盈')
        DEFICIT = 'deficit', _('盘亏')
        DAMAGE = 'damage', _('损坏')
        MISMATCH = 'mismatch', _('信息不符')

    task = models.ForeignKey(
        InventoryCheckTask,
        on_delete=models.CASCADE,
        related_name='records',
        verbose_name=_('关联盘点任务')
    )
    line_number = models.PositiveIntegerField(_('行号'))
    
    source_type = models.CharField(_('资产类型'), max_length=20, choices=[
        ('facility', _('在用设施')),
        ('stock', _('库存物资')),
    ])
    
    facility = models.ForeignKey(
        Facility,
        on_delete=models.SET_NULL,
        related_name='check_records',
        verbose_name=_('设施'),
        blank=True,
        null=True
    )
    stock = models.ForeignKey(
        Stock,
        on_delete=models.SET_NULL,
        related_name='check_records',
        verbose_name=_('库存'),
        blank=True,
        null=True
    )
    
    asset_code = models.CharField(_('资产编号'), max_length=50)
    name = models.CharField(_('名称'), max_length=200)
    specification = models.CharField(_('规格型号'), max_length=200, blank=True, null=True)
    
    book_quantity = models.PositiveIntegerField(_('账面数量'), default=1)
    book_condition = models.CharField(
        _('账面状况'),
        max_length=20,
        choices=Facility.Condition.choices,
        default=Facility.Condition.GOOD
    )
    book_location = models.CharField(_('账面位置'), max_length=200, blank=True, null=True)
    
    actual_quantity = models.PositiveIntegerField(_('实际数量'), default=0)
    actual_condition = models.CharField(
        _('实际状况'),
        max_length=20,
        choices=Facility.Condition.choices,
        blank=True,
        null=True
    )
    actual_location = models.CharField(_('实际位置'), max_length=200, blank=True, null=True)
    
    quantity_difference = models.IntegerField(_('数量差异'), default=0)
    condition_difference = models.CharField(_('状况差异'), max_length=200, blank=True, null=True)
    
    check_result = models.CharField(
        _('盘点结果'),
        max_length=20,
        choices=CheckResult.choices,
        default=CheckResult.NORMAL
    )
    
    is_checked = models.BooleanField(_('是否已盘点'), default=False)
    checked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='check_records',
        verbose_name=_('盘点人'),
        blank=True,
        null=True
    )
    checked_at = models.DateTimeField(_('盘点时间'), blank=True, null=True)
    
    check_remarks = models.TextField(_('盘点备注'), blank=True, null=True)
    photo = models.ImageField(_('盘点照片'), upload_to='inventory_check/', blank=True, null=True)
    
    is_resolved = models.BooleanField(_('是否已处理'), default=False)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='resolved_check_records',
        verbose_name=_('处理人'),
        blank=True,
        null=True
    )
    resolved_at = models.DateTimeField(_('处理时间'), blank=True, null=True)
    resolution_remarks = models.TextField(_('处理说明'), blank=True, null=True)

    class Meta:
        verbose_name = _('盘点记录')
        verbose_name_plural = _('盘点记录')
        ordering = ['task', 'line_number']

    def __str__(self):
        return f'{self.asset_code} - {self.name}'

    def save(self, *args, **kwargs):
        self.quantity_difference = self.actual_quantity - self.book_quantity
        
        if self.quantity_difference > 0:
            self.check_result = self.CheckResult.SURPLUS
        elif self.quantity_difference < 0:
            self.check_result = self.CheckResult.DEFICIT
        elif self.actual_condition and self.actual_condition != self.book_condition:
            self.check_result = self.CheckResult.DAMAGE
        else:
            self.check_result = self.CheckResult.NORMAL
        
        super().save(*args, **kwargs)


class InventoryCheckDiscrepancy(TimeStampedModel):
    class DiscrepancyType(models.TextChoices):
        QUANTITY_SURPLUS = 'surplus', _('数量盘盈')
        QUANTITY_DEFICIT = 'deficit', _('数量盘亏')
        CONDITION = 'condition', _('状况异常')
        LOCATION = 'location', _('位置不符')
        INFORMATION = 'information', _('信息不符')

    class Severity(models.TextChoices):
        MINOR = 'minor', _('轻微')
        NORMAL = 'normal', _('一般')
        SERIOUS = 'serious', _('严重')
        CRITICAL = 'critical', _('重大')

    class Status(models.TextChoices):
        PENDING = 'pending', _('待处理')
        IN_PROGRESS = 'in_progress', _('处理中')
        RESOLVED = 'resolved', _('已处理')
        CLOSED = 'closed', _('已关闭')

    task = models.ForeignKey(
        InventoryCheckTask,
        on_delete=models.CASCADE,
        related_name='discrepancies',
        verbose_name=_('关联盘点任务')
    )
    check_record = models.ForeignKey(
        InventoryCheckRecord,
        on_delete=models.SET_NULL,
        related_name='discrepancies',
        verbose_name=_('关联盘点记录'),
        blank=True,
        null=True
    )
    
    discrepancy_type = models.CharField(
        _('差异类型'),
        max_length=30,
        choices=DiscrepancyType.choices
    )
    severity = models.CharField(
        _('严重程度'),
        max_length=20,
        choices=Severity.choices,
        default=Severity.NORMAL
    )
    status = models.CharField(
        _('处理状态'),
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    
    asset_code = models.CharField(_('资产编号'), max_length=50)
    name = models.CharField(_('名称'), max_length=200)
    
    book_value = models.TextField(_('账面情况'))
    actual_value = models.TextField(_('实际情况'))
    difference = models.TextField(_('差异说明'))
    
    quantity_difference = models.IntegerField(_('数量差异'), default=0)
    estimated_loss = models.DecimalField(_('预估损失'), max_digits=12, decimal_places=2, default=0)
    
    root_cause = models.TextField(_('原因分析'), blank=True, null=True)
    responsible_person = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='discrepancies_responsible',
        verbose_name=_('责任人'),
        blank=True,
        null=True
    )
    
    handling_measures = models.TextField(_('整改措施'), blank=True, null=True)
    deadline = models.DateField(_('整改期限'), blank=True, null=True)
    handled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='discrepancies_handled',
        verbose_name=_('处理人'),
        blank=True,
        null=True
    )
    
    handled_at = models.DateTimeField(_('处理时间'), blank=True, null=True)
    handling_result = models.TextField(_('处理结果'), blank=True, null=True)
    is_verified = models.BooleanField(_('是否已验证'), default=False)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='discrepancies_verified',
        verbose_name=_('验证人'),
        blank=True,
        null=True
    )
    
    remarks = models.TextField(_('备注'), blank=True, null=True)

    class Meta:
        verbose_name = _('盘点差异')
        verbose_name_plural = _('盘点差异')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.asset_code} - {self.get_discrepancy_type_display()}'


class InventoryCheckReport(TimeStampedModel):
    class ReportType(models.TextChoices):
        SUMMARY = 'summary', _('汇总报告')
        DETAILED = 'detailed', _('明细报告')
        DISCREPANCY = 'discrepancy', _('差异报告')

    report_code = models.CharField(_('报告编号'), max_length=50, unique=True, blank=True)
    plan = models.ForeignKey(
        InventoryCheckPlan,
        on_delete=models.CASCADE,
        related_name='reports',
        verbose_name=_('关联盘点计划')
    )
    task = models.ForeignKey(
        InventoryCheckTask,
        on_delete=models.SET_NULL,
        related_name='reports',
        verbose_name=_('关联盘点任务'),
        blank=True,
        null=True
    )
    
    report_type = models.CharField(
        _('报告类型'),
        max_length=20,
        choices=ReportType.choices,
        default=ReportType.SUMMARY
    )
    
    year = models.PositiveIntegerField(_('年度'))
    period = models.CharField(_('期间'), max_length=50, blank=True, null=True)
    area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='check_reports',
        verbose_name=_('区域'),
        blank=True,
        null=True
    )
    
    total_assets = models.PositiveIntegerField(_('应盘点资产数'), default=0)
    checked_assets = models.PositiveIntegerField(_('已盘点资产数'), default=0)
    normal_assets = models.PositiveIntegerField(_('正常资产数'), default=0)
    abnormal_assets = models.PositiveIntegerField(_('异常资产数'), default=0)
    
    surplus_count = models.PositiveIntegerField(_('盘盈数量'), default=0)
    surplus_amount = models.DecimalField(_('盘盈金额'), max_digits=14, decimal_places=2, default=0)
    deficit_count = models.PositiveIntegerField(_('盘亏数量'), default=0)
    deficit_amount = models.DecimalField(_('盘亏金额'), max_digits=14, decimal_places=2, default=0)
    
    check_rate = models.DecimalField(_('盘点覆盖率(%)'), max_digits=5, decimal_places=2, default=0)
    accuracy_rate = models.DecimalField(_('账实相符率(%)'), max_digits=5, decimal_places=2, default=0)
    
    summary = models.TextField(_('盘点总结'), blank=True, null=True)
    problems = models.TextField(_('存在问题'), blank=True, null=True)
    suggestions = models.TextField(_('改进建议'), blank=True, null=True)
    
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='check_reports',
        verbose_name=_('生成人'),
        blank=True,
        null=True
    )
    generated_at = models.DateTimeField(_('生成时间'), auto_now_add=True)
    
    is_approved = models.BooleanField(_('是否已审批'), default=False)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='approved_check_reports',
        verbose_name=_('审批人'),
        blank=True,
        null=True
    )
    approved_at = models.DateTimeField(_('审批时间'), blank=True, null=True)

    class Meta:
        verbose_name = _('盘点报告')
        verbose_name_plural = _('盘点报告')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.report_code} - {self.plan.title}'

    def save(self, *args, **kwargs):
        if not self.report_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'CR' + today.strftime('%Y%m%d')
            count = InventoryCheckReport.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.report_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)
