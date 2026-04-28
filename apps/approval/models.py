from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.utils import timezone

from apps.core.models import TimeStampedModel, RoleChoices


class ApprovalFlow(TimeStampedModel):
    class FlowType(models.TextChoices):
        PURCHASE = 'purchase', _('采购审批')
        BUDGET_EXCEED = 'budget_exceed', _('预算超支审批')
        BORROW = 'borrow', _('借用审批')
        TRANSFER = 'transfer', _('调拨审批')
        MAINTENANCE = 'maintenance', _('维修审批')
        DISPOSAL = 'disposal', _('报废审批')
        ALLOCATION = 'allocation', _('分配审批')
        INVENTORY = 'inventory', _('入库审批')
        BUDGET_ADJUSTMENT = 'budget_adjustment', _('预算调整审批')
        CUSTOM = 'custom', _('自定义审批')

    name = models.CharField(_('流程名称'), max_length=100)
    code = models.CharField(_('流程代码'), max_length=50, unique=True)
    
    flow_type = models.CharField(
        _('流程类型'),
        max_length=30,
        choices=FlowType.choices,
        default=FlowType.CUSTOM
    )
    
    description = models.TextField(_('流程描述'), blank=True, null=True)
    
    is_active = models.BooleanField(_('是否启用'), default=True)
    is_default = models.BooleanField(_('是否默认流程'), default=False)
    
    sort_order = models.PositiveIntegerField(_('排序'), default=0)
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='created_flows',
        verbose_name=_('创建人'),
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = _('审批流程')
        verbose_name_plural = _('审批流程')
        ordering = ['flow_type', 'sort_order']

    def __str__(self):
        return self.name

    def get_first_step(self):
        return self.steps.filter(is_active=True).order_by('step_order').first()

    def get_step_by_order(self, step_order):
        try:
            return self.steps.get(step_order=step_order, is_active=True)
        except ApprovalStep.DoesNotExist:
            return None

    def get_total_steps(self):
        return self.steps.filter(is_active=True).count()


class ApprovalStep(TimeStampedModel):
    class StepType(models.TextChoices):
        ROLE = 'role', _('指定角色')
        USER = 'user', _('指定用户')
        DEPARTMENT_HEAD = 'dept_head', _('部门负责人')
        AREA_MANAGER = 'area_manager', _('区域负责人')
        FINANCE = 'finance', _('财务人员')
        ADMIN = 'admin', _('管理员')
        ANY = 'any', _('任意审批人')

    class ApprovalMode(models.TextChoices):
        OR = 'or', _('或签（一人通过即可）')
        AND = 'and', _('会签（全部通过才行）')
        SINGLE = 'single', _('单人审批')

    flow = models.ForeignKey(
        ApprovalFlow,
        on_delete=models.CASCADE,
        related_name='steps',
        verbose_name=_('所属流程')
    )
    
    name = models.CharField(_('步骤名称'), max_length=100)
    step_order = models.PositiveIntegerField(_('步骤顺序'))
    
    step_type = models.CharField(
        _('审批类型'),
        max_length=20,
        choices=StepType.choices,
        default=StepType.ROLE
    )
    approval_mode = models.CharField(
        _('审批模式'),
        max_length=20,
        choices=ApprovalMode.choices,
        default=ApprovalMode.SINGLE
    )
    
    role = models.CharField(
        _('审批角色'),
        max_length=20,
        choices=RoleChoices.choices,
        blank=True,
        null=True
    )
    approvers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='approval_steps',
        verbose_name=_('审批人'),
        blank=True
    )
    
    min_approvers = models.PositiveIntegerField(_('最少审批人数'), default=1)
    
    timeout_days = models.PositiveIntegerField(_('超时天数'), default=3, help_text=_('超过此天数自动提醒'))
    auto_approve_days = models.PositiveIntegerField(
        _('自动通过天数'),
        blank=True,
        null=True,
        help_text=_('超过此天数自动通过，为空则不自动通过')
    )
    
    is_skippable = models.BooleanField(_('是否可跳过'), default=False)
    is_optional = models.BooleanField(_('是否可选'), default=False)
    
    requires_comment = models.BooleanField(_('是否必须填写意见'), default=False)
    requires_attachment = models.BooleanField(_('是否必须上传附件'), default=False)
    
    approval_conditions = models.TextField(
        _('审批条件'),
        blank=True,
        null=True,
        help_text=_('JSON格式的条件表达式')
    )
    
    is_active = models.BooleanField(_('是否启用'), default=True)
    description = models.TextField(_('步骤描述'), blank=True, null=True)

    class Meta:
        verbose_name = _('审批步骤')
        verbose_name_plural = _('审批步骤')
        ordering = ['flow', 'step_order']
        unique_together = ['flow', 'step_order']

    def __str__(self):
        return f'{self.flow.name} - 第{self.step_order}步: {self.name}'


