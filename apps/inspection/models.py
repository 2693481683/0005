from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.core.models import TimeStampedModel, StatusMixin, FacilityCategory, RoleChoices
from apps.facilities.models import Facility
from apps.users.models import Area, Department


class InspectionType(models.Model):
    name = models.CharField(_('巡检类型'), max_length=100)
    code = models.CharField(_('类型代码'), max_length=50, unique=True)
    description = models.TextField(_('描述'), blank=True, null=True)
    is_active = models.BooleanField(_('是否启用'), default=True)
    sort_order = models.PositiveIntegerField(_('排序'), default=0)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('巡检类型')
        verbose_name_plural = _('巡检类型')
        ordering = ['sort_order', 'code']

    def __str__(self):
        return self.name


class InspectionItem(models.Model):
    class CheckType(models.TextChoices):
        BOOLEAN = 'boolean', _('是/否')
        OPTION = 'option', _('选项')
        NUMBER = 'number', _('数值')
        TEXT = 'text', _('文字描述')

    category = models.ForeignKey(
        FacilityCategory,
        on_delete=models.CASCADE,
        related_name='inspection_items',
        verbose_name=_('设施分类')
    )
    inspection_type = models.ForeignKey(
        InspectionType,
        on_delete=models.SET_NULL,
        related_name='items',
        verbose_name=_('巡检类型'),
        blank=True,
        null=True
    )
    
    name = models.CharField(_('检查项名称'), max_length=200)
    code = models.CharField(_('检查项代码'), max_length=50)
    
    check_type = models.CharField(
        _('检查类型'),
        max_length=20,
        choices=CheckType.choices,
        default=CheckType.BOOLEAN
    )
    
    options = models.TextField(
        _('可选值'),
        blank=True,
        null=True,
        help_text=_('选项类型时使用，每行一个选项，格式：值:显示名')
    )
    min_value = models.DecimalField(_('最小值'), max_digits=12, decimal_places=2, blank=True, null=True)
    max_value = models.DecimalField(_('最大值'), max_digits=12, decimal_places=2, blank=True, null=True)
    unit = models.CharField(_('单位'), max_length=20, blank=True, null=True)
    
    normal_value = models.CharField(_('正常值'), max_length=200, blank=True, null=True)
    warning_value = models.CharField(_('警告值'), max_length=200, blank=True, null=True)
    critical_value = models.CharField(_('临界值'), max_length=200, blank=True, null=True)
    
    is_required = models.BooleanField(_('是否必填'), default=True)
    description = models.TextField(_('检查项说明'), blank=True, null=True)
    
    is_active = models.BooleanField(_('是否启用'), default=True)
    sort_order = models.PositiveIntegerField(_('排序'), default=0)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('巡检检查项')
        verbose_name_plural = _('巡检检查项')
        unique_together = ['category', 'code']
        ordering = ['category', 'sort_order', 'code']

    def __str__(self):
        return f'{self.name} ({self.code})'


