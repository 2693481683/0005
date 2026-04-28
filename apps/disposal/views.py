from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .models import DisposalReason, DisposalMethod, DisposalRequest, DisposalHistory


@login_required
def request_list(request):
    requests = DisposalRequest.objects.select_related(
        'requester', 'department', 'area', 'disposal_type', 'disposal_reason', 'disposal_method'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('报废处置申请列表'),
        'requests': requests,
    }
    return render(request, 'disposal/list.html', context)


@login_required
def request_detail(request, pk):
    disposal_request = get_object_or_404(DisposalRequest, pk=pk)
    
    context = {
        'page_title': _('报废处置申请详情'),
        'disposal_request': disposal_request,
    }
    return render(request, 'disposal/detail.html', context)


@login_required
def request_create(request):
    context = {
        'page_title': _('新建报废处置申请'),
    }
    return render(request, 'disposal/form.html', context)


@login_required
def request_edit(request, pk):
    disposal_request = get_object_or_404(DisposalRequest, pk=pk)
    
    context = {
        'page_title': _('编辑报废处置申请'),
        'disposal_request': disposal_request,
    }
    return render(request, 'disposal/form.html', context)


@login_required
def request_submit(request, pk):
    disposal_request = get_object_or_404(DisposalRequest, pk=pk)
    
    if request.method == 'POST':
        disposal_request.status = DisposalRequest.Status.PENDING
        disposal_request.save()
        messages.success(request, _('报废处置申请已提交！'))
    
    return redirect('disposal:detail', pk=disposal_request.pk)


@login_required
def request_withdraw(request, pk):
    disposal_request = get_object_or_404(DisposalRequest, pk=pk)
    
    if request.method == 'POST':
        disposal_request.status = DisposalRequest.Status.CANCELLED
        disposal_request.save()
        messages.success(request, _('报废处置申请已撤回！'))
    
    return redirect('disposal:detail', pk=disposal_request.pk)


@login_required
def request_approve(request, pk):
    disposal_request = get_object_or_404(DisposalRequest, pk=pk)
    
    if request.method == 'POST':
        disposal_request.status = DisposalRequest.Status.APPROVED
        disposal_request.save()
        messages.success(request, _('报废处置申请已批准！'))
    
    return redirect('disposal:detail', pk=disposal_request.pk)


@login_required
def request_reject(request, pk):
    disposal_request = get_object_or_404(DisposalRequest, pk=pk)
    
    if request.method == 'POST':
        disposal_request.status = DisposalRequest.Status.REJECTED
        disposal_request.save()
        messages.success(request, _('报废处置申请已拒绝！'))
    
    return redirect('disposal:detail', pk=disposal_request.pk)


@login_required
def request_execute(request, pk):
    disposal_request = get_object_or_404(DisposalRequest, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        disposal_request.status = DisposalRequest.Status.COMPLETED
        disposal_request.actual_date = timezone.now().date()
        disposal_request.save()
        messages.success(request, _('报废处置已执行！'))
    
    return redirect('disposal:detail', pk=disposal_request.pk)


@login_required
def reason_list(request):
    reasons = DisposalReason.objects.filter(is_active=True).order_by('sort_order', 'code')
    
    context = {
        'page_title': _('报废原因列表'),
        'reasons': reasons,
    }
    return render(request, 'disposal/reason_list.html', context)


@login_required
def method_list(request):
    methods = DisposalMethod.objects.filter(is_active=True).order_by('sort_order', 'code')
    
    context = {
        'page_title': _('处置方式列表'),
        'methods': methods,
    }
    return render(request, 'disposal/method_list.html', context)


@login_required
def history_list(request):
    histories = DisposalHistory.objects.select_related(
        'disposal_request', 'operator'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('报废处置历史记录'),
        'histories': histories,
    }
    return render(request, 'disposal/history_list.html', context)
