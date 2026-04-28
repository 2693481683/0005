from django.contrib import admin
from .models import (
    ApprovalFlow, ApprovalStep, ApprovalInstance, ApprovalStepInstance,
    ApprovalAction, ApprovalLog, ApprovalCC
)


class ApprovalStepInline(admin.TabularInline):
    model = ApprovalStep
    extra = 0
    raw_id_fields = ['approvers']


class ApprovalStepInstanceInline(admin.TabularInline):
    model = ApprovalStepInstance
    extra = 0
    raw_id_fields = ['step']


class ApprovalActionInline(admin.TabularInline):
    model = ApprovalAction
    extra = 0
    raw_id_fields = ['approver', 'original_approver', 'transferred_to']


class ApprovalLogInline(admin.TabularInline):
    model = ApprovalLog
    extra = 0
    raw_id_fields = ['operator']


class ApprovalCCInline(admin.TabularInline):
    model = ApprovalCC
    extra = 0
    raw_id_fields = ['user']


@admin.register(ApprovalFlow)
class ApprovalFlowAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'code', 'flow_type', 'description',
        'is_active', 'is_default', 'sort_order',
        'created_by', 'created_at'
    ]
    list_filter = ['flow_type', 'is_active', 'is_default', 'created_at']
    search_fields = ['name', 'code', 'description']
    ordering = ['flow_type', 'sort_order', 'code']
    inlines = [ApprovalStepInline]
    raw_id_fields = ['created_by']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'code', 'flow_type')
        }),
        ('配置信息', {
            'fields': ('description', 'is_active', 'is_default', 'sort_order')
        }),
        ('创建信息', {
            'fields': ('created_by',)
        }),
    )


@admin.register(ApprovalStep)
class ApprovalStepAdmin(admin.ModelAdmin):
    list_display = [
        'flow', 'step_order', 'name', 'step_type', 'approval_mode',
        'role', 'min_approvers', 'timeout_days', 'auto_approve_days',
        'is_skippable', 'is_optional', 'requires_comment', 'requires_attachment',
        'is_active', 'created_at'
    ]
    list_filter = [
        'flow', 'step_type', 'approval_mode', 'role',
        'is_skippable', 'is_optional', 'requires_comment', 'requires_attachment',
        'is_active', 'created_at'
    ]
    search_fields = [
        'name', 'flow__name', 'flow__code', 'approval_conditions', 'description'
    ]
    ordering = ['flow', 'step_order']
    raw_id_fields = ['flow', 'approvers']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('flow', 'step_order', 'name', 'is_active')
        }),
        ('审批类型', {
            'fields': ('step_type', 'approval_mode')
        }),
        ('审批人设置', {
            'fields': ('role', 'approvers', 'min_approvers')
        }),
        ('超时设置', {
            'fields': ('timeout_days', 'auto_approve_days')
        }),
        ('其他设置', {
            'fields': (
                'is_skippable', 'is_optional',
                'requires_comment', 'requires_attachment'
            )
        }),
        ('条件设置', {
            'fields': ('approval_conditions', 'description')
        }),
    )


@admin.register(ApprovalInstance)
class ApprovalInstanceAdmin(admin.ModelAdmin):
    list_display = [
        'instance_code', 'flow', 'title', 'applicant', 'applicant_department',
        'related_model', 'related_id', 'related_code',
        'status', 'current_step', 'current_step_order',
        'total_steps', 'completed_steps', 'progress_percentage',
        'amount', 'urgent', 'confidential',
        'submitted_at', 'completed_at', 'created_at'
    ]
    list_filter = [
        'flow', 'status', 'urgent', 'confidential',
        'submitted_at', 'completed_at', 'created_at'
    ]
    search_fields = [
        'instance_code', 'title', 'applicant__username', 'applicant__first_name',
        'related_model', 'related_code', 'rejection_reason', 'withdrawal_reason'
    ]
    readonly_fields = [
        'instance_code', 'progress_percentage', 'submitted_at', 'completed_at'
    ]
    ordering = ['-created_at']
    inlines = [ApprovalStepInstanceInline, ApprovalLogInline, ApprovalCCInline]
    raw_id_fields = ['flow', 'applicant', 'applicant_department', 'current_step']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('instance_code', 'flow', 'title')
        }),
        ('申请人信息', {
            'fields': ('applicant', 'applicant_department')
        }),
        ('关联信息', {
            'fields': ('related_model', 'related_id', 'related_code', 'amount')
        }),
        ('状态信息', {
            'fields': (
                'status', 'current_step', 'current_step_order',
                'total_steps', 'completed_steps', 'progress_percentage'
            )
        }),
        ('时间信息', {
            'fields': ('submitted_at', 'completed_at')
        }),
        ('其他信息', {
            'fields': ('urgent', 'confidential', 'extra_data')
        }),
        ('原因信息', {
            'fields': ('rejection_reason', 'withdrawal_reason')
        }),
    )