class ApprovalInstance(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = 'draft', _('草稿')
        PENDING = 'pending', _('待提交')
        IN_PROGRESS = 'in_progress', _('审批中')
        APPROVED = 'approved', _('已通过')
        REJECTED = 'rejected', _('已拒绝')
        WITHDRAWN = 'withdrawn', _('已撤回')
        CANCELLED = 'cancelled', _('已取消')

    flow = models.ForeignKey(
        ApprovalFlow,
        on_delete=models.PROTECT,
        related_name='instances',
        verbose_name=_('使用流程')
    )
    
    instance_code = models.CharField(_('审批单号'), max_length=50, unique=True, blank=True)
    title = models.CharField(_('审批标题'), max_length=200)
    
    related_model = models.CharField(_('关联模块'), max_length=50)
    related_id = models.BigIntegerField(_('关联记录ID'))
    related_code = models.CharField(_('关联业务单号'), max_length=50, blank=True, null=True)
    
    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='approval_applications',
        verbose_name=_('申请人')
    )
    applicant_department = models.ForeignKey(
        'users.Department',
        on_delete=models.SET_NULL,
        related_name='approval_applications',
        verbose_name=_('申请部门'),
        blank=True,
        null=True
    )
    
    status = models.CharField(
        _('审批状态'),
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT
    )
    
    current_step = models.ForeignKey(
        ApprovalStep,
        on_delete=models.SET_NULL,
        related_name='current_instances',
        verbose_name=_('当前步骤'),
        blank=True,
        null=True
    )
    current_step_order = models.PositiveIntegerField(_('当前步骤序号'), default=0)
    
    total_steps = models.PositiveIntegerField(_('总步骤数'), default=0)
    completed_steps = models.PositiveIntegerField(_('已完成步骤数'), default=0)
    
    submitted_at = models.DateTimeField(_('提交时间'), blank=True, null=True)
    completed_at = models.DateTimeField(_('完成时间'), blank=True, null=True)
    
    amount = models.DecimalField(
        _('涉及金额'),
        max_digits=14,
        decimal_places=2,
        blank=True,
        null=True,
        help_text=_('用于金额相关的审批条件判断')
    )
    
    urgent = models.BooleanField(_('是否紧急'), default=False)
    confidential = models.BooleanField(_('是否保密'), default=False)
    
    rejection_reason = models.TextField(_('拒绝原因'), blank=True, null=True)
    withdrawal_reason = models.TextField(_('撤回原因'), blank=True, null=True)
    
    extra_data = models.JSONField(_('扩展数据'), blank=True, null=True)

    class Meta:
        verbose_name = _('审批实例')
        verbose_name_plural = _('审批实例')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['related_model', 'related_id']),
            models.Index(fields=['applicant', '-created_at']),
        ]

    def __str__(self):
        return f'{self.instance_code} - {self.title}'

    def save(self, *args, **kwargs):
        if not self.instance_code:
            from django.utils import timezone
            today = timezone.now()
            prefix = 'AP' + today.strftime('%Y%m%d')
            count = ApprovalInstance.objects.filter(
                created_at__year=today.year,
                created_at__month=today.month,
                created_at__day=today.day
            ).count() + 1
            self.instance_code = f'{prefix}{count:04d}'
        super().save(*args, **kwargs)

    @property
    def progress_percentage(self):
        if self.total_steps > 0:
            return (self.completed_steps / self.total_steps) * 100
        return 0

    def submit(self):
        if self.status != self.Status.DRAFT and self.status != self.Status.PENDING:
            return False
        
        first_step = self.flow.get_first_step()
        if first_step:
            self.current_step = first_step
            self.current_step_order = first_step.step_order
            self.total_steps = self.flow.get_total_steps()
        
        self.status = self.Status.IN_PROGRESS
        self.submitted_at = timezone.now()
        self.save()
        
        return True

    def withdraw(self, reason=''):
        if self.status != self.Status.IN_PROGRESS:
            return False
        
        self.status = self.Status.WITHDRAWN
        if reason:
            self.withdrawal_reason = reason
        self.save()
        
        return True

    def approve(self, step_instance, remarks='', operator=None):
        next_step_order = self.current_step_order + 1
        next_step = self.flow.get_step_by_order(next_step_order)
        
        if next_step:
            self.current_step = next_step
            self.current_step_order = next_step_order
            self.completed_steps = step_instance.step_order
        else:
            self.status = self.Status.APPROVED
            self.current_step = None
            self.completed_steps = self.total_steps
            self.completed_at = timezone.now()
        
        self.save()
        return True

    def reject(self, step_instance, reason='', operator=None):
        self.status = self.Status.REJECTED
        if reason:
            self.rejection_reason = reason
        self.completed_at = timezone.now()
        self.save()
        return True