class InspectionPlan(TimeStampedModel):
    class Frequency(models.TextChoices):
        DAILY = 'daily', _('每日')
        WEEKLY = 'weekly', _('每周')
        MONTHLY = 'monthly', _('每月')
        QUARTERLY = 'quarterly', _('每季度')
        SEMI_ANNUALLY = 'semi_annually', _('每半年')
        ANNUALLY = 'annually', _('每年')
        CUSTOM = 'custom', _('自定义')

    class Status(models.TextChoices):
        DRAFT = 'draft', _('草稿')
        ACTIVE = 'active', _('生效中')
        INACTIVE = 'inactive', _('已停用')
        EXPIRED = 'expired', _('已过期')

    plan_code = models.CharField(_('计划编号'), max_length=50, unique=True, blank=True)
    title = models.CharField(_('计划标题'), max_length=200)
    
    inspection_type = models.ForeignKey(
        InspectionType,
        on_delete=models.PROTECT,
        related_name='plans',
        verbose_name=_('巡检类型')
    )
    category = models.ForeignKey(
        FacilityCategory,
        on_delete=models.PROTECT,
        related_name='inspection_plans',
        verbose_name=_('设施分类'),
        blank=True,
        null=True,
        help_text=_('为空时适用该类型所有分类')
    )
    
    area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='inspection_plans',
        verbose_name=_('巡检区域'),
        blank=True,
        null=True,
        help_text=_('为空时适用于所有区域')
    )
    
    frequency = models.CharField(
        _('巡检频率'),
        max_length=20,
        choices=Frequency.choices,
        default=Frequency.MONTHLY
    )
    custom_days = models.PositiveIntegerField(_('自定义周期(天)'), default=30, help_text=_('自定义频率时使用'))
    
    day_of_week = models.PositiveIntegerField(_('周几'), blank=True, null=True, help_text=_('每周巡检时使用，1-7'))
    day_of_month = models.PositiveIntegerField(_('每月几号'), blank=True, null=True, help_text=_('每月巡检时使用'))
    
    effective_date = models.DateField(_('生效日期'))
    expiry_date = models.DateField(_('到期日期'), blank=True, null=True)
    
    description = models.TextField(_('计划说明'), blank=True, null=True)
    requirements = models.TextField(_('巡检要求'), blank=True, null=True)
    
    responsible_role = models.CharField(
        _('负责角色'),
        max_length=20,
        choices=RoleChoices.choices,
        blank=True,
        null=True
    )
    
    is_active = models.BooleanField(_('是否启用'), default=True)
    status = models.CharField(
        _('状态'),
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT
    )

    class Meta:
        verbose_name = _('巡检计划')
        verbose_name_plural = _('巡检计划')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.plan_code} - {self.title}'

    def save(self, *args, **kwargs):
        if not self.plan_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'IP' + today.strftime('%Y%m%d')
            count = InspectionPlan.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.plan_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)