@admin.register(ApprovalStepInstance)
class ApprovalStepInstanceAdmin(admin.ModelAdmin):
    list_display = [
        'approval_instance', 'step', 'step_order', 'status',
        'started_at', 'completed_at',
        'required_approvers_count', 'actual_approvers_count',
        'approved_count', 'rejected_count',
        'auto_approve_at', 'created_at'
    ]
    list_filter = [
        'status', 'step', 'started_at', 'completed_at', 'created_at'
    ]
    search_fields = [
        'approval_instance__instance_code', 'approval_instance__title',
        'step__name'
    ]
    readonly_fields = ['started_at', 'completed_at', 'auto_approve_at']
    ordering = ['approval_instance', 'step_order']
    raw_id_fields = ['approval_instance', 'step']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('approval_instance', 'step', 'step_order')
        }),
        ('状态信息', {
            'fields': ('status', 'started_at', 'completed_at', 'auto_approve_at')
        }),
        ('统计信息', {
            'fields': (
                'required_approvers_count', 'actual_approvers_count',
                'approved_count', 'rejected_count'
            )
        }),
    )


@admin.register(ApprovalAction)
class ApprovalActionAdmin(admin.ModelAdmin):
    list_display = [
        'step_instance', 'approver', 'action_type', 'action_time',
        'original_approver', 'transferred_to',
        'ip_address', 'created_at'
    ]
    list_filter = ['action_type', 'action_time', 'created_at']
    search_fields = [
        'step_instance__approval_instance__instance_code',
        'step_instance__step__name',
        'approver__username', 'approver__first_name',
        'remarks', 'ip_address', 'user_agent'
    ]
    readonly_fields = ['action_time']
    ordering = ['-created_at']
    raw_id_fields = [
        'step_instance', 'approver', 'original_approver', 'transferred_to'
    ]
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('step_instance', 'approver', 'action_type', 'action_time')
        }),
        ('内容信息', {
            'fields': ('remarks', 'attachment')
        }),
        ('委托/转批', {
            'fields': ('original_approver', 'transferred_to')
        }),
        ('访问信息', {
            'fields': ('ip_address', 'user_agent')
        }),
    )


@admin.register(ApprovalLog)
class ApprovalLogAdmin(admin.ModelAdmin):
    list_display = [
        'approval_instance', 'log_type', 'operator',
        'step_name', 'step_order',
        'before_status', 'after_status',
        'ip_address', 'created_at'
    ]
    list_filter = ['log_type', 'before_status', 'after_status', 'created_at']
    search_fields = [
        'approval_instance__instance_code', 'approval_instance__title',
        'operator__username', 'operator__first_name',
        'step_name', 'remarks', 'ip_address', 'user_agent'
    ]
    ordering = ['-created_at']
    raw_id_fields = ['approval_instance', 'operator']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('approval_instance', 'log_type', 'operator')
        }),
        ('步骤信息', {
            'fields': ('step_name', 'step_order')
        }),
        ('状态变化', {
            'fields': ('before_status', 'after_status')
        }),
        ('内容信息', {
            'fields': ('remarks',)
        }),
        ('访问信息', {
            'fields': ('ip_address', 'user_agent')
        }),
    )


@admin.register(ApprovalCC)
class ApprovalCCAdmin(admin.ModelAdmin):
    list_display = [
        'approval_instance', 'user', 'is_read', 'read_at',
        'remarks', 'created_at'
    ]
    list_filter = ['is_read', 'created_at']
    search_fields = [
        'approval_instance__instance_code', 'approval_instance__title',
        'user__username', 'user__first_name', 'remarks'
    ]
    readonly_fields = ['read_at']
    ordering = ['-created_at']
    raw_id_fields = ['approval_instance', 'user']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('基本信息', {
            'fields': ('approval_instance', 'user')
        }),
        ('状态信息', {
            'fields': ('is_read', 'read_at')
        }),
        ('其他信息', {
            'fields': ('remarks',)
        }),
    )