class ApprovalStepInstance(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = 'pending', _('待审批')
        IN_PROGRESS = 'in_progress', _('审批中')
        APPROVED = 'approved', _('已通过')
        REJECTED = 'rejected', _('已拒绝')
        SKIPPED = 'skipped', _('已跳过')
        WITHDRAWN = 'withdrawn', _('已撤回')

    approval_instance = models.ForeignKey(
        ApprovalInstance,
        on_delete=models.CASCADE,
        related_name='step_instances',
        verbose_name=_('审批实例')
    )
    
    step = models.ForeignKey(
        ApprovalStep,
        on_delete=models.PROTECT,
        related_name='instances',
        verbose_name=_('审批步骤')
    )
    step_order = models.PositiveIntegerField(_('步骤顺序'))
    
    status = models.CharField(
        _('状态'),
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    
    started_at = models.DateTimeField(_('开始时间'), blank=True, null=True)
    completed_at = models.DateTimeField(_('完成时间'), blank=True, null=True)
    
    required_approvers_count = models.PositiveIntegerField(_('应审批人数'), default=0)
    actual_approvers_count = models.PositiveIntegerField(_('已审批人数'), default=0)
    approved_count = models.PositiveIntegerField(_('通过人数'), default=0)
    rejected_count = models.PositiveIntegerField(_('拒绝人数'), default=0)
    
    auto_approve_at = models.DateTimeField(_('自动通过时间'), blank=True, null=True)

    class Meta:
        verbose_name = _('步骤实例')
        verbose_name_plural = _('步骤实例')
        ordering = ['approval_instance', 'step_order']

    def __str__(self):
        return f'{self.approval_instance.instance_code} - 第{self.step_order}步'

    def start(self):
        self.status = self.Status.IN_PROGRESS
        self.started_at = timezone.now()
        self.save()

    def is_approved(self):
        if self.step.approval_mode == ApprovalStep.ApprovalMode.OR:
            return self.approved_count >= 1
        elif self.step.approval_mode == ApprovalStep.ApprovalMode.AND:
            return self.approved_count >= self.required_approvers_count
        else:
            return self.approved_count >= self.step.min_approvers

    def is_rejected(self):
        return self.rejected_count >= 1


class ApprovalAction(TimeStampedModel):
    class ActionType(models.TextChoices):
        APPROVE = 'approve', _('通过')
        REJECT = 'reject', _('拒绝')
        TRANSFER = 'transfer', _('转批')
        DELEGATE = 'delegate', _('委托')
        COMMENT = 'comment', _('加签')
        SKIP = 'skip', _('跳过')

    step_instance = models.ForeignKey(
        ApprovalStepInstance,
        on_delete=models.CASCADE,
        related_name='actions',
        verbose_name=_('步骤实例')
    )
    
    approver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='approval_actions',
        verbose_name=_('审批人')
    )
    
    action_type = models.CharField(
        _('操作类型'),
        max_length=20,
        choices=ActionType.choices
    )
    
    remarks = models.TextField(_('审批意见'), blank=True, null=True)
    attachment = models.FileField(_('附件'), upload_to='approvals/', blank=True, null=True)
    
    action_time = models.DateTimeField(_('操作时间'), auto_now_add=True)
    
    original_approver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='delegated_actions',
        verbose_name=_('原审批人'),
        blank=True,
        null=True,
        help_text=_('委托审批时记录原审批人')
    )
    
    transferred_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='received_transfers',
        verbose_name=_('转批人'),
        blank=True,
        null=True
    )
    
    ip_address = models.CharField(_('IP地址'), max_length=50, blank=True, null=True)
    user_agent = models.CharField(_('用户代理'), max_length=500, blank=True, null=True)

    class Meta:
        verbose_name = _('审批操作')
        verbose_name_plural = _('审批操作')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.approver} - {self.get_action_type_display()}'


