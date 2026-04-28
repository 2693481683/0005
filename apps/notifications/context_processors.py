from django.utils import timezone


def unread_notifications(request):
    if not request.user.is_authenticated:
        return {}
    
    from apps.notifications.models import Notification, ToDoItem
    
    unread_count = Notification.objects.filter(
        recipient=request.user,
        is_read=False,
        status__in=[Notification.Status.UNREAD, Notification.Status.READ]
    ).count()
    
    pending_todos = ToDoItem.objects.filter(
        assignee=request.user,
        status=ToDoItem.Status.PENDING
    ).count()
    
    urgent_notifications = Notification.objects.filter(
        recipient=request.user,
        is_read=False,
        is_urgent=True
    ).count()
    
    overdue_todos = ToDoItem.objects.filter(
        assignee=request.user,
        status=ToDoItem.Status.PENDING,
        due_date__lt=timezone.now().date()
    ).count()
    
    return {
        'unread_notifications_count': unread_count,
        'pending_todos_count': pending_todos,
        'urgent_notifications_count': urgent_notifications,
        'overdue_todos_count': overdue_todos,
    }
