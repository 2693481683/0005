from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .models import Facility
from .forms import FacilityForm


@login_required
def facility_list(request):
    facilities = Facility.objects.filter(is_active=True).select_related(
        'category', 'area', 'responsible_person', 'supplier'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('设施档案'),
        'facilities': facilities,
    }
    return render(request, 'facilities/list.html', context)


@login_required
def facility_detail(request, pk):
    facility = get_object_or_404(Facility, pk=pk)
    
    context = {
        'page_title': _('设施详情'),
        'facility': facility,
    }
    return render(request, 'facilities/detail.html', context)


@login_required
def facility_create(request):
    if request.method == 'POST':
        form = FacilityForm(request.POST, request.FILES)
        if form.is_valid():
            facility = form.save(commit=False)
            facility.created_by = request.user
            facility.save()
            messages.success(request, _('设施创建成功！'))
            return redirect('facilities:detail', pk=facility.pk)
    else:
        form = FacilityForm()
    
    context = {
        'page_title': _('新建设施'),
        'form': form,
    }
    return render(request, 'facilities/form.html', context)


@login_required
def facility_edit(request, pk):
    facility = get_object_or_404(Facility, pk=pk)
    
    if request.method == 'POST':
        form = FacilityForm(request.POST, request.FILES, instance=facility)
        if form.is_valid():
            facility = form.save(commit=False)
            facility.updated_by = request.user
            facility.save()
            messages.success(request, _('设施更新成功！'))
            return redirect('facilities:detail', pk=facility.pk)
    else:
        form = FacilityForm(instance=facility)
    
    context = {
        'page_title': _('编辑设施'),
        'form': form,
        'facility': facility,
    }
    return render(request, 'facilities/form.html', context)


@login_required
def facility_delete(request, pk):
    facility = get_object_or_404(Facility, pk=pk)
    
    if request.method == 'POST':
        facility.is_active = False
        facility.save()
        messages.success(request, _('设施已删除！'))
        return redirect('facilities:list')
    
    context = {
        'page_title': _('删除设施'),
        'facility': facility,
    }
    return render(request, 'facilities/delete.html', context)


@login_required
def facility_history(request, pk):
    facility = get_object_or_404(Facility, pk=pk)
    
    context = {
        'page_title': _('设施历史'),
        'facility': facility,
    }
    return render(request, 'facilities/history.html', context)


@login_required
def facility_search(request):
    query = request.GET.get('q', '')
    facilities = Facility.objects.filter(is_active=True)
    
    if query:
        facilities = facilities.filter(
            models.Q(asset_code__icontains=query) |
            models.Q(name__icontains=query) |
            models.Q(brand__icontains=query) |
            models.Q(model__icontains=query)
        )
    
    facilities = facilities.select_related(
        'category', 'area', 'responsible_person'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('设施搜索'),
        'facilities': facilities,
        'query': query,
    }
    return render(request, 'facilities/list.html', context)


@login_required
def facility_by_category(request, pk):
    from apps.core.models import FacilityCategory
    category = get_object_or_404(FacilityCategory, pk=pk)
    facilities = Facility.objects.filter(
        category=category,
        is_active=True
    ).select_related('area', 'responsible_person').order_by('-created_at')
    
    context = {
        'page_title': _('按分类查看设施'),
        'facilities': facilities,
        'category': category,
    }
    return render(request, 'facilities/list.html', context)


@login_required
def facility_by_area(request, pk):
    from apps.users.models import Area
    area = get_object_or_404(Area, pk=pk)
    facilities = Facility.objects.filter(
        area=area,
        is_active=True
    ).select_related('category', 'responsible_person').order_by('-created_at')
    
    context = {
        'page_title': _('按区域查看设施'),
        'facilities': facilities,
        'area': area,
    }
    return render(request, 'facilities/list.html', context)


from django.db import models
