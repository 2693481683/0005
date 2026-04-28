from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .models import NotificationType, Notification, ToDoItem, NotificationTemplate, SystemAlert


@login_required
def notification_list(request):
    notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related(
        'notification_type'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('我的消息'),
        'notifications': notifications,
    }
    return render(request, 'notifications/list.html', context)


@login_required
def my_notifications(request):
    notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related(
        'notification_type'
    ).order_by('-created_at')
    
    context = {
        'page_title': _('我的消息'),
        'notifications': notifications,
    }
    return render(request, 'notifications/list.html', context)


@login_required
def notification_detail(request, pk):
    notification = get_object_or_404(Notification, pk=pk)
    
    if not notification.is_read:
        notification.is_read = True
        notification.save()
    
    context = {
        'page_title': _('消息详情'),
        'notification': notification,
    }
    return render(request, 'notifications/detail.html', context)


@login_required
def notification_mark_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk)
    
    if request.method == 'POST':
        notification.is_read = True
        notification.save()
        messages.success(request, _('消息已标记为已读！'))
    
    return redirect('notifications:list')


@login_required
def notification_acknowledge(request, pk):
    notification = get_object_or_404(Notification, pk=pk)
    
    if request.method == 'POST':
        remarks = request.POST.get('remarks', '')
        notification.mark_as_acknowledged(remarks)
        messages.success(request, _('消息已确认！'))
    
    return redirect('notifications:list')


@login_required
def notification_dismiss(request, pk):
    notification = get_object_or_404(Notification, pk=pk)
    
    if request.method == 'POST':
        remarks = request.POST.get('remarks', '')
        notification.dismiss(remarks)
        messages.success(request, _('消息已驳回！'))
    
    return redirect('notifications:list')


@login_required
def notification_mark_all_read(request):
    if request.method == 'POST':
        Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).update(is_read=True)
        messages.success(request, _('所有消息已标记为已读！'))
    
    return redirect('notifications:list')


@login_required
def todo_list(request):
    todos = ToDoItem.objects.filter(
        assignee=request.user
    ).order_by('-is_urgent', '-is_important', 'due_date', '-created_at')
    
    context = {
        'page_title': _('我的待办事项'),
        'todos': todos,
    }
    return render(request, 'notifications/todo_list.html', context)


@login_required
def todo_detail(request, pk):
    todo = get_object_or_404(ToDoItem, pk=pk)
    
    context = {
        'page_title': _('待办详情'),
        'todo': todo,
    }
    return render(request, 'notifications/todo_detail.html', context)


@login_required
def todo_create(request):
    context = {
        'page_title': _('新建待办事项'),
    }
    return render(request, 'notifications/todo_form.html', context)


@login_required
def todo_edit(request, pk):
    todo = get_object_or_404(ToDoItem, pk=pk)
    
    context = {
        'page_title': _('编辑待办事项'),
        'todo': todo,
    }
    return render(request, 'notifications/todo_form.html', context)


@login_required
def todo_complete(request, pk):
    todo = get_object_or_404(ToDoItem, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        todo.status = ToDoItem.Status.COMPLETED
        todo.completed_at = timezone.now()
        todo.completed_by = request.user
        todo.save()
        messages.success(request, _('待办已完成！'))
    
    return redirect('notifications:todo_list')


@login_required
def todo_cancel(request, pk):
    todo = get_object_or_404(ToDoItem, pk=pk)
    
    if request.method == 'POST':
        todo.status = ToDoItem.Status.CANCELLED
        todo.save()
        messages.success(request, _('待办已取消！'))
    
    return redirect('notifications:todo_list')


@login_required
def alert_list(request):
    alerts = SystemAlert.objects.select_related(
        'handled_by'
    ).order_by('-is_handled', 'severity', '-created_at')
    
    context = {
        'page_title': _('系统预警列表'),
        'alerts': alerts,
    }
    return render(request, 'notifications/alert_list.html', context)


@login_required
def alert_detail(request, pk):
    alert = get_object_or_404(SystemAlert, pk=pk)
    
    context = {
        'page_title': _('系统预警详情'),
        'alert': alert,
    }
    return render(request, 'notifications/alert_detail.html', context)


@login_required
def alert_handle(request, pk):
    alert = get_object_or_404(SystemAlert, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        alert.is_handled = True
        alert.handled_by = request.user
        alert.handled_at = timezone.now()
        alert.save()
        messages.success(request, _('预警已处理！'))
    
    return redirect('notifications:alert_list')


@login_required
def type_list(request):
    types = NotificationType.objects.filter(is_active=True).order_by('-is_urgent', 'default_priority')
    
    context = {
        'page_title': _('通知类型列表'),
        'types': types,
    }
    return render(request, 'notifications/type_list.html', context)


@login_required
def type_detail(request, pk):
    notification_type = get_object_or_404(NotificationType, pk=pk)
    
    context = {
        'page_title': _('通知类型详情'),
        'notification_type': notification_type,
    }
    return render(request, 'notifications/type_detail.html', context)


@login_required
def type_create(request):
    context = {
        'page_title': _('新建通知类型'),
    }
    return render(request, 'notifications/type_form.html', context)


@login_required
def type_edit(request, pk):
    notification_type = get_object_or_404(NotificationType, pk=pk)
    
    context = {
        'page_title': _('编辑通知类型'),
        'notification_type': notification_type,
    }
    return render(request, 'notifications/type_form.html', context)


@login_required
def template_list(request):
    templates = NotificationTemplate.objects.select_related(
        'notification_type'
    ).filter(is_active=True).order_by('template_type', 'code')
    
    context = {
        'page_title': _('通知模板列表'),
        'templates': templates,
    }
    return render(request, 'notifications/template_list.html', context)


@login_required
def template_detail(request, pk):
    template = get_object_or_404(NotificationTemplate, pk=pk)
    
    context = {
        'page_title': _('通知模板详情'),
        'template': template,
    }
    return render(request, 'notifications/template_detail.html', context)


@login_required
def template_create(request):
    context = {
        'page_title': _('新建通知模板'),
    }
    return render(request, 'notifications/template_form.html', context)


@login_required
def template_edit(request, pk):
    template = get_object_or_404(NotificationTemplate, pk=pk)
    
    context = {
        'page_title': _('编辑通知模板'),
        'template': template,
    }
    return render(request, 'notifications/template_form.html', context)
