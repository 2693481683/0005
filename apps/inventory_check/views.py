from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .models import InventoryCheckPlan, InventoryCheckTask, InventoryCheckRecord, InventoryCheckDiscrepancy, InventoryCheckReport


@login_required
def plan_list(request):
    plans = InventoryCheckPlan.objects.select_related(
        'area', 'warehouse', 'organizer'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('盘点计划列表'),
        'plans': plans,
    }
    return render(request, 'inventory_check/plan_list.html', context)


@login_required
def plan_detail(request, pk):
    plan = get_object_or_404(InventoryCheckPlan, pk=pk)
    
    context = {
        'page_title': _('盘点计划详情'),
        'plan': plan,
    }
    return render(request, 'inventory_check/plan_detail.html', context)


@login_required
def plan_create(request):
    context = {
        'page_title': _('新建盘点计划'),
    }
    return render(request, 'inventory_check/plan_form.html', context)


@login_required
def plan_edit(request, pk):
    plan = get_object_or_404(InventoryCheckPlan, pk=pk)
    
    context = {
        'page_title': _('编辑盘点计划'),
        'plan': plan,
    }
    return render(request, 'inventory_check/plan_form.html', context)


@login_required
def plan_start(request, pk):
    plan = get_object_or_404(InventoryCheckPlan, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        plan.actual_start_date = timezone.now().date()
        plan.save()
        messages.success(request, _('盘点计划已启动！'))
    
    return redirect('inventory_check:plan_detail', pk=plan.pk)


@login_required
def task_list(request):
    tasks = InventoryCheckTask.objects.select_related(
        'plan', 'area', 'warehouse', 'checker', 'verifier'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('盘点任务列表'),
        'tasks': tasks,
    }
    return render(request, 'inventory_check/task_list.html', context)


@login_required
def task_detail(request, pk):
    task = get_object_or_404(InventoryCheckTask, pk=pk)
    
    context = {
        'page_title': _('盘点任务详情'),
        'task': task,
    }
    return render(request, 'inventory_check/task_detail.html', context)


@login_required
def task_start(request, pk):
    task = get_object_or_404(InventoryCheckTask, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        task.status = InventoryCheckTask.Status.IN_PROGRESS
        task.actual_start_date = timezone.now()
        task.save()
        messages.success(request, _('盘点任务已开始！'))
    
    return redirect('inventory_check:task_detail', pk=task.pk)


@login_required
def task_complete(request, pk):
    task = get_object_or_404(InventoryCheckTask, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        task.status = InventoryCheckTask.Status.COMPLETED
        task.actual_end_date = timezone.now()
        task.save()
        messages.success(request, _('盘点任务已完成！'))
    
    return redirect('inventory_check:task_detail', pk=task.pk)


@login_required
def task_verify(request, pk):
    task = get_object_or_404(InventoryCheckTask, pk=pk)
    
    if request.method == 'POST':
        task.status = InventoryCheckTask.Status.VERIFIED
        task.save()
        messages.success(request, _('盘点任务已审核！'))
    
    return redirect('inventory_check:task_detail', pk=task.pk)


@login_required
def record_list(request):
    records = InventoryCheckRecord.objects.select_related(
        'task', 'facility', 'stock', 'checked_by', 'resolved_by'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('盘点记录列表'),
        'records': records,
    }
    return render(request, 'inventory_check/record_list.html', context)


@login_required
def record_detail(request, pk):
    record = get_object_or_404(InventoryCheckRecord, pk=pk)
    
    context = {
        'page_title': _('盘点记录详情'),
        'record': record,
    }
    return render(request, 'inventory_check/record_detail.html', context)


@login_required
def record_edit(request, pk):
    record = get_object_or_404(InventoryCheckRecord, pk=pk)
    
    context = {
        'page_title': _('编辑盘点记录'),
        'record': record,
    }
    return render(request, 'inventory_check/record_form.html', context)


@login_required
def discrepancy_list(request):
    discrepancies = InventoryCheckDiscrepancy.objects.select_related(
        'task', 'check_record', 'responsible_person', 'handled_by', 'verified_by'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('盘点差异列表'),
        'discrepancies': discrepancies,
    }
    return render(request, 'inventory_check/discrepancy_list.html', context)


@login_required
def discrepancy_detail(request, pk):
    discrepancy = get_object_or_404(InventoryCheckDiscrepancy, pk=pk)
    
    context = {
        'page_title': _('盘点差异详情'),
        'discrepancy': discrepancy,
    }
    return render(request, 'inventory_check/discrepancy_detail.html', context)


@login_required
def discrepancy_handle(request, pk):
    discrepancy = get_object_or_404(InventoryCheckDiscrepancy, pk=pk)
    
    if request.method == 'POST':
        discrepancy.status = InventoryCheckDiscrepancy.Status.IN_PROGRESS
        discrepancy.save()
        messages.success(request, _('差异处理已开始！'))
    
    return redirect('inventory_check:discrepancy_detail', pk=discrepancy.pk)


@login_required
def discrepancy_resolve(request, pk):
    discrepancy = get_object_or_404(InventoryCheckDiscrepancy, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        discrepancy.status = InventoryCheckDiscrepancy.Status.RESOLVED
        discrepancy.is_resolved = True
        discrepancy.handled_by = request.user
        discrepancy.handled_at = timezone.now()
        discrepancy.save()
        messages.success(request, _('差异已解决！'))
    
    return redirect('inventory_check:discrepancy_detail', pk=discrepancy.pk)


@login_required
def report_list(request):
    reports = InventoryCheckReport.objects.select_related(
        'plan', 'task', 'area', 'generated_by', 'approved_by'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('盘点报告列表'),
        'reports': reports,
    }
    return render(request, 'inventory_check/report_list.html', context)


@login_required
def report_detail(request, pk):
    report = get_object_or_404(InventoryCheckReport, pk=pk)
    
    context = {
        'page_title': _('盘点报告详情'),
        'report': report,
    }
    return render(request, 'inventory_check/report_detail.html', context)


@login_required
def report_create(request):
    context = {
        'page_title': _('新建盘点报告'),
    }
    return render(request, 'inventory_check/report_form.html', context)


@login_required
def report_export(request, pk):
    report = get_object_or_404(InventoryCheckReport, pk=pk)
    
    messages.info(request, _('报告导出功能开发中...'))
    
    return redirect('inventory_check:report_detail', pk=report.pk)


@login_required
def my_tasks(request):
    tasks = InventoryCheckTask.objects.filter(
        checker=request.user
    ).select_related(
        'plan', 'area', 'warehouse', 'verifier'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('我的盘点任务'),
        'tasks': tasks,
    }
    return render(request, 'inventory_check/task_list.html', context)
