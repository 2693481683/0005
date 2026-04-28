from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .models import MaintenanceCategory, MaintenanceRequest, MaintenanceLog


@login_required
def request_list(request):
    requests = MaintenanceRequest.objects.select_related(
        'reporter', 'department', 'area', 'facility', 'category', 'assigned_to'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('维修申请列表'),
        'requests': requests,
    }
    return render(request, 'maintenance/list.html', context)


@login_required
def request_detail(request, pk):
    maintenance_request = get_object_or_404(MaintenanceRequest, pk=pk)
    
    context = {
        'page_title': _('维修申请详情'),
        'maintenance_request': maintenance_request,
    }
    return render(request, 'maintenance/detail.html', context)


@login_required
def request_create(request):
    context = {
        'page_title': _('新建维修申请'),
    }
    return render(request, 'maintenance/form.html', context)


@login_required
def request_edit(request, pk):
    maintenance_request = get_object_or_404(MaintenanceRequest, pk=pk)
    
    context = {
        'page_title': _('编辑维修申请'),
        'maintenance_request': maintenance_request,
    }
    return render(request, 'maintenance/form.html', context)


@login_required
def request_submit(request, pk):
    maintenance_request = get_object_or_404(MaintenanceRequest, pk=pk)
    
    if request.method == 'POST':
        maintenance_request.status = MaintenanceRequest.Status.PENDING
        maintenance_request.save()
        messages.success(request, _('维修申请已提交！'))
    
    return redirect('maintenance:detail', pk=maintenance_request.pk)


@login_required
def request_withdraw(request, pk):
    maintenance_request = get_object_or_404(MaintenanceRequest, pk=pk)
    
    if request.method == 'POST':
        maintenance_request.status = MaintenanceRequest.Status.CANCELLED
        maintenance_request.save()
        messages.success(request, _('维修申请已撤回！'))
    
    return redirect('maintenance:detail', pk=maintenance_request.pk)


@login_required
def request_assign(request, pk):
    maintenance_request = get_object_or_404(MaintenanceRequest, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        maintenance_request.status = MaintenanceRequest.Status.PENDING
        maintenance_request.assigned_at = timezone.now()
        maintenance_request.save()
        messages.success(request, _('维修任务已派单！'))
    
    return redirect('maintenance:detail', pk=maintenance_request.pk)


@login_required
def request_start(request, pk):
    maintenance_request = get_object_or_404(MaintenanceRequest, pk=pk)
    
    if request.method == 'POST':
        maintenance_request.status = MaintenanceRequest.Status.APPROVING
        maintenance_request.save()
        messages.success(request, _('维修已开始！'))
    
    return redirect('maintenance:detail', pk=maintenance_request.pk)


@login_required
def request_pause(request, pk):
    maintenance_request = get_object_or_404(MaintenanceRequest, pk=pk)
    
    if request.method == 'POST':
        messages.success(request, _('维修已暂停！'))
    
    return redirect('maintenance:detail', pk=maintenance_request.pk)


@login_required
def request_complete(request, pk):
    maintenance_request = get_object_or_404(MaintenanceRequest, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        maintenance_request.status = MaintenanceRequest.Status.COMPLETED
        maintenance_request.actual_completion_date = timezone.now().date()
        maintenance_request.save()
        messages.success(request, _('维修已完成！'))
    
    return redirect('maintenance:detail', pk=maintenance_request.pk)


@login_required
def request_verify(request, pk):
    maintenance_request = get_object_or_404(MaintenanceRequest, pk=pk)
    
    if request.method == 'POST':
        maintenance_request.status = MaintenanceRequest.Status.APPROVED
        maintenance_request.save()
        messages.success(request, _('维修已验收！'))
    
    return redirect('maintenance:detail', pk=maintenance_request.pk)


@login_required
def request_approve(request, pk):
    maintenance_request = get_object_or_404(MaintenanceRequest, pk=pk)
    
    if request.method == 'POST':
        maintenance_request.status = MaintenanceRequest.Status.APPROVED
        maintenance_request.save()
        messages.success(request, _('维修申请已批准！'))
    
    return redirect('maintenance:detail', pk=maintenance_request.pk)


@login_required
def request_reject(request, pk):
    maintenance_request = get_object_or_404(MaintenanceRequest, pk=pk)
    
    if request.method == 'POST':
        maintenance_request.status = MaintenanceRequest.Status.REJECTED
        maintenance_request.save()
        messages.success(request, _('维修申请已拒绝！'))
    
    return redirect('maintenance:detail', pk=maintenance_request.pk)


@login_required
def category_list(request):
    categories = MaintenanceCategory.objects.filter(is_active=True).order_by('sort_order', 'code')
    
    context = {
        'page_title': _('维修分类列表'),
        'categories': categories,
    }
    return render(request, 'maintenance/category_list.html', context)


@login_required
def my_tasks(request):
    requests = MaintenanceRequest.objects.filter(
        assigned_to=request.user
    ).select_related(
        'requester', 'department', 'area', 'facility', 'category'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('我的维修任务'),
        'requests': requests,
    }
    return render(request, 'maintenance/list.html', context)


@login_required
def log_list(request):
    logs = MaintenanceLog.objects.select_related(
        'maintenance_request', 'operator'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('维修日志列表'),
        'logs': logs,
    }
    return render(request, 'maintenance/log_list.html', context)