class InspectionTask(TimeStampedModel, StatusMixin):
    class Status(models.TextChoices):
        SCHEDULED = 'scheduled', _('已排期')
        IN_PROGRESS = 'in_progress', _('进行中')
        COMPLETED = 'completed', _('已完成')
        VERIFIED = 'verified', _('已审核')
        CANCELLED = 'cancelled', _('已取消')

    task_code = models.CharField(_('任务编号'), max_length=50, unique=True, blank=True)
    plan = models.ForeignKey(
        InspectionPlan,
        on_delete=models.SET_NULL,
        related_name='tasks',
        verbose_name=_('关联巡检计划'),
        blank=True,
        null=True
    )
    
    title = models.CharField(_('任务标题'), max_length=200)
    inspection_type = models.ForeignKey(
        InspectionType,
        on_delete=models.PROTECT,
        related_name='tasks',
        verbose_name=_('巡检类型')
    )
    
    area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='inspection_tasks',
        verbose_name=_('巡检区域'),
        blank=True,
        null=True
    )
    category = models.ForeignKey(
        FacilityCategory,
        on_delete=models.SET_NULL,
        related_name='inspection_tasks',
        verbose_name=_('设施分类'),
        blank=True,
        null=True
    )
    
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='inspection_tasks',
        verbose_name=_('巡检人'),
        blank=True,
        null=True
    )
    verifier = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='verified_inspection_tasks',
        verbose_name=_('审核人'),
        blank=True,
        null=True
    )
    
    scheduled_date = models.DateField(_('计划巡检日期'))
    actual_start_date = models.DateTimeField(_('实际开始时间'), blank=True, null=True)
    actual_end_date = models.DateTimeField(_('实际结束时间'), blank=True, null=True)
    
    total_items = models.PositiveIntegerField(_('应巡检项数'), default=0)
    checked_items = models.PositiveIntegerField(_('已巡检项数'), default=0)
    normal_items = models.PositiveIntegerField(_('正常项数'), default=0)
    warning_items = models.PositiveIntegerField(_('警告项数'), default=0)
    critical_items = models.PositiveIntegerField(_('临界项数'), default=0)
    abnormal_items = models.PositiveIntegerField(_('异常项数'), default=0)
    
    description = models.TextField(_('任务说明'), blank=True, null=True)
    inspection_remarks = models.TextField(_('巡检备注'), blank=True, null=True)
    verification_remarks = models.TextField(_('审核备注'), blank=True, null=True)
    
    status = models.CharField(
        _('状态'),
        max_length=20,
        choices=Status.choices,
        default=Status.SCHEDULED
    )

    class Meta:
        verbose_name = _('巡检任务')
        verbose_name_plural = _('巡检任务')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.task_code} - {self.title}'

    def save(self, *args, **kwargs):
        if not self.task_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'IT' + today.strftime('%Y%m%d')
            count = InspectionTask.objects.filter(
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


class InspectionRecord(TimeStampedModel):
    class Result(models.TextChoices):
        NORMAL = 'normal', _('正常')
        WARNING = 'warning', _('警告')
        CRITICAL = 'critical', _('临界')
        ABNORMAL = 'abnormal', _('异常')

    task = models.ForeignKey(
        InspectionTask,
        on_delete=models.CASCADE,
        related_name='records',
        verbose_name=_('关联巡检任务')
    )
    line_number = models.PositiveIntegerField(_('行号'))
    
    facility = models.ForeignKey(
        Facility,
        on_delete=models.CASCADE,
        related_name='inspection_records',
        verbose_name=_('设施')
    )
    
    asset_code = models.CharField(_('资产编号'), max_length=50)
    name = models.CharField(_('设施名称'), max_length=200)
    location = models.CharField(_('位置'), max_length=200, blank=True, null=True)
    
    inspection_item = models.ForeignKey(
        InspectionItem,
        on_delete=models.SET_NULL,
        related_name='records',
        verbose_name=_('检查项'),
        blank=True,
        null=True
    )
    item_name = models.CharField(_('检查项名称'), max_length=200)
    
    check_type = models.CharField(
        _('检查类型'),
        max_length=20,
        choices=InspectionItem.CheckType.choices,
        default=InspectionItem.CheckType.BOOLEAN
    )
    
    boolean_value = models.BooleanField(_('是/否值'), default=True)
    option_value = models.CharField(_('选项值'), max_length=200, blank=True, null=True)
    number_value = models.DecimalField(_('数值'), max_digits=12, decimal_places=2, blank=True, null=True)
    text_value = models.TextField(_('文字描述'), blank=True, null=True)
    
    normal_value = models.CharField(_('正常值'), max_length=200, blank=True, null=True)
    warning_value = models.CharField(_('警告值'), max_length=200, blank=True, null=True)
    critical_value = models.CharField(_('临界值'), max_length=200, blank=True, null=True)
    
    result = models.CharField(
        _('检查结果'),
        max_length=20,
        choices=Result.choices,
        default=Result.NORMAL
    )
    
    is_checked = models.BooleanField(_('是否已检查'), default=False)
    checked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='inspection_records',
        verbose_name=_('检查人'),
        blank=True,
        null=True
    )
    checked_at = models.DateTimeField(_('检查时间'), blank=True, null=True)
    
    remarks = models.TextField(_('备注'), blank=True, null=True)
    photo = models.ImageField(_('照片'), upload_to='inspection/', blank=True, null=True)
    
    has_issue = models.BooleanField(_('是否存在问题'), default=False)
    issue_description = models.TextField(_('问题描述'), blank=True, null=True)
    needs_maintenance = models.BooleanField(_('是否需要维修'), default=False)

    class Meta:
        verbose_name = _('巡检记录')
        verbose_name_plural = _('巡检记录')
        ordering = ['task', 'line_number']

    def __str__(self):
        return f'{self.asset_code} - {self.item_name}'


