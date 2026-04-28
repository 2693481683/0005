from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.core.models import TimeStampedModel, StatusMixin
from apps.users.models import Area, Department
from apps.core.models import FacilityCategory


class BudgetType(models.Model):
    name = models.CharField(_('预算类型'), max_length=100)
    code = models.CharField(_('类型代码'), max_length=50, unique=True)
    description = models.TextField(_('描述'), blank=True, null=True)
    is_active = models.BooleanField(_('是否启用'), default=True)
    sort_order = models.PositiveIntegerField(_('排序'), default=0)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('预算类型')
        verbose_name_plural = _('预算类型')
        ordering = ['sort_order', 'code']

    def __str__(self):
        return self.name


class AreaBudget(TimeStampedModel):
    area = models.ForeignKey(
        Area,
        on_delete=models.PROTECT,
        related_name='budgets',
        verbose_name=_('区域'),
        blank=True,
        null=True,
        help_text=_('为空时表示全校预算')
    )
    budget_type = models.ForeignKey(
        BudgetType,
        on_delete=models.PROTECT,
        related_name='area_budgets',
        verbose_name=_('预算类型')
    )
    year = models.PositiveIntegerField(_('年度'))
    period = models.CharField(_('期间'), max_length=20, default='全年')
    
    total_amount = models.DecimalField(_('预算总额'), max_digits=14, decimal_places=2, default=0)
    allocated_amount = models.DecimalField(_('已分配金额'), max_digits=14, decimal_places=2, default=0)
    used_amount = models.DecimalField(_('已使用金额'), max_digits=14, decimal_places=2, default=0)
    frozen_amount = models.DecimalField(_('冻结金额'), max_digits=14, decimal_places=2, default=0)
    
    warning_threshold = models.DecimalField(
        _('预警阈值(%)'),
        max_digits=5,
        decimal_places=2,
        default=80,
        help_text=_('预算使用比例超过此值时触发预警')
    )
    critical_threshold = models.DecimalField(
        _('临界阈值(%)'),
        max_digits=5,
        decimal_places=2,
        default=95,
        help_text=_('预算使用比例超过此值时触发临界预警')
    )
    
    description = models.TextField(_('预算说明'), blank=True, null=True)
    is_active = models.BooleanField(_('是否启用'), default=True)
    
    class Meta:
        verbose_name = _('区域预算')
        verbose_name_plural = _('区域预算')
        unique_together = ['area', 'budget_type', 'year', 'period']
        ordering = ['-year', 'area', 'budget_type']

    def __str__(self):
        area_name = self.area.name if self.area else '全校'
        return f'{area_name} - {self.budget_type.name} - {self.year}年'

    @property
    def remaining_amount(self):
        return self.total_amount - self.used_amount - self.frozen_amount

    @property
    def available_amount(self):
        return self.total_amount - self.allocated_amount

    @property
    def utilization_percentage(self):
        if self.total_amount > 0:
            return (self.used_amount / self.total_amount) * 100
        return 0

    @property
    def allocation_percentage(self):
        if self.total_amount > 0:
            return (self.allocated_amount / self.total_amount) * 100
        return 0

    @property
    def is_warning(self):
        return self.utilization_percentage >= self.warning_threshold

    @property
    def is_critical(self):
        return self.utilization_percentage >= self.critical_threshold

    @property
    def is_over_budget(self):
        return self.used_amount > self.total_amount


class CategoryBudget(TimeStampedModel):
    area_budget = models.ForeignKey(
        AreaBudget,
        on_delete=models.CASCADE,
        related_name='category_budgets',
        verbose_name=_('区域预算')
    )
    category = models.ForeignKey(
        FacilityCategory,
        on_delete=models.PROTECT,
        related_name='budgets',
        verbose_name=_('设施分类')
    )
    
    total_amount = models.DecimalField(_('分类预算总额'), max_digits=14, decimal_places=2, default=0)
    used_amount = models.DecimalField(_('已使用金额'), max_digits=14, decimal_places=2, default=0)
    frozen_amount = models.DecimalField(_('冻结金额'), max_digits=14, decimal_places=2, default=0)
    
    warning_threshold = models.DecimalField(
        _('预警阈值(%)'),
        max_digits=5,
        decimal_places=2,
        default=80
    )
    
    is_active = models.BooleanField(_('是否启用'), default=True)

    class Meta:
        verbose_name = _('分类预算')
        verbose_name_plural = _('分类预算')
        unique_together = ['area_budget', 'category']
        ordering = ['category']

    def __str__(self):
        return f'{self.area_budget} - {self.category.name}'

    @property
    def remaining_amount(self):
        return self.total_amount - self.used_amount - self.frozen_amount

    @property
    def utilization_percentage(self):
        if self.total_amount > 0:
            return (self.used_amount / self.total_amount) * 100
        return 0

    @property
    def is_warning(self):
        return self.utilization_percentage >= self.warning_threshold


