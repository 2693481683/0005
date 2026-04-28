from django.contrib import admin
from .models import (
    NotificationType, Notification, ToDoItem, NotificationTemplate, SystemAlert
)


@admin.register(NotificationType)
class NotificationTypeAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'code', 'description', 'is_active', 'is_urgent',
        'icon', 'color', 'default_priority',
        'requires_ack', 'can_dismiss',
        'created_at'
    ]
    list_filter = ['is_active', 'is_urgent', 'requires_ack', 'can_dismiss']
    search_fields = ['name', 'code', 'description']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-is_urgent', 'default_priority', 'code']
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'code', 'description', 'is_active')
        }),
        ('显示设置', {
            'fields': ('is_urgent', 'icon', 'color', 'default_priority')
        }),
        ('行为设置', {
            'fields': ('requires_ack', 'can_dismiss')
        }),
        ('模板设置', {
            'fields': ('email_template', 'sms_template')
        }),
    )


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = [
        'notification_type', 'recipient', 'sender', 'title',
        'priority', 'status', 'is_urgent', 'is_read',
        'scheduled_at', 'sent_at', 'read_at', 'acknowledged_at',
        'expires_at', 'created_at'
    ]
    list_filter = [
        'notification_type', 'priority', 'status', 'is_urgent', 'is_read',
        'email_sent', 'sms_sent', 'created_at'
    ]
    search_fields = [
        'title', 'content', 'brief', 'recipient__username',
        'recipient__first_name', 'sender__username',
        'related_model'
    ]
    readonly_fields = [
        'is_read', 'read_at', 'acknowledged_at',
        'sent_at', 'email_sent_at', 'sms_sent_at'
    ]
    ordering = ['-is_urgent', '-created_at']
    raw_id_fields = ['notification_type', 'recipient', 'sender']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('notification_type', 'recipient', 'sender')
        }),
        ('内容信息', {
            'fields': ('title', 'content', 'brief')
        }),
        ('优先级状态', {
            'fields': ('priority', 'status', 'is_urgent', 'is_read')
        }),
        ('关联信息', {
            'fields': ('related_model', 'related_id', 'related_url')
        }),
        ('时间信息', {
            'fields': (
                'scheduled_at', 'sent_at', 'read_at', 'acknowledged_at',
                'expires_at'
            )
        }),
        ('处理信息', {
            'fields': ('ack_remarks', 'dismissal_remarks')
        }),
        ('通知发送', {
            'fields': (
                'email_sent', 'email_sent_at',
                'sms_sent', 'sms_sent_at'
            )
        }),
    )


@admin.register(ToDoItem)
class ToDoItemAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'assignee', 'creator', 'priority', 'status',
        'due_date', 'due_time', 'is_overdue',
        'is_important', 'is_urgent',
        'completed_at', 'completed_by', 'created_at'
    ]
    list_filter = [
        'priority', 'status', 'is_important', 'is_urgent',
        'due_date', 'created_at', 'assignee', 'category'
    ]
    search_fields = [
        'title', 'description', 'completion_remarks', 'tags',
        'assignee__username', 'assignee__first_name',
        'creator__username', 'category'
    ]
    readonly_fields = ['is_overdue']
    ordering = ['-is_urgent', '-is_important', 'due_date', '-created_at']
    raw_id_fields = ['assignee', 'creator', 'completed_by']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('title', 'description', 'category')
        }),
        ('人员信息', {
            'fields': ('assignee', 'creator')
        }),
        ('优先级状态', {
            'fields': ('priority', 'status', 'is_important', 'is_urgent')
        }),
        ('时间信息', {
            'fields': ('due_date', 'due_time', 'is_overdue')
        }),
        ('关联信息', {
            'fields': ('related_model', 'related_id', 'related_url')
        }),
        ('完成信息', {
            'fields': ('completed_at', 'completed_by', 'completion_remarks')
        }),
        ('其他信息', {
            'fields': ('tags',)
        }),
    )


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'code', 'template_type', 'notification_type',
        'subject', 'is_active', 'created_at'
    ]
    list_filter = ['template_type', 'is_active', 'notification_type']
    search_fields = ['name', 'code', 'subject', 'content']
    raw_id_fields = ['notification_type']
    ordering = ['template_type', 'code']
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'code', 'template_type', 'notification_type')
        }),
        ('模板内容', {
            'fields': ('subject', 'content')
        }),
        ('其他信息', {
            'fields': ('is_active', 'description')
        }),
    )


@admin.register(SystemAlert)
class SystemAlertAdmin(admin.ModelAdmin):
    list_display = [
        'alert_type', 'severity', 'title',
        'trigger_date', 'due_date',
        'is_handled', 'handled_by', 'handled_at',
        'is_sent', 'sent_at', 'count', 'created_at'
    ]
    list_filter = [
        'alert_type', 'severity', 'is_handled', 'is_sent',
        'trigger_date', 'created_at'
    ]
    search_fields = [
        'title', 'message', 'related_model',
        'handled_by__username', 'handling_remarks'
    ]
    readonly_fields = ['count']
    ordering = ['-created_at']
    raw_id_fields = ['handled_by']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('alert_type', 'severity')
        }),
        ('内容信息', {
            'fields': ('title', 'message')
        }),
        ('关联信息', {
            'fields': ('related_model', 'related_id')
        }),
        ('时间信息', {
            'fields': ('trigger_date', 'due_date')
        }),
        ('处理信息', {
            'fields': ('is_handled', 'handled_by', 'handled_at', 'handling_remarks')
        }),
        ('通知信息', {
            'fields': ('is_sent', 'sent_at', 'count')
        }),
    )
