from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .models import AllocationRequest, AllocationHistory


@login_required
def request_list(request):
    requests = AllocationRequest.objects.select_related(
        'requester', 'department', 'target_area', 'source_area'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('分配申请列表'),
        'requests': requests,
    }
    return render(request, 'allocation/list.html', context)


@login_required
def request_detail(request, pk):
    allocation_request = get_object_or_404(AllocationRequest, pk=pk)
    
    context = {
        'page_title': _('分配申请详情'),
        'allocation_request': allocation_request,
    }
    return render(request, 'allocation/detail.html', context)


@login_required
def request_create(request):
    context = {
        'page_title': _('新建分配申请'),
    }
    return render(request, 'allocation/form.html', context)


@login_required
def request_edit(request, pk):
    allocation_request = get_object_or_404(AllocationRequest, pk=pk)
    
    context = {
        'page_title': _('编辑分配申请'),
        'allocation_request': allocation_request,
    }
    return render(request, 'allocation/form.html', context)


@login_required
def request_submit(request, pk):
    allocation_request = get_object_or_404(AllocationRequest, pk=pk)
    
    if request.method == 'POST':
        allocation_request.status = AllocationRequest.Status.PENDING
        allocation_request.save()
        messages.success(request, _('分配申请已提交！'))
    
    return redirect('allocation:detail', pk=allocation_request.pk)


@login_required
def request_withdraw(request, pk):
    allocation_request = get_object_or_404(AllocationRequest, pk=pk)
    
    if request.method == 'POST':
        allocation_request.status = AllocationRequest.Status.CANCELLED
        allocation_request.save()
        messages.success(request, _('分配申请已撤回！'))
    
    return redirect('allocation:detail', pk=allocation_request.pk)


@login_required
def request_approve(request, pk):
    allocation_request = get_object_or_404(AllocationRequest, pk=pk)
    
    if request.method == 'POST':
        allocation_request.status = AllocationRequest.Status.APPROVED
        allocation_request.save()
        messages.success(request, _('分配申请已批准！'))
    
    return redirect('allocation:detail', pk=allocation_request.pk)


@login_required
def request_reject(request, pk):
    allocation_request = get_object_or_404(AllocationRequest, pk=pk)
    
    if request.method == 'POST':
        allocation_request.status = AllocationRequest.Status.REJECTED
        allocation_request.save()
        messages.success(request, _('分配申请已拒绝！'))
    
    return redirect('allocation:detail', pk=allocation_request.pk)


@login_required
def request_execute(request, pk):
    allocation_request = get_object_or_404(AllocationRequest, pk=pk)
    
    if request.method == 'POST':
        allocation_request.status = AllocationRequest.Status.COMPLETED
        allocation_request.save()
        messages.success(request, _('分配已执行！'))
    
    return redirect('allocation:detail', pk=allocation_request.pk)


@login_required
def history_list(request):
    histories = AllocationHistory.objects.select_related(
        'facility', 'from_area', 'to_area', 'allocation_request', 'operator'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('分配历史记录'),
        'histories': histories,
    }
    return render(request, 'allocation/history_list.html', context)


@login_required
def history_detail(request, pk):
    history = get_object_or_404(AllocationHistory, pk=pk)
    
    context = {
        'page_title': _('分配历史详情'),
        'history': history,
    }
    return render(request, 'allocation/history_detail.html', context)
