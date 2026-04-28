from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .models import BudgetType, AreaBudget, CategoryBudget, BudgetAdjustment, BudgetTransaction, BudgetWarning


@login_required
def budget_list(request):
    from django.utils import timezone
    current_year = timezone.now().year
    
    budgets = AreaBudget.objects.filter(
        year=current_year
    ).select_related('area', 'budget_type').order_by('area', 'budget_type')
    
    context = {
        'page_title': _('预算列表'),
        'budgets': budgets,
        'current_year': current_year,
    }
    return render(request, 'budget/list.html', context)


@login_required
def budget_year_list(request, year):
    budgets = AreaBudget.objects.filter(
        year=year
    ).select_related('area', 'budget_type').order_by('area', 'budget_type')
    
    context = {
        'page_title': _(f'{year}年预算列表'),
        'budgets': budgets,
        'year': year,
    }
    return render(request, 'budget/list.html', context)


@login_required
def budget_detail(request, pk):
    budget = get_object_or_404(AreaBudget, pk=pk)
    
    context = {
        'page_title': _('预算详情'),
        'budget': budget,
    }
    return render(request, 'budget/detail.html', context)


@login_required
def budget_create(request):
    context = {
        'page_title': _('新建预算'),
    }
    return render(request, 'budget/form.html', context)


@login_required
def budget_edit(request, pk):
    budget = get_object_or_404(AreaBudget, pk=pk)
    
    context = {
        'page_title': _('编辑预算'),
        'budget': budget,
    }
    return render(request, 'budget/form.html', context)


@login_required
def category_budget_list(request):
    category_budgets = CategoryBudget.objects.select_related(
        'area_budget', 'category'
    ).order_by('area_budget', 'category')
    
    context = {
        'page_title': _('分类预算列表'),
        'category_budgets': category_budgets,
    }
    return render(request, 'budget/category_list.html', context)


@login_required
def category_budget_detail(request, pk):
    category_budget = get_object_or_404(CategoryBudget, pk=pk)
    
    context = {
        'page_title': _('分类预算详情'),
        'category_budget': category_budget,
    }
    return render(request, 'budget/category_detail.html', context)


@login_required
def category_budget_create(request):
    context = {
        'page_title': _('新建分类预算'),
    }
    return render(request, 'budget/category_form.html', context)


@login_required
def adjustment_list(request):
    adjustments = BudgetAdjustment.objects.select_related(
        'source_area_budget', 'target_area_budget', 'requester'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('预算调整列表'),
        'adjustments': adjustments,
    }
    return render(request, 'budget/adjustment_list.html', context)


@login_required
def adjustment_detail(request, pk):
    adjustment = get_object_or_404(BudgetAdjustment, pk=pk)
    
    context = {
        'page_title': _('预算调整详情'),
        'adjustment': adjustment,
    }
    return render(request, 'budget/adjustment_detail.html', context)


@login_required
def adjustment_create(request):
    context = {
        'page_title': _('新建预算调整'),
    }
    return render(request, 'budget/adjustment_form.html', context)


@login_required
def adjustment_approve(request, pk):
    adjustment = get_object_or_404(BudgetAdjustment, pk=pk)
    
    if request.method == 'POST':
        adjustment.status = BudgetAdjustment.Status.APPROVED
        adjustment.save()
        messages.success(request, _('预算调整已批准！'))
    
    return redirect('budget:adjustment_detail', pk=adjustment.pk)


@login_required
def adjustment_reject(request, pk):
    adjustment = get_object_or_404(BudgetAdjustment, pk=pk)
    
    if request.method == 'POST':
        adjustment.status = BudgetAdjustment.Status.REJECTED
        adjustment.save()
        messages.success(request, _('预算调整已拒绝！'))
    
    return redirect('budget:adjustment_detail', pk=adjustment.pk)


@login_required
def transaction_list(request):
    transactions = BudgetTransaction.objects.select_related(
        'area_budget', 'category_budget', 'operator'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('预算交易记录'),
        'transactions': transactions,
    }
    return render(request, 'budget/transaction_list.html', context)


@login_required
def transaction_detail(request, pk):
    transaction = get_object_or_404(BudgetTransaction, pk=pk)
    
    context = {
        'page_title': _('预算交易详情'),
        'transaction': transaction,
    }
    return render(request, 'budget/transaction_detail.html', context)


@login_required
def warning_list(request):
    warnings = BudgetWarning.objects.select_related(
        'area_budget', 'category_budget', 'handled_by'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('预算预警列表'),
        'warnings': warnings,
    }
    return render(request, 'budget/warning_list.html', context)


@login_required
def warning_handle(request, pk):
    warning = get_object_or_404(BudgetWarning, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        warning.is_handled = True
        warning.handled_by = request.user
        warning.handled_at = timezone.now()
        warning.save()
        messages.success(request, _('预警已处理！'))
    
    return redirect('budget:warning_list')


@login_required
def budget_overview(request):
    from django.utils import timezone
    current_year = timezone.now().year
    
    budgets = AreaBudget.objects.filter(
        year=current_year
    ).select_related('area', 'budget_type')
    
    context = {
        'page_title': _('预算概览'),
        'budgets': budgets,
        'current_year': current_year,
    }
    return render(request, 'budget/overview.html', context)
