from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings


class RoleChoices(models.TextChoices):
    ADMIN = 'admin', _('系统管理员')
    DEPARTMENT_HEAD = 'dept_head', _('部门负责人')
    AREA_MANAGER = 'area_manager', _('区域负责人')
    STAFF = 'staff', _('普通员工')
    MAINTENANCE = 'maintenance', _('维修人员')
    WAREHOUSE = 'warehouse', _('仓库管理员')
    FINANCE = 'finance', _('财务人员')


class StatusMixin(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', _('草稿')
        PENDING = 'pending', _('待审批')
        APPROVING = 'approving', _('审批中')
        APPROVED = 'approved', _('已通过')
        REJECTED = 'rejected', _('已拒绝')
        CANCELLED = 'cancelled', _('已取消')
        COMPLETED = 'completed', _('已完成')

    status = models.CharField(
        _('状态'),
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT
    )

    class Meta:
        abstract = True


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='%(class)s_created',
        verbose_name=_('创建人'),
        blank=True,
        null=True
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='%(class)s_updated',
        verbose_name=_('更新人'),
        blank=True,
        null=True
    )

    class Meta:
        abstract = True
        ordering = ['-created_at']


class ApprovalStep(models.Model):
    class StepType(models.TextChoices):
        PURCHASE = 'purchase', _('采购审批')
        BUDGET_EXCEED = 'budget_exceed', _('预算超支审批')
        BORROW = 'borrow', _('借用审批')
        TRANSFER = 'transfer', _('调拨审批')
        MAINTENANCE = 'maintenance', _('维修审批')
        DISPOSAL = 'disposal', _('报废审批')
        ALLOCATION = 'allocation', _('分配审批')
        INVENTORY = 'inventory', _('入库审批')

    step_type = models.CharField(
        _('步骤类型'),
        max_length=20,
        choices=StepType.choices
    )
    step_order = models.PositiveIntegerField(_('步骤顺序'))
    name = models.CharField(_('步骤名称'), max_length=100)
    approver_role = models.CharField(
        _('审批人角色'),
        max_length=20,
        choices=RoleChoices.choices,
        blank=True,
        null=True
    )
    require_department_head = models.BooleanField(_('需要部门负责人审批'), default=False)
    require_area_manager = models.BooleanField(_('需要区域负责人审批'), default=False)
    require_finance = models.BooleanField(_('需要财务审批'), default=False)
    is_active = models.BooleanField(_('是否启用'), default=True)
    description = models.TextField(_('描述'), blank=True, null=True)

    class Meta:
        verbose_name = _('审批步骤配置')
        verbose_name_plural = _('审批步骤配置')
        ordering = ['step_type', 'step_order']
        unique_together = ['step_type', 'step_order']

    def __str__(self):
        return f'{self.get_step_type_display()} - 第{self.step_order}步: {self.name}'


class FacilityCategory(models.Model):
    name = models.CharField(_('分类名称'), max_length=100)
    code = models.CharField(_('分类代码'), max_length=50, unique=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='children',
        verbose_name=_('上级分类')
    )
    description = models.TextField(_('描述'), blank=True, null=True)
    inspection_cycle_days = models.PositiveIntegerField(_('巡检周期(天)'), default=30)
    maintenance_cycle_days = models.PositiveIntegerField(_('养护周期(天)'), default=90)
    expected_lifespan_years = models.PositiveIntegerField(_('预期使用年限'), default=5)
    is_active = models.BooleanField(_('是否启用'), default=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('设施分类')
        verbose_name_plural = _('设施分类')
        ordering = ['code']

    def __str__(self):
        return self.name


class Supplier(models.Model):
    name = models.CharField(_('供应商名称'), max_length=200)
    code = models.CharField(_('供应商代码'), max_length=50, unique=True)
    contact_person = models.CharField(_('联系人'), max_length=100, blank=True, null=True)
    phone = models.CharField(_('联系电话'), max_length=20, blank=True, null=True)
    address = models.CharField(_('地址'), max_length=500, blank=True, null=True)
    email = models.EmailField(_('邮箱'), blank=True, null=True)
    business_license = models.ImageField(_('营业执照'), upload_to='suppliers/', blank=True, null=True)
    description = models.TextField(_('描述'), blank=True, null=True)
    rating = models.PositiveIntegerField(_('评分'), default=3, help_text=_('1-5分'))
    is_active = models.BooleanField(_('是否启用'), default=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('供应商')
        verbose_name_plural = _('供应商')
        ordering = ['code']

    def __str__(self):
        return self.name
