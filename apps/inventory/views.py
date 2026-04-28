from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .models import Warehouse, InventoryRecord, Stock


@login_required
def warehouse_list(request):
    warehouses = Warehouse.objects.filter(is_active=True).order_by('code')
    
    context = {
        'page_title': _('仓库列表'),
        'warehouses': warehouses,
    }
    return render(request, 'inventory/warehouse_list.html', context)


@login_required
def warehouse_detail(request, pk):
    warehouse = get_object_or_404(Warehouse, pk=pk)
    
    context = {
        'page_title': _('仓库详情'),
        'warehouse': warehouse,
    }
    return render(request, 'inventory/warehouse_detail.html', context)


@login_required
def warehouse_create(request):
    context = {
        'page_title': _('新建仓库'),
    }
    return render(request, 'inventory/warehouse_form.html', context)


@login_required
def warehouse_edit(request, pk):
    warehouse = get_object_or_404(Warehouse, pk=pk)
    
    context = {
        'page_title': _('编辑仓库'),
        'warehouse': warehouse,
    }
    return render(request, 'inventory/warehouse_form.html', context)


@login_required
def stock_list(request):
    stocks = Stock.objects.select_related(
        'warehouse', 'category'
    ).order_by('warehouse', 'category', 'name')
    
    context = {
        'page_title': _('库存列表'),
        'stocks': stocks,
    }
    return render(request, 'inventory/stock_list.html', context)


@login_required
def stock_detail(request, pk):
    stock = get_object_or_404(Stock, pk=pk)
    
    context = {
        'page_title': _('库存详情'),
        'stock': stock,
    }
    return render(request, 'inventory/stock_detail.html', context)


@login_required
def stock_adjust(request, pk):
    stock = get_object_or_404(Stock, pk=pk)
    
    context = {
        'page_title': _('调整库存'),
        'stock': stock,
    }
    return render(request, 'inventory/stock_adjust.html', context)


@login_required
def record_list(request):
    records = InventoryRecord.objects.select_related(
        'warehouse', 'operator', 'purchase_order'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('出入库记录'),
        'records': records,
    }
    return render(request, 'inventory/record_list.html', context)


@login_required
def record_in_list(request):
    records = InventoryRecord.objects.filter(
        record_type__in=[
            InventoryRecord.Type.PURCHASE_IN,
            InventoryRecord.Type.RETURN_IN,
            InventoryRecord.Type.TRANSFER_IN,
            InventoryRecord.Type.OTHER_IN
        ]
    ).select_related('warehouse', 'operator').order_by('-created_at')
    
    context = {
        'page_title': _('入库记录'),
        'records': records,
    }
    return render(request, 'inventory/record_list.html', context)


@login_required
def record_out_list(request):
    records = InventoryRecord.objects.filter(
        record_type__in=[
            InventoryRecord.Type.BORROW_OUT,
            InventoryRecord.Type.TRANSFER_OUT,
            InventoryRecord.Type.SCRAP_OUT,
            InventoryRecord.Type.OTHER_OUT
        ]
    ).select_related('warehouse', 'operator').order_by('-created_at')
    
    context = {
        'page_title': _('出库记录'),
        'records': records,
    }
    return render(request, 'inventory/record_list.html', context)


@login_required
def record_in_create(request):
    context = {
        'page_title': _('新建入库记录'),
    }
    return render(request, 'inventory/record_form.html', context)


@login_required
def record_out_create(request):
    context = {
        'page_title': _('新建出库记录'),
    }
    return render(request, 'inventory/record_form.html', context)


@login_required
def record_detail(request, pk):
    record = get_object_or_404(InventoryRecord, pk=pk)
    
    context = {
        'page_title': _('出入库记录详情'),
        'record': record,
    }
    return render(request, 'inventory/record_detail.html', context)
