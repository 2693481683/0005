from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.utils import timezone
from datetime import timedelta

from apps.facilities.models import Facility
from apps.procurement.models import PurchaseRequest
from apps.maintenance.models import MaintenanceRequest
from apps.borrowing.models import BorrowRequest
from apps.notifications.models import Notification
from apps.budget.models import AreaBudget
from apps.inspection.models import InspectionPlan, InspectionRecord


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html')


@login_required
def dashboard(request):
    user = request.user
    
    facilities_count = Facility.objects.filter(is_active=True).count()
    facilities_by_category = Facility.objects.filter(is_active=True).values('category__name').annotate(
        count=Count('id')
    )
    
    pending_approvals = 0
    if user.is_admin:
        pending_approvals = PurchaseRequest.objects.filter(
            status=PurchaseRequest.Status.PENDING
        ).count()
        pending_approvals += BorrowRequest.objects.filter(
            status=BorrowRequest.Status.PENDING
        ).count()
        pending_approvals += MaintenanceRequest.objects.filter(
            status=MaintenanceRequest.Status.PENDING
        ).count()
    
    pending_maintenance = MaintenanceRequest.objects.filter(
        status__in=[MaintenanceRequest.Status.PENDING, MaintenanceRequest.Status.IN_PROGRESS]
    ).count()
    
    overdue_borrows = BorrowRequest.objects.filter(
        status=BorrowRequest.Status.APPROVED,
        expected_return_date__lt=timezone.now().date()
    ).count()
    
    today = timezone.now().date()
    upcoming_inspections = InspectionRecord.objects.filter(
        scheduled_date__range=[today, today + timedelta(days=7)],
        status=InspectionRecord.Status.SCHEDULED
    ).count()
    
    pending_purchases = PurchaseRequest.objects.filter(
        status=PurchaseRequest.Status.PENDING
    ).count()
    
    recent_notifications = Notification.objects.filter(
        recipient=user,
        is_read=False
    ).order_by('-created_at')[:10]
    
    budget_overview = []
    if user.is_admin or user.is_finance:
        budgets = AreaBudget.objects.filter(year=timezone.now().year)
        for budget in budgets:
            budget_overview.append({
                'area': budget.area.name if budget.area else '全校',
                'total': float(budget.total_amount),
                'used': float(budget.used_amount),
                'remaining': float(budget.remaining_amount),
                'percentage': budget.utilization_percentage
            })
    
    return render(request, 'dashboard.html', {
        'facilities_count': facilities_count,
        'facilities_by_category': facilities_by_category,
        'pending_approvals': pending_approvals,
        'pending_maintenance': pending_maintenance,
        'overdue_borrows': overdue_borrows,
        'upcoming_inspections': upcoming_inspections,
        'pending_purchases': pending_purchases,
        'recent_notifications': recent_notifications,
        'budget_overview': budget_overview,
    })