class BudgetAdjustment(TimeStampedModel, StatusMixin):
    class AdjustmentType(models.TextChoices):
        INCREASE = 'increase', _('预算增加')
        DECREASE = 'decrease', _('预算减少')
        TRANSFER = 'transfer', _('预算划转')

    adjustment_code = models.CharField(_('调整单号'), max_length=50, unique=True, blank=True)
    adjustment_type = models.CharField(
        _('调整类型'),
        max_length=20,
        choices=AdjustmentType.choices
    )
    
    source_area_budget = models.ForeignKey(
        AreaBudget,
        on_delete=models.SET_NULL,
        related_name='adjustments_out',
        verbose_name=_('源预算'),
        blank=True,
        null=True,
        help_text=_('划转时必填')
    )
    target_area_budget = models.ForeignKey(
        AreaBudget,
        on_delete=models.SET_NULL,
        related_name='adjustments_in',
        verbose_name=_('目标预算'),
        blank=True,
        null=True
    )
    
    amount = models.DecimalField(_('调整金额'), max_digits=14, decimal_places=2)
    
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='budget_adjustments',
        verbose_name=_('申请人')
    )
    
    reason = models.TextField(_('调整原因'))
    attachment = models.FileField(_('附件'), upload_to='budget_adjustments/', blank=True, null=True)
    
    rejection_reason = models.TextField(_('拒绝原因'), blank=True, null=True)
    approval_remarks = models.TextField(_('审批备注'), blank=True, null=True)

    class Meta:
        verbose_name = _('预算调整')
        verbose_name_plural = _('预算调整')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.adjustment_code} - {self.get_adjustment_type_display()}'

    def save(self, *args, **kwargs):
        if not self.adjustment_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'BA' + today.strftime('%Y%m%d')
            count = BudgetAdjustment.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.adjustment_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)


class BudgetTransaction(TimeStampedModel):
    class TransactionType(models.TextChoices):
        PURCHASE = 'purchase', _('采购支出')
        MAINTENANCE = 'maintenance', _('维修支出')
        INSPECTION = 'inspection', _('巡检支出')
        OTHER = 'other', _('其他支出')
        ADJUSTMENT = 'adjustment', _('预算调整')
        RETURN = 'return', _('退回')

    transaction_code = models.CharField(_('交易单号'), max_length=50, unique=True, blank=True)
    
    area_budget = models.ForeignKey(
        AreaBudget,
        on_delete=models.PROTECT,
        related_name='transactions',
        verbose_name=_('关联预算')
    )
    category_budget = models.ForeignKey(
        CategoryBudget,
        on_delete=models.SET_NULL,
        related_name='transactions',
        verbose_name=_('关联分类预算'),
        blank=True,
        null=True
    )
    
    transaction_type = models.CharField(
        _('交易类型'),
        max_length=20,
        choices=TransactionType.choices
    )
    
    amount = models.DecimalField(_('交易金额'), max_digits=14, decimal_places=2)
    is_debit = models.BooleanField(_('是否支出'), default=True)
    
    related_model = models.CharField(_('关联模块'), max_length=50, blank=True, null=True)
    related_id = models.BigIntegerField(_('关联记录ID'), blank=True, null=True)
    
    description = models.TextField(_('交易描述'))
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='budget_transactions',
        verbose_name=_('操作人'),
        blank=True,
        null=True
    )
    
    before_amount = models.DecimalField(_('交易前余额'), max_digits=14, decimal_places=2)
    after_amount = models.DecimalField(_('交易后余额'), max_digits=14, decimal_places=2)

    class Meta:
        verbose_name = _('预算交易记录')
        verbose_name_plural = _('预算交易记录')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.transaction_code} - {self.get_transaction_type_display()}'

    def save(self, *args, **kwargs):
        if not self.transaction_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'BT' + today.strftime('%Y%m%d')
            count = BudgetTransaction.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.transaction_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)


class BudgetWarning(TimeStampedModel):
    class WarningLevel(models.TextChoices):
        INFO = 'info', _('提示')
        WARNING = 'warning', _('警告')
        CRITICAL = 'critical', _('严重')

    area_budget = models.ForeignKey(
        AreaBudget,
        on_delete=models.CASCADE,
        related_name='warnings',
        verbose_name=_('关联预算')
    )
    category_budget = models.ForeignKey(
        CategoryBudget,
        on_delete=models.SET_NULL,
        related_name='warnings',
        verbose_name=_('关联分类预算'),
        blank=True,
        null=True
    )
    
    warning_level = models.CharField(
        _('预警级别'),
        max_length=20,
        choices=WarningLevel.choices,
        default=WarningLevel.WARNING
    )
    
    message = models.TextField(_('预警消息'))
    utilization_percentage = models.DecimalField(_('当前使用比例(%)'), max_digits=5, decimal_places=2)
    threshold = models.DecimalField(_('触发阈值(%)'), max_digits=5, decimal_places=2)
    
    is_read = models.BooleanField(_('是否已读'), default=False)
    is_handled = models.BooleanField(_('是否已处理'), default=False)
    handled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='budget_warnings_handled',
        verbose_name=_('处理人'),
        blank=True,
        null=True
    )
    handled_at = models.DateTimeField(_('处理时间'), blank=True, null=True)
    handling_remarks = models.TextField(_('处理备注'), blank=True, null=True)

    class Meta:
        verbose_name = _('预算预警')
        verbose_name_plural = _('预算预警')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.area_budget} - {self.get_warning_level_display()}'
