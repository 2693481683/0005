from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .models import BorrowRequest, BorrowHistory


@login_required
def request_list(request):
    requests = BorrowRequest.objects.select_related(
        'requester', 'department', 'source_area', 'target_area'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('借用调拨申请列表'),
        'requests': requests,
    }
    return render(request, 'borrowing/list.html', context)


@login_required
def request_detail(request, pk):
    borrow_request = get_object_or_404(BorrowRequest, pk=pk)
    
    context = {
        'page_title': _('借用调拨申请详情'),
        'borrow_request': borrow_request,
    }
    return render(request, 'borrowing/detail.html', context)


@login_required
def request_create(request):
    context = {
        'page_title': _('新建借用调拨申请'),
    }
    return render(request, 'borrowing/form.html', context)


@login_required
def request_edit(request, pk):
    borrow_request = get_object_or_404(BorrowRequest, pk=pk)
    
    context = {
        'page_title': _('编辑借用调拨申请'),
        'borrow_request': borrow_request,
    }
    return render(request, 'borrowing/form.html', context)


@login_required
def request_submit(request, pk):
    borrow_request = get_object_or_404(BorrowRequest, pk=pk)
    
    if request.method == 'POST':
        borrow_request.status = BorrowRequest.Status.PENDING
        borrow_request.save()
        messages.success(request, _('借用调拨申请已提交！'))
    
    return redirect('borrowing:detail', pk=borrow_request.pk)


@login_required
def request_withdraw(request, pk):
    borrow_request = get_object_or_404(BorrowRequest, pk=pk)
    
    if request.method == 'POST':
        borrow_request.status = BorrowRequest.Status.CANCELLED
        borrow_request.save()
        messages.success(request, _('借用调拨申请已撤回！'))
    
    return redirect('borrowing:detail', pk=borrow_request.pk)


@login_required
def request_approve(request, pk):
    borrow_request = get_object_or_404(BorrowRequest, pk=pk)
    
    if request.method == 'POST':
        borrow_request.status = BorrowRequest.Status.APPROVED
        borrow_request.save()
        messages.success(request, _('借用调拨申请已批准！'))
    
    return redirect('borrowing:detail', pk=borrow_request.pk)


@login_required
def request_reject(request, pk):
    borrow_request = get_object_or_404(BorrowRequest, pk=pk)
    
    if request.method == 'POST':
        borrow_request.status = BorrowRequest.Status.REJECTED
        borrow_request.save()
        messages.success(request, _('借用调拨申请已拒绝！'))
    
    return redirect('borrowing:detail', pk=borrow_request.pk)


@login_required
def request_execute(request, pk):
    borrow_request = get_object_or_404(BorrowRequest, pk=pk)
    
    if request.method == 'POST':
        borrow_request.status = BorrowRequest.Status.COMPLETED
        borrow_request.save()
        messages.success(request, _('借用已执行！'))
    
    return redirect('borrowing:detail', pk=borrow_request.pk)


@login_required
def request_return(request, pk):
    borrow_request = get_object_or_404(BorrowRequest, pk=pk)
    
    if request.method == 'POST':
        borrow_request.is_returned = True
        borrow_request.status = BorrowRequest.Status.COMPLETED
        borrow_request.save()
        messages.success(request, _('物资已归还！'))
    
    return redirect('borrowing:detail', pk=borrow_request.pk)


@login_required
def overdue_list(request):
    from django.utils import timezone
    today = timezone.now().date()
    
    overdue_requests = BorrowRequest.objects.filter(
        status=BorrowRequest.Status.APPROVED,
        is_returned=False,
        expected_return_date__lt=today
    ).select_related('requester', 'source_area', 'target_area').order_by('-created_at')
    
    context = {
        'page_title': _('逾期借用列表'),
        'requests': overdue_requests,
    }
    return render(request, 'borrowing/overdue_list.html', context)


@login_required
def history_list(request):
    histories = BorrowHistory.objects.select_related(
        'facility', 'borrow_request', 'from_area', 'to_area', 'operator'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('借用历史记录'),
        'histories': histories,
    }
    return render(request, 'borrowing/history_list.html', context)
