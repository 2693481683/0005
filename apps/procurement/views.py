from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .models import PurchaseRequest, PurchaseOrder


@login_required
def request_list(request):
    requests = PurchaseRequest.objects.select_related(
        'requester', 'department', 'area'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('采购申请列表'),
        'requests': requests,
    }
    return render(request, 'procurement/list.html', context)


@login_required
def request_detail(request, pk):
    purchase_request = get_object_or_404(PurchaseRequest, pk=pk)
    
    context = {
        'page_title': _('采购申请详情'),
        'purchase_request': purchase_request,
    }
    return render(request, 'procurement/detail.html', context)


@login_required
def request_create(request):
    context = {
        'page_title': _('新建采购申请'),
    }
    return render(request, 'procurement/form.html', context)


@login_required
def request_edit(request, pk):
    purchase_request = get_object_or_404(PurchaseRequest, pk=pk)
    
    context = {
        'page_title': _('编辑采购申请'),
        'purchase_request': purchase_request,
    }
    return render(request, 'procurement/form.html', context)


@login_required
def request_submit(request, pk):
    purchase_request = get_object_or_404(PurchaseRequest, pk=pk)
    
    if request.method == 'POST':
        purchase_request.status = PurchaseRequest.Status.PENDING
        purchase_request.save()
        messages.success(request, _('采购申请已提交！'))
    
    return redirect('procurement:detail', pk=purchase_request.pk)


@login_required
def request_withdraw(request, pk):
    purchase_request = get_object_or_404(PurchaseRequest, pk=pk)
    
    if request.method == 'POST':
        purchase_request.status = PurchaseRequest.Status.CANCELLED
        purchase_request.save()
        messages.success(request, _('采购申请已撤回！'))
    
    return redirect('procurement:detail', pk=purchase_request.pk)


@login_required
def request_approve(request, pk):
    purchase_request = get_object_or_404(PurchaseRequest, pk=pk)
    
    if request.method == 'POST':
        purchase_request.status = PurchaseRequest.Status.APPROVED
        purchase_request.save()
        messages.success(request, _('采购申请已批准！'))
    
    return redirect('procurement:detail', pk=purchase_request.pk)


@login_required
def request_reject(request, pk):
    purchase_request = get_object_or_404(PurchaseRequest, pk=pk)
    
    if request.method == 'POST':
        purchase_request.status = PurchaseRequest.Status.REJECTED
        purchase_request.save()
        messages.success(request, _('采购申请已拒绝！'))
    
    return redirect('procurement:detail', pk=purchase_request.pk)


@login_required
def order_list(request):
    orders = PurchaseOrder.objects.select_related(
        'purchase_request', 'supplier'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('采购订单列表'),
        'orders': orders,
    }
    return render(request, 'procurement/order_list.html', context)


@login_required
def order_detail(request, pk):
    order = get_object_or_404(PurchaseOrder, pk=pk)
    
    context = {
        'page_title': _('采购订单详情'),
        'order': order,
    }
    return render(request, 'procurement/order_detail.html', context)


@login_required
def order_create(request, pk):
    purchase_request = get_object_or_404(PurchaseRequest, pk=pk)
    
    context = {
        'page_title': _('新建采购订单'),
        'purchase_request': purchase_request,
    }
    return render(request, 'procurement/order_form.html', context)


@login_required
def order_edit(request, pk):
    order = get_object_or_404(PurchaseOrder, pk=pk)
    
    context = {
        'page_title': _('编辑采购订单'),
        'order': order,
    }
    return render(request, 'procurement/order_form.html', context)
