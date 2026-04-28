from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .models import ApprovalFlow, ApprovalStep, ApprovalInstance, ApprovalAction, ApprovalLog, ApprovalCC


@login_required
def flow_list(request):
    flows = ApprovalFlow.objects.select_related(
        'department', 'applicant_type'
    ).order_by('name')
    
    context = {
        'page_title': _('审批流程列表'),
        'flows': flows,
    }
    return render(request, 'approval/flow_list.html', context)


@login_required
def flow_detail(request, pk):
    flow = get_object_or_404(ApprovalFlow, pk=pk)
    steps = ApprovalStep.objects.filter(flow=flow).order_by('step_order')
    
    context = {
        'page_title': _('审批流程详情'),
        'flow': flow,
        'steps': steps,
    }
    return render(request, 'approval/flow_detail.html', context)


@login_required
def flow_create(request):
    context = {
        'page_title': _('新建审批流程'),
    }
    return render(request, 'approval/flow_form.html', context)


@login_required
def flow_edit(request, pk):
    flow = get_object_or_404(ApprovalFlow, pk=pk)
    
    context = {
        'page_title': _('编辑审批流程'),
        'flow': flow,
    }
    return render(request, 'approval/flow_form.html', context)


@login_required
def flow_toggle(request, pk):
    flow = get_object_or_404(ApprovalFlow, pk=pk)
    
    if request.method == 'POST':
        flow.is_active = not flow.is_active
        flow.save()
        if flow.is_active:
            messages.success(request, _('审批流程已启用！'))
        else:
            messages.success(request, _('审批流程已停用！'))
    
    return redirect('approval:flow_detail', pk=flow.pk)


@login_required
def instance_list(request):
    instances = ApprovalInstance.objects.select_related(
        'flow', 'applicant', 'current_step'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('审批实例列表'),
        'instances': instances,
    }
    return render(request, 'approval/instance_list.html', context)


@login_required
def instance_detail(request, pk):
    instance = get_object_or_404(ApprovalInstance, pk=pk)
    actions = ApprovalAction.objects.filter(instance=instance).order_by('created_at')
    logs = ApprovalLog.objects.filter(instance=instance).order_by('created_at')
    
    context = {
        'page_title': _('审批实例详情'),
        'instance': instance,
        'actions': actions,
        'logs': logs,
    }
    return render(request, 'approval/instance_detail.html', context)


@login_required
def instance_approve(request, pk):
    instance = get_object_or_404(ApprovalInstance, pk=pk)
    
    if request.method == 'POST':
        action = ApprovalAction.objects.create(
            instance=instance,
            step=instance.current_step,
            operator=request.user,
            action_type=ApprovalAction.ActionType.APPROVE,
            comment=request.POST.get('comment', '')
        )
        
        instance.current_step = None
        instance.status = ApprovalInstance.Status.APPROVED
        instance.save()
        
        ApprovalLog.objects.create(
            instance=instance,
            action=action,
            operator=request.user,
            action_type=ApprovalLog.ActionType.APPROVED,
            description=f'{request.user.get_full_name()} 批准了审批'
        )
        
        messages.success(request, _('已批准！'))
    
    return redirect('approval:instance_detail', pk=instance.pk)


@login_required
def instance_reject(request, pk):
    instance = get_object_or_404(ApprovalInstance, pk=pk)
    
    if request.method == 'POST':
        action = ApprovalAction.objects.create(
            instance=instance,
            step=instance.current_step,
            operator=request.user,
            action_type=ApprovalAction.ActionType.REJECT,
            comment=request.POST.get('comment', '')
        )
        
        instance.status = ApprovalInstance.Status.REJECTED
        instance.save()
        
        ApprovalLog.objects.create(
            instance=instance,
            action=action,
            operator=request.user,
            action_type=ApprovalLog.ActionType.REJECTED,
            description=f'{request.user.get_full_name()} 拒绝了审批'
        )
        
        messages.success(request, _('已拒绝！'))
    
    return redirect('approval:instance_detail', pk=instance.pk)


