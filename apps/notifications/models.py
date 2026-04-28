from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.utils import timezone

from apps.core.models import TimeStampedModel


class NotificationType(models.Model):
    name = models.CharField(_('类型名称'), max_length=100)
    code = models.CharField(_('类型代码'), max_length=50, unique=True)
    description = models.TextField(_('描述'), blank=True, null=True)
    
    is_active = models.BooleanField(_('是否启用'), default=True)
    is_urgent = models.BooleanField(_('是否紧急'), default=False)
    
    icon = models.CharField(_('图标'), max_length=50, default='bell', help_text=_('FontAwesome图标名称'))
    color = models.CharField(_('颜色'), max_length=20, default='primary', help_text=_('Bootstrap颜色类'))
    
    default_priority = models.PositiveIntegerField(_('默认优先级'), default=5, help_text=_('1-10，越高越优先'))
    
    requires_ack = models.BooleanField(_('需要确认'), default=False)
    can_dismiss = models.BooleanField(_('可驳回'), default=True)
    
    email_template = models.CharField(_('邮件模板'), max_length=100, blank=True, null=True)
    sms_template = models.CharField(_('短信模板'), max_length=100, blank=True, null=True)
    
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('通知类型')
        verbose_name_plural = _('通知类型')
        ordering = ['-is_urgent', 'default_priority']

    def __str__(self):
        return self.name


class Notification(TimeStampedModel):
    class Priority(models.TextChoices):
        LOW = 'low', _('低')
        NORMAL = 'normal', _('普通')
        HIGH = 'high', _('高')
        URGENT = 'urgent', _('紧急')

    class Status(models.TextChoices):
        UNREAD = 'unread', _('未读')
        READ = 'read', _('已读')
        ACKNOWLEDGED = 'acknowledged', _('已确认')
        DISMISSED = 'dismissed', _('已驳回')

    notification_type = models.ForeignKey(
        NotificationType,
        on_delete=models.PROTECT,
        related_name='notifications',
        verbose_name=_('通知类型')
    )
    
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name=_('接收人')
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='sent_notifications',
        verbose_name=_('发送人'),
        blank=True,
        null=True
    )
    
    title = models.CharField(_('通知标题'), max_length=200)
    content = models.TextField(_('通知内容'))
    brief = models.CharField(_('简短描述'), max_length=500, blank=True, null=True)
    
    priority = models.CharField(
        _('优先级'),
        max_length=20,
        choices=Priority.choices,
        default=Priority.NORMAL
    )
    
    status = models.CharField(
        _('状态'),
        max_length=20,
        choices=Status.choices,
        default=Status.UNREAD
    )
    
    related_model = models.CharField(_('关联模块'), max_length=50, blank=True, null=True)
    related_id = models.BigIntegerField(_('关联记录ID'), blank=True, null=True)
    related_url = models.URLField(_('关联链接'), max_length=500, blank=True, null=True)
    
    scheduled_at = models.DateTimeField(_('定时发送时间'), blank=True, null=True)
    sent_at = models.DateTimeField(_('发送时间'), blank=True, null=True)
    read_at = models.DateTimeField(_('阅读时间'), blank=True, null=True)
    acknowledged_at = models.DateTimeField(_('确认时间'), blank=True, null=True)
    
    expires_at = models.DateTimeField(_('过期时间'), blank=True, null=True)
    
    is_urgent = models.BooleanField(_('是否紧急'), default=False)
    is_read = models.BooleanField(_('是否已读'), default=False)
    
    ack_remarks = models.TextField(_('确认备注'), blank=True, null=True)
    dismissal_remarks = models.TextField(_('驳回备注'), blank=True, null=True)
    
    email_sent = models.BooleanField(_('邮件已发送'), default=False)
    email_sent_at = models.DateTimeField(_('邮件发送时间'), blank=True, null=True)
    sms_sent = models.BooleanField(_('短信已发送'), default=False)
    sms_sent_at = models.DateTimeField(_('短信发送时间'), blank=True, null=True)

    class Meta:
        verbose_name = _('通知消息')
        verbose_name_plural = _('通知消息')
        ordering = ['-is_urgent', '-created_at']
        indexes = [
            models.Index(fields=['recipient', '-created_at']),
            models.Index(fields=['recipient', 'is_read', '-created_at']),
        ]

    def __str__(self):
        return f'{self.title} - {self.recipient}'

    def mark_as_read(self):
        self.is_read = True
        self.status = self.Status.READ
        self.read_at = timezone.now()
        self.save(update_fields=['is_read', 'status', 'read_at'])

    def mark_as_acknowledged(self, remarks=''):
        self.status = self.Status.ACKNOWLEDGED
        self.acknowledged_at = timezone.now()
        if remarks:
            self.ack_remarks = remarks
        self.save(update_fields=['status', 'acknowledged_at', 'ack_remarks'])

    def dismiss(self, remarks=''):
        self.status = self.Status.DISMISSED
        if remarks:
            self.dismissal_remarks = remarks
        self.save(update_fields=['status', 'dismissal_remarks'])

    @property
    def is_expired(self):
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False