class MaintenancePlan(TimeStampedModel):
    class Frequency(models.TextChoices):
        WEEKLY = 'weekly', _('每周')
        MONTHLY = 'monthly', _('每月')
        QUARTERLY = 'quarterly', _('每季度')
        SEMI_ANNUALLY = 'semi_annually', _('每半年')
        ANNUALLY = 'annually', _('每年')
        CUSTOM = 'custom', _('自定义')

    class Status(models.TextChoices):
        DRAFT = 'draft', _('草稿')
        ACTIVE = 'active', _('生效中')
        INACTIVE = 'inactive', _('已停用')
        EXPIRED = 'expired', _('已过期')

    plan_code = models.CharField(_('计划编号'), max_length=50, unique=True, blank=True)
    title = models.CharField(_('计划标题'), max_length=200)
    
    category = models.ForeignKey(
        FacilityCategory,
        on_delete=models.PROTECT,
        related_name='maintenance_plans',
        verbose_name=_('设施分类')
    )
    area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='maintenance_plans',
        verbose_name=_('区域'),
        blank=True,
        null=True
    )
    
    frequency = models.CharField(
        _('养护频率'),
        max_length=20,
        choices=Frequency.choices,
        default=Frequency.QUARTERLY
    )
    custom_days = models.PositiveIntegerField(_('自定义周期(天)'), default=90)
    
    effective_date = models.DateField(_('生效日期'))
    expiry_date = models.DateField(_('到期日期'), blank=True, null=True)
    
    maintenance_items = models.TextField(_('养护项目'), blank=True, null=True)
    description = models.TextField(_('计划说明'), blank=True, null=True)
    
    responsible_role = models.CharField(
        _('负责角色'),
        max_length=20,
        choices=RoleChoices.choices,
        blank=True,
        null=True
    )
    
    is_active = models.BooleanField(_('是否启用'), default=True)
    status = models.CharField(
        _('状态'),
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT
    )

    class Meta:
        verbose_name = _('养护计划')
        verbose_name_plural = _('养护计划')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.plan_code} - {self.title}'

    def save(self, *args, **kwargs):
        if not self.plan_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'MP' + today.strftime('%Y%m%d')
            count = MaintenancePlan.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.plan_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)


class MaintenanceRecord(TimeStampedModel):
    class Status(models.TextChoices):
        SCHEDULED = 'scheduled', _('已排期')
        IN_PROGRESS = 'in_progress', _('进行中')
        COMPLETED = 'completed', _('已完成')

    record_code = models.CharField(_('记录编号'), max_length=50, unique=True, blank=True)
    plan = models.ForeignKey(
        MaintenancePlan,
        on_delete=models.SET_NULL,
        related_name='records',
        verbose_name=_('关联养护计划'),
        blank=True,
        null=True
    )
    
    facility = models.ForeignKey(
        Facility,
        on_delete=models.CASCADE,
        related_name='maintenance_records',
        verbose_name=_('设施')
    )
    
    title = models.CharField(_('养护标题'), max_length=200)
    maintenance_type = models.CharField(_('养护类型'), max_length=100, blank=True, null=True)
    
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='maintenance_records',
        verbose_name=_('养护人'),
        blank=True,
        null=True
    )
    
    scheduled_date = models.DateField(_('计划日期'))
    actual_date = models.DateField(_('实际日期'), blank=True, null=True)
    
    maintenance_items = models.TextField(_('养护项目明细'), blank=True, null=True)
    materials_used = models.TextField(_('使用材料'), blank=True, null=True)
    labor_hours = models.DecimalField(_('工时'), max_digits=5, decimal_places=1, default=0)
    material_cost = models.DecimalField(_('材料费用'), max_digits=10, decimal_places=2, default=0)
    labor_cost = models.DecimalField(_('人工费用'), max_digits=10, decimal_places=2, default=0)
    total_cost = models.DecimalField(_('总费用'), max_digits=12, decimal_places=2, default=0)
    
    before_condition = models.TextField(_('养护前状况'), blank=True, null=True)
    after_condition = models.TextField(_('养护后状况'), blank=True, null=True)
    
    result = models.TextField(_('养护结果'), blank=True, null=True)
    remarks = models.TextField(_('备注'), blank=True, null=True)
    
    status = models.CharField(
        _('状态'),
        max_length=20,
        choices=Status.choices,
        default=Status.SCHEDULED
    )

    class Meta:
        verbose_name = _('养护记录')
        verbose_name_plural = _('养护记录')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.record_code} - {self.title}'

    def save(self, *args, **kwargs):
        if not self.record_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'MR' + today.strftime('%Y%m%d')
            count = MaintenanceRecord.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.record_code = f'{prefix}{count:04d}'
        
        self.total_cost = self.material_cost + self.labor_cost
        super().save(*args, **kwargs)