@login_required
def instance_withdraw(request, pk):
    instance = get_object_or_404(ApprovalInstance, pk=pk)
    
    if request.method == 'POST':
        if instance.applicant == request.user or request.user.is_superuser:
            action = ApprovalAction.objects.create(
                instance=instance,
                step=instance.current_step,
                operator=request.user,
                action_type=ApprovalAction.ActionType.WITHDRAW,
                comment=request.POST.get('comment', '')
            )
            
            instance.status = ApprovalInstance.Status.WITHDRAWN
            instance.save()
            
            ApprovalLog.objects.create(
                instance=instance,
                action=action,
                operator=request.user,
                action_type=ApprovalLog.ActionType.WITHDRAWN,
                description=f'{request.user.get_full_name()} 撤回了审批'
            )
            
            messages.success(request, _('已撤回！'))
    
    return redirect('approval:instance_detail', pk=instance.pk)


@login_required
def instance_transfer(request, pk):
    instance = get_object_or_404(ApprovalInstance, pk=pk)
    
    if request.method == 'POST':
        messages.success(request, _('已转签！'))
    
    return redirect('approval:instance_detail', pk=instance.pk)


@login_required
def my_pending(request):
    from apps.core.models import RoleChoices
    
    user_roles = [request.user.role] if request.user.role else []
    
    pending_instances = ApprovalInstance.objects.filter(
        status=ApprovalInstance.Status.IN_PROGRESS,
        current_step__approver_roles__contains=user_roles
    ).select_related(
        'flow', 'applicant', 'current_step'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('我的待审批'),
        'instances': pending_instances,
    }
    return render(request, 'approval/instance_list.html', context)


@login_required
def my_submitted(request):
    instances = ApprovalInstance.objects.filter(
        applicant=request.user
    ).select_related(
        'flow', 'current_step'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('我的审批申请'),
        'instances': instances,
    }
    return render(request, 'approval/instance_list.html', context)


@login_required
def my_history(request):
    instances = ApprovalInstance.objects.filter(
        applicant=request.user
    ).select_related(
        'flow', 'current_step'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('我的审批历史'),
        'instances': instances,
    }
    return render(request, 'approval/instance_list.html', context)


@login_required
def my_cc(request):
    cc_list = ApprovalCC.objects.filter(
        cc_user=request.user
    ).select_related(
        'instance', 'instance__flow'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('我的抄送'),
        'cc_list': cc_list,
    }
    return render(request, 'approval/cc_list.html', context)


@login_required
def log_list(request, instance_pk=None):
    if instance_pk:
        logs = ApprovalLog.objects.filter(
            instance_id=instance_pk
        ).select_related(
            'instance', 'action', 'operator'
        ).order_by('-created_at')
    else:
        logs = ApprovalLog.objects.select_related(
            'instance', 'action', 'operator'
        ).order_by('-created_at')
    
    context = {
        'page_title': _('审批日志列表'),
        'logs': logs,
    }
    return render(request, 'approval/log_list.html', context)


@login_required
def log_detail(request, pk):
    log = get_object_or_404(ApprovalLog, pk=pk)
    
    context = {
        'page_title': _('审批日志详情'),
        'log': log,
    }
    return render(request, 'approval/log_detail.html', context)


@login_required
def step_list(request, flow_pk=None):
    if flow_pk:
        steps = ApprovalStep.objects.filter(
            flow_id=flow_pk
        ).select_related(
            'flow', 'approver'
        ).order_by('step_order')
    else:
        steps = ApprovalStep.objects.select_related(
            'flow', 'approver'
        ).order_by('flow', 'step_order')
    
    context = {
        'page_title': _('审批步骤列表'),
        'steps': steps,
    }
    return render(request, 'approval/step_list.html', context)


@login_required
def step_create(request, flow_pk):
    flow = get_object_or_404(ApprovalFlow, pk=flow_pk)
    
    context = {
        'page_title': _('新建审批步骤'),
        'flow': flow,
    }
    return render(request, 'approval/step_form.html', context)


@login_required
def step_edit(request, pk):
    step = get_object_or_404(ApprovalStep, pk=pk)
    
    context = {
        'page_title': _('编辑审批步骤'),
        'step': step,
    }
    return render(request, 'approval/step_form.html', context)


@login_required
def cc_list(request):
    cc_list = ApprovalCC.objects.select_related(
        'instance', 'instance__flow', 'cc_user'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('抄送列表'),
        'cc_list': cc_list,
    }
    return render(request, 'approval/cc_list.html', context)


@login_required
def cc_mark_read(request, pk):
    cc = get_object_or_404(ApprovalCC, pk=pk)
    
    if request.method == 'POST':
        cc.is_read = True
        cc.save()
        messages.success(request, _('已标记为已读！'))
    
    return redirect('approval:cc_list')
