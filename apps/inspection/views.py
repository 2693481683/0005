from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .models import InspectionType, InspectionItem, InspectionPlan, InspectionTask, InspectionRecord, MaintenancePlan, MaintenanceRecord


@login_required
def plan_list(request):
    plans = InspectionPlan.objects.select_related(
        'inspection_type', 'category', 'area'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('巡检计划列表'),
        'plans': plans,
    }
    return render(request, 'inspection/plan_list.html', context)


@login_required
def plan_detail(request, pk):
    plan = get_object_or_404(InspectionPlan, pk=pk)
    
    context = {
        'page_title': _('巡检计划详情'),
        'plan': plan,
    }
    return render(request, 'inspection/plan_detail.html', context)


@login_required
def plan_create(request):
    context = {
        'page_title': _('新建巡检计划'),
    }
    return render(request, 'inspection/plan_form.html', context)


@login_required
def plan_edit(request, pk):
    plan = get_object_or_404(InspectionPlan, pk=pk)
    
    context = {
        'page_title': _('编辑巡检计划'),
        'plan': plan,
    }
    return render(request, 'inspection/plan_form.html', context)


@login_required
def plan_activate(request, pk):
    plan = get_object_or_404(InspectionPlan, pk=pk)
    
    if request.method == 'POST':
        plan.is_active = True
        plan.status = InspectionPlan.Status.ACTIVE
        plan.save()
        messages.success(request, _('巡检计划已启用！'))
    
    return redirect('inspection:plan_detail', pk=plan.pk)


@login_required
def plan_deactivate(request, pk):
    plan = get_object_or_404(InspectionPlan, pk=pk)
    
    if request.method == 'POST':
        plan.is_active = False
        plan.status = InspectionPlan.Status.INACTIVE
        plan.save()
        messages.success(request, _('巡检计划已停用！'))
    
    return redirect('inspection:plan_detail', pk=plan.pk)


@login_required
def task_list(request):
    tasks = InspectionTask.objects.select_related(
        'plan', 'inspection_type', 'area', 'category', 'inspector', 'verifier'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('巡检任务列表'),
        'tasks': tasks,
    }
    return render(request, 'inspection/task_list.html', context)


@login_required
def task_detail(request, pk):
    task = get_object_or_404(InspectionTask, pk=pk)
    
    context = {
        'page_title': _('巡检任务详情'),
        'task': task,
    }
    return render(request, 'inspection/task_detail.html', context)