class ToDoItem(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = 'pending', _('待处理')
        IN_PROGRESS = 'in_progress', _('处理中')
        COMPLETED = 'completed', _('已完成')
        CANCELLED = 'cancelled', _('已取消')

    class Priority(models.TextChoices):
        LOW = 'low', _('低')
        NORMAL = 'normal', _('普通')
        HIGH = 'high', _('高')
        URGENT = 'urgent', _('紧急')

    title = models.CharField(_('待办标题'), max_length=200)
    description = models.TextField(_('待办描述'), blank=True, null=True)
    
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='todos',
        verbose_name=_('负责人')
    )
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='created_todos',
        verbose_name=_('创建人'),
        blank=True,
        null=True
    )
    
    priority = models.CharField(
        _('优先级'),
        max_length=20,
        choices=Priority.choices,
        default=Priority.NORMAL
    )
    status = models.CharField(
        _('状态'),
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    
    due_date = models.DateField(_('截止日期'), blank=True, null=True)
    due_time = models.TimeField(_('截止时间'), blank=True, null=True)
    
    related_model = models.CharField(_('关联模块'), max_length=50, blank=True, null=True)
    related_id = models.BigIntegerField(_('关联记录ID'), blank=True, null=True)
    related_url = models.URLField(_('关联链接'), max_length=500, blank=True, null=True)
    
    category = models.CharField(_('分类'), max_length=50, blank=True, null=True, help_text=_('如：审批、维修、借用等'))
    
    completed_at = models.DateTimeField(_('完成时间'), blank=True, null=True)
    completed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='completed_todos',
        verbose_name=_('完成人'),
        blank=True,
        null=True
    )
    completion_remarks = models.TextField(_('完成备注'), blank=True, null=True)
    
    tags = models.CharField(_('标签'), max_length=500, blank=True, null=True)
    
    is_important = models.BooleanField(_('是否重要'), default=False)
    is_urgent = models.BooleanField(_('是否紧急'), default=False)

    class Meta:
        verbose_name = _('待办事项')
        verbose_name_plural = _('待办事项')
        ordering = ['-is_urgent', '-is_important', 'due_date', '-created_at']

    def __str__(self):
        return self.title

    @property
    def is_overdue(self):
        if self.due_date and self.status != self.Status.COMPLETED:
            from django.utils import timezone
            today = timezone.now().date()
            return today > self.due_date
        return False

    def mark_as_completed(self, user=None, remarks=''):
        self.status = self.Status.COMPLETED
        self.completed_at = timezone.now()
        if user:
            self.completed_by = user
        if remarks:
            self.completion_remarks = remarks
        self.save()


class NotificationTemplate(models.Model):
    class TemplateType(models.TextChoices):
        EMAIL = 'email', _('邮件')
        SMS = 'sms', _('短信')
        IN_APP = 'in_app', _('站内消息')
        ALL = 'all', _('全部')

    name = models.CharField(_('模板名称'), max_length=100)
    code = models.CharField(_('模板代码'), max_length=50, unique=True)
    
    template_type = models.CharField(
        _('模板类型'),
        max_length=20,
        choices=TemplateType.choices,
        default=TemplateType.IN_APP
    )
    
    notification_type = models.ForeignKey(
        NotificationType,
        on_delete=models.SET_NULL,
        related_name='templates',
        verbose_name=_('关联通知类型'),
        blank=True,
        null=True
    )
    
    subject = models.CharField(_('主题/标题'), max_length=200, blank=True, null=True)
    content = models.TextField(_('模板内容'), help_text=_('支持变量替换，如：{{user_name}}, {{title}}'))
    
    is_active = models.BooleanField(_('是否启用'), default=True)
    description = models.TextField(_('描述'), blank=True, null=True)
    
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('通知模板')
        verbose_name_plural = _('通知模板')
        ordering = ['template_type', 'code']

    def __str__(self):
        return f'{self.name} ({self.get_template_type_display()})'

    def render(self, context=None):
        if not context:
            context = {}
        content = self.content
        for key, value in context.items():
            content = content.replace(f'{{{{{key}}}}}', str(value))
        return content


class SystemAlert(TimeStampedModel):
    class AlertType(models.TextChoices):
        MAINTENANCE_DUE = 'maintenance_due', _('维保到期')
        BORROW_OVERDUE = 'borrow_overdue', _('借用逾期')
        BUDGET_WARNING = 'budget_warning', _('预算预警')
        LOW_STOCK = 'low_stock', _('库存不足')
        INSPECTION_DUE = 'inspection_due', _('巡检到期')
        END_OF_LIFE = 'end_of_life', _('寿命到期')
        SYSTEM = 'system', _('系统通知')

    class Severity(models.TextChoices):
        INFO = 'info', _('提示')
        WARNING = 'warning', _('警告')
        CRITICAL = 'critical', _('严重')

    alert_type = models.CharField(
        _('预警类型'),
        max_length=30,
        choices=AlertType.choices
    )
    severity = models.CharField(
        _('严重程度'),
        max_length=20,
        choices=Severity.choices,
        default=Severity.WARNING
    )
    
    title = models.CharField(_('预警标题'), max_length=200)
    message = models.TextField(_('预警详情'))
    
    related_model = models.CharField(_('关联模块'), max_length=50, blank=True, null=True)
    related_id = models.BigIntegerField(_('关联记录ID'), blank=True, null=True)
    
    trigger_date = models.DateField(_('触发日期'), blank=True, null=True)
    due_date = models.DateField(_('截止日期'), blank=True, null=True)
    
    is_handled = models.BooleanField(_('是否已处理'), default=False)
    handled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='handled_alerts',
        verbose_name=_('处理人'),
        blank=True,
        null=True
    )
    handled_at = models.DateTimeField(_('处理时间'), blank=True, null=True)
    handling_remarks = models.TextField(_('处理备注'), blank=True, null=True)
    
    is_sent = models.BooleanField(_('是否已发送通知'), default=False)
    sent_at = models.DateTimeField(_('发送时间'), blank=True, null=True)
    
    count = models.PositiveIntegerField(_('重复次数'), default=1)

    class Meta:
        verbose_name = _('系统预警')
        verbose_name_plural = _('系统预警')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} ({self.get_severity_display()})'