class ApprovalLog(TimeStampedModel):
    class LogType(models.TextChoices):
        SUBMIT = 'submit', _('提交审批')
        WITHDRAW = 'withdraw', _('撤回审批')
        APPROVE = 'approve', _('通过')
        REJECT = 'reject', _('拒绝')
        TRANSFER = 'transfer', _('转批')
        DELEGATE = 'delegate', _('委托')
        SKIP = 'skip', _('跳过')
        COMMENT = 'comment', _('加签')
        AUTO_APPROVE = 'auto_approve', _('自动通过')
        SYSTEM = 'system', _('系统操作')

    approval_instance = models.ForeignKey(
        ApprovalInstance,
        on_delete=models.CASCADE,
        related_name='logs',
        verbose_name=_('审批实例')
    )
    
    log_type = models.CharField(
        _('日志类型'),
        max_length=20,
        choices=LogType.choices
    )
    
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='approval_logs',
        verbose_name=_('操作人'),
        blank=True,
        null=True
    )
    
    step_name = models.CharField(_('步骤名称'), max_length=100, blank=True, null=True)
    step_order = models.PositiveIntegerField(_('步骤序号'), blank=True, null=True)
    
    before_status = models.CharField(
        _('操作前状态'),
        max_length=20,
        choices=ApprovalInstance.Status.choices,
        blank=True,
        null=True
    )
    after_status = models.CharField(
        _('操作后状态'),
        max_length=20,
        choices=ApprovalInstance.Status.choices,
        blank=True,
        null=True
    )
    
    remarks = models.TextField(_('操作说明'), blank=True, null=True)
    
    ip_address = models.CharField(_('IP地址'), max_length=50, blank=True, null=True)
    user_agent = models.CharField(_('用户代理'), max_length=500, blank=True, null=True)

    class Meta:
        verbose_name = _('审批日志')
        verbose_name_plural = _('审批日志')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.approval_instance.instance_code} - {self.get_log_type_display()}'


class ApprovalCC(TimeStampedModel):
    approval_instance = models.ForeignKey(
        ApprovalInstance,
        on_delete=models.CASCADE,
        related_name='cc_users',
        verbose_name=_('审批实例')
    )
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='cc_approvals',
        verbose_name=_('抄送人')
    )
    
    is_read = models.BooleanField(_('是否已读'), default=False)
    read_at = models.DateTimeField(_('阅读时间'), blank=True, null=True)
    
    remarks = models.TextField(_('备注'), blank=True, null=True)

    class Meta:
        verbose_name = _('审批抄送')
        verbose_name_plural = _('审批抄送')
        unique_together = ['approval_instance', 'user']
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.approval_instance} - {self.user}'