@login_required
def task_start(request, pk):
    task = get_object_or_404(InspectionTask, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        task.status = InspectionTask.Status.IN_PROGRESS
        task.actual_start_date = timezone.now()
        task.save()
        messages.success(request, _('巡检任务已开始！'))
    
    return redirect('inspection:task_detail', pk=task.pk)


@login_required
def task_complete(request, pk):
    task = get_object_or_404(InspectionTask, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        task.status = InspectionTask.Status.COMPLETED
        task.actual_end_date = timezone.now()
        task.save()
        messages.success(request, _('巡检任务已完成！'))
    
    return redirect('inspection:task_detail', pk=task.pk)


@login_required
def task_verify(request, pk):
    task = get_object_or_404(InspectionTask, pk=pk)
    
    if request.method == 'POST':
        task.status = InspectionTask.Status.VERIFIED
        task.save()
        messages.success(request, _('巡检任务已审核！'))
    
    return redirect('inspection:task_detail', pk=task.pk)


@login_required
def record_list(request):
    records = InspectionRecord.objects.select_related(
        'task', 'facility', 'inspection_item', 'checked_by'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('巡检记录列表'),
        'records': records,
    }
    return render(request, 'inspection/record_list.html', context)


@login_required
def record_detail(request, pk):
    record = get_object_or_404(InspectionRecord, pk=pk)
    
    context = {
        'page_title': _('巡检记录详情'),
        'record': record,
    }
    return render(request, 'inspection/record_detail.html', context)


@login_required
def record_edit(request, pk):
    record = get_object_or_404(InspectionRecord, pk=pk)
    
    context = {
        'page_title': _('编辑巡检记录'),
        'record': record,
    }
    return render(request, 'inspection/record_form.html', context)


@login_required
def maintenance_plan_list(request):
    plans = MaintenancePlan.objects.select_related(
        'category', 'area'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('养护计划列表'),
        'plans': plans,
    }
    return render(request, 'inspection/maintenance_plan_list.html', context)


@login_required
def maintenance_plan_detail(request, pk):
    plan = get_object_or_404(MaintenancePlan, pk=pk)
    
    context = {
        'page_title': _('养护计划详情'),
        'plan': plan,
    }
    return render(request, 'inspection/maintenance_plan_detail.html', context)


@login_required
def maintenance_plan_create(request):
    context = {
        'page_title': _('新建养护计划'),
    }
    return render(request, 'inspection/maintenance_plan_form.html', context)


@login_required
def maintenance_plan_edit(request, pk):
    plan = get_object_or_404(MaintenancePlan, pk=pk)
    
    context = {
        'page_title': _('编辑养护计划'),
        'plan': plan,
    }
    return render(request, 'inspection/maintenance_plan_form.html', context)


@login_required
def maintenance_record_list(request):
    records = MaintenanceRecord.objects.select_related(
        'plan', 'facility', 'operator'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('养护记录列表'),
        'records': records,
    }
    return render(request, 'inspection/maintenance_record_list.html', context)


@login_required
def maintenance_record_detail(request, pk):
    record = get_object_or_404(MaintenanceRecord, pk=pk)
    
    context = {
        'page_title': _('养护记录详情'),
        'record': record,
    }
    return render(request, 'inspection/maintenance_record_detail.html', context)


@login_required
def maintenance_record_create(request):
    context = {
        'page_title': _('新建养护记录'),
    }
    return render(request, 'inspection/maintenance_record_form.html', context)


@login_required
def item_list(request):
    items = InspectionItem.objects.select_related(
        'category', 'inspection_type'
    ).order_by('category', 'sort_order', 'code')
    
    context = {
        'page_title': _('巡检检查项列表'),
        'items': items,
    }
    return render(request, 'inspection/item_list.html', context)


@login_required
def item_detail(request, pk):
    item = get_object_or_404(InspectionItem, pk=pk)
    
    context = {
        'page_title': _('巡检检查项详情'),
        'item': item,
    }
    return render(request, 'inspection/item_detail.html', context)


@login_required
def item_create(request):
    context = {
        'page_title': _('新建巡检检查项'),
    }
    return render(request, 'inspection/item_form.html', context)


@login_required
def item_edit(request, pk):
    item = get_object_or_404(InspectionItem, pk=pk)
    
    context = {
        'page_title': _('编辑巡检检查项'),
        'item': item,
    }
    return render(request, 'inspection/item_form.html', context)


@login_required
def type_list(request):
    types = InspectionType.objects.filter(is_active=True).order_by('sort_order', 'code')
    
    context = {
        'page_title': _('巡检类型列表'),
        'types': types,
    }
    return render(request, 'inspection/type_list.html', context)


@login_required
def my_tasks(request):
    tasks = InspectionTask.objects.filter(
        inspector=request.user
    ).select_related(
        'plan', 'inspection_type', 'area', 'category', 'verifier'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('我的巡检任务'),
        'tasks': tasks,
    }
    return render(request, 'inspection/task_list.html', context)


@login_required
def upcoming_tasks(request):
    from django.utils import timezone
    from datetime import timedelta
    
    today = timezone.now().date()
    end_date = today + timedelta(days=7)
    
    tasks = InspectionTask.objects.filter(
        scheduled_date__range=[today, end_date],
        status=InspectionTask.Status.SCHEDULED
    ).select_related(
        'plan', 'inspection_type', 'area', 'category', 'inspector', 'verifier'
    ).order_by('scheduled_date')
    
    context = {
        'page_title': _('即将到期的巡检任务'),
        'tasks': tasks,
    }
    return render(request, 'inspection/task_list.html', context)
