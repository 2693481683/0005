from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.db.models import Avg, Sum, Count, Q, Case, When, F, Value, FloatField
from django.db.models.functions import TruncMonth, TruncWeek, TruncDay, Coalesce
from django.http import JsonResponse
from datetime import timedelta
from decimal import Decimal

from .models import HealthScore, RiskAssessment, TCORecord, DashboardSnapshot, HealthTrend


@login_required
def dashboard(request):
    now = timezone.now()
    today = now.date()
    last_30_days = today - timedelta(days=30)
    last_7_days = today - timedelta(days=7)
    
    latest_health_scores = HealthScore.objects.filter(
        is_latest=True
    ).select_related('facility')
    
    total_facilities = latest_health_scores.count()
    
    health_counts = {
        'excellent': latest_health_scores.filter(health_level=HealthScore.HealthLevel.EXCELLENT).count(),
        'good': latest_health_scores.filter(health_level=HealthScore.HealthLevel.GOOD).count(),
        'fair': latest_health_scores.filter(health_level=HealthScore.HealthLevel.FAIR).count(),
        'poor': latest_health_scores.filter(health_level=HealthScore.HealthLevel.POOR).count(),
        'critical': latest_health_scores.filter(health_level=HealthScore.HealthLevel.CRITICAL).count(),
    }
    
    avg_health_score = latest_health_scores.aggregate(
        avg=Avg('total_score')
    )['avg'] or 0
    
    latest_risk_assessments = RiskAssessment.objects.filter(
        is_latest=True
    ).select_related('facility')
    
    risk_counts = {
        'very_low': latest_risk_assessments.filter(risk_level=RiskAssessment.RiskLevel.VERY_LOW).count(),
        'low': latest_risk_assessments.filter(risk_level=RiskAssessment.RiskLevel.LOW).count(),
        'medium': latest_risk_assessments.filter(risk_level=RiskAssessment.RiskLevel.MEDIUM).count(),
        'high': latest_risk_assessments.filter(risk_level=RiskAssessment.RiskLevel.HIGH).count(),
        'critical': latest_risk_assessments.filter(risk_level=RiskAssessment.RiskLevel.CRITICAL).count(),
    }
    
    high_risk_devices = RiskAssessment.objects.filter(
        is_latest=True,
        risk_level__in=[RiskAssessment.RiskLevel.CRITICAL, RiskAssessment.RiskLevel.HIGH],
        is_resolved=False
    ).select_related('facility').order_by('-risk_score')[:10]
    
    critical_health_devices = HealthScore.objects.filter(
        is_latest=True,
        health_level__in=[HealthScore.HealthLevel.CRITICAL, HealthScore.HealthLevel.POOR]
    ).select_related('facility').order_by('total_score')[:10]
    
    total_tco = TCORecord.objects.filter(
        cost_date__gte=today.replace(month=1, day=1)
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    tco_by_type = TCORecord.objects.filter(
        cost_date__gte=last_30_days
    ).values('cost_type').annotate(
        total=Sum('amount')
    ).order_by('-total')
    
    recent_tco = TCORecord.objects.select_related(
        'facility'
    ).order_by('-cost_date', '-created_at')[:20]
    
    health_trend = HealthTrend.objects.filter(
        trend_type=HealthTrend.TrendType.DAILY,
        trend_date__gte=last_30_days
    ).values('trend_date').annotate(
        avg_score=Avg('avg_health_score')
    ).order_by('trend_date')
    
    latest_snapshots = DashboardSnapshot.objects.order_by('-snapshot_date')[:5]
    
    context = {
        'page_title': _('数据分析仪表盘'),
        
        'total_facilities': total_facilities,
        'health_counts': health_counts,
        'avg_health_score': round(float(avg_health_score), 2),
        
        'risk_counts': risk_counts,
        
        'high_risk_devices': high_risk_devices,
        'critical_health_devices': critical_health_devices,
        
        'total_tco': total_tco,
        'tco_by_type': tco_by_type,
        'recent_tco': recent_tco,
        
        'health_trend': health_trend,
        'latest_snapshots': latest_snapshots,
    }
    return render(request, 'analytics/dashboard.html', context)


@login_required
def health_overview(request):
    latest_health_scores = HealthScore.objects.filter(
        is_latest=True
    ).select_related('facility').order_by('total_score')
    
    health_filter = request.GET.get('health')
    if health_filter:
        latest_health_scores = latest_health_scores.filter(health_level=health_filter)
    
    health_counts = {
        'total': latest_health_scores.count(),
        'excellent': latest_health_scores.filter(health_level=HealthScore.HealthLevel.EXCELLENT).count(),
        'good': latest_health_scores.filter(health_level=HealthScore.HealthLevel.GOOD).count(),
        'fair': latest_health_scores.filter(health_level=HealthScore.HealthLevel.FAIR).count(),
        'poor': latest_health_scores.filter(health_level=HealthScore.HealthLevel.POOR).count(),
        'critical': latest_health_scores.filter(health_level=HealthScore.HealthLevel.CRITICAL).count(),
    }
    
    avg_health = latest_health_scores.aggregate(
        avg_total=Avg('total_score'),
        avg_structural=Avg('structural_score'),
        avg_performance=Avg('performance_score'),
        avg_maintenance=Avg('maintenance_score'),
        avg_sensor=Avg('sensor_score'),
        avg_age=Avg('age_score'),
    )
    
    context = {
        'page_title': _('健康度概览'),
        'health_scores': latest_health_scores,
        'health_counts': health_counts,
        'avg_health': avg_health,
        'health_filter': health_filter,
    }
    return render(request, 'analytics/health_overview.html', context)


@login_required
def health_detail(request, pk):
    health_score = get_object_or_404(HealthScore, pk=pk)
    
    history = HealthScore.objects.filter(
        facility=health_score.facility
    ).select_related('facility').order_by('-score_time')[:30]
    
    trends = HealthTrend.objects.filter(
        facility=health_score.facility
    ).order_by('-trend_date')[:10]
    
    context = {
        'page_title': _('健康度详情'),
        'health_score': health_score,
        'history': history,
        'trends': trends,
    }
    return render(request, 'analytics/health_detail.html', context)


@login_required
def health_trends(request):
    trend_type = request.GET.get('type', 'daily')
    
    if trend_type == 'weekly':
        filter_type = HealthTrend.TrendType.WEEKLY
    elif trend_type == 'monthly':
        filter_type = HealthTrend.TrendType.MONTHLY
    else:
        filter_type = HealthTrend.TrendType.DAILY
    
    now = timezone.now().date()
    if trend_type == 'monthly':
        start_date = now - timedelta(days=365)
    elif trend_type == 'weekly':
        start_date = now - timedelta(days=90)
    else:
        start_date = now - timedelta(days=30)
    
    trends = HealthTrend.objects.filter(
        trend_type=filter_type,
        trend_date__gte=start_date
    ).values('trend_date').annotate(
        avg_health=Avg('avg_health_score'),
        avg_risk=Avg('avg_risk_score'),
        total_anomalies=Sum('anomaly_count'),
        total_maintenance=Sum('maintenance_count')
    ).order_by('trend_date')
    
    context = {
        'page_title': _('健康度趋势'),
        'trends': trends,
        'trend_type': trend_type,
    }
    return render(request, 'analytics/health_trends.html', context)


@login_required
def risk_overview(request):
    latest_risk_assessments = RiskAssessment.objects.filter(
        is_latest=True
    ).select_related('facility').order_by('-risk_score')
    
    risk_filter = request.GET.get('risk')
    if risk_filter:
        latest_risk_assessments = latest_risk_assessments.filter(risk_level=risk_filter)
    
    unresolved_filter = request.GET.get('unresolved')
    if unresolved_filter == '1':
        latest_risk_assessments = latest_risk_assessments.filter(is_resolved=False)
    
    risk_counts = {
        'total': latest_risk_assessments.count(),
        'very_low': latest_risk_assessments.filter(risk_level=RiskAssessment.RiskLevel.VERY_LOW).count(),
        'low': latest_risk_assessments.filter(risk_level=RiskAssessment.RiskLevel.LOW).count(),
        'medium': latest_risk_assessments.filter(risk_level=RiskAssessment.RiskLevel.MEDIUM).count(),
        'high': latest_risk_assessments.filter(risk_level=RiskAssessment.RiskLevel.HIGH).count(),
        'critical': latest_risk_assessments.filter(risk_level=RiskAssessment.RiskLevel.CRITICAL).count(),
        'unresolved': latest_risk_assessments.filter(is_resolved=False).count(),
    }
    
    avg_risk = latest_risk_assessments.aggregate(
        avg_risk=Avg('risk_score'),
        avg_importance=Avg('importance_score'),
        avg_failure_rate=Avg('failure_rate_score'),
        avg_age=Avg('age_score'),
        avg_maintenance_backlog=Avg('maintenance_backlog_score'),
        avg_sensor_anomaly=Avg('sensor_anomaly_score'),
    )
    
    context = {
        'page_title': _('风险评估概览'),
        'risk_assessments': latest_risk_assessments,
        'risk_counts': risk_counts,
        'avg_risk': avg_risk,
        'risk_filter': risk_filter,
        'unresolved_filter': unresolved_filter,
    }
    return render(request, 'analytics/risk_overview.html', context)


@login_required
def risk_detail(request, pk):
    risk_assessment = get_object_or_404(RiskAssessment, pk=pk)
    
    history = RiskAssessment.objects.filter(
        facility=risk_assessment.facility
    ).select_related('facility').order_by('-assessment_time')[:20]
    
    context = {
        'page_title': _('风险评估详情'),
        'risk_assessment': risk_assessment,
        'history': history,
    }
    return render(request, 'analytics/risk_detail.html', context)


@login_required
def high_risk_list(request):
    high_risk_assessments = RiskAssessment.objects.filter(
        is_latest=True,
        risk_level__in=[
            RiskAssessment.RiskLevel.CRITICAL,
            RiskAssessment.RiskLevel.HIGH
        ],
        is_resolved=False
    ).select_related('facility').order_by('-risk_score')
    
    context = {
        'page_title': _('高风险设备列表'),
        'risk_assessments': high_risk_assessments,
    }
    return render(request, 'analytics/risk_overview.html', context)


@login_required
def tco_overview(request):
    now = timezone.now().date()
    year_start = now.replace(month=1, day=1)
    month_start = now.replace(day=1)
    last_30_days = now - timedelta(days=30)
    
    tco_year = TCORecord.objects.filter(cost_date__gte=year_start).aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    tco_month = TCORecord.objects.filter(cost_date__gte=month_start).aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    tco_by_type = TCORecord.objects.filter(
        cost_date__gte=year_start
    ).values('cost_type').annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('-total')
    
    tco_by_month = TCORecord.objects.filter(
        cost_date__gte=year_start
    ).annotate(
        month=TruncMonth('cost_date')
    ).values('month').annotate(
        total=Sum('amount')
    ).order_by('month')
    
    recent_tco = TCORecord.objects.select_related(
        'facility'
    ).order_by('-cost_date', '-created_at')[:50]
    
    context = {
        'page_title': _('全生命周期成本概览'),
        'tco_year': tco_year,
        'tco_month': tco_month,
        'tco_by_type': tco_by_type,
        'tco_by_month': tco_by_month,
        'recent_tco': recent_tco,
    }
    return render(request, 'analytics/tco_overview.html', context)


@login_required
def tco_detail(request, pk):
    tco_record = get_object_or_404(TCORecord, pk=pk)
    
    context = {
        'page_title': _('TCO记录详情'),
        'tco_record': tco_record,
    }
    return render(request, 'analytics/tco_detail.html', context)


@login_required
def tco_by_type(request):
    cost_type = request.GET.get('type')
    
    tco_records = TCORecord.objects.select_related('facility').order_by('-cost_date')
    
    if cost_type:
        tco_records = tco_records.filter(cost_type=cost_type)
    
    total_amount = tco_records.aggregate(total=Sum('amount'))['total'] or 0
    
    context = {
        'page_title': _('TCO按类型统计'),
        'tco_records': tco_records,
        'cost_type': cost_type,
        'total_amount': total_amount,
    }
    return render(request, 'analytics/tco_by_type.html', context)


@login_required
def report_list(request):
    report_types = [
        {'id': 'health_summary', 'name': _('健康度汇总报告'), 'description': _('设备健康状态汇总分析')},
        {'id': 'risk_assessment', 'name': _('风险评估报告'), 'description': _('设备风险等级分布与处置建议')},
        {'id': 'tco_analysis', 'name': _('TCO成本分析报告'), 'description': _('全生命周期成本分析')},
        {'id': 'maintenance_summary', 'name': _('维护汇总报告'), 'description': _('维修维护统计分析')},
        {'id': 'iot_summary', 'name': _('IoT数据报告'), 'description': _('传感器数据与异常分析')},
    ]
    
    context = {
        'page_title': _('报告列表'),
        'report_types': report_types,
    }
    return render(request, 'analytics/report_list.html', context)


@login_required
def report_generate(request, report_type):
    now = timezone.now().date()
    year_start = now.replace(month=1, day=1)
    
    report_data = {
        'report_type': report_type,
        'generated_at': now,
    }
    
    if report_type == 'health_summary':
        latest_health = HealthScore.objects.filter(is_latest=True)
        report_data.update({
            'title': _('健康度汇总报告'),
            'total_devices': latest_health.count(),
            'avg_health_score': latest_health.aggregate(avg=Avg('total_score'))['avg'] or 0,
            'health_distribution': {
                'excellent': latest_health.filter(health_level=HealthScore.HealthLevel.EXCELLENT).count(),
                'good': latest_health.filter(health_level=HealthScore.HealthLevel.GOOD).count(),
                'fair': latest_health.filter(health_level=HealthScore.HealthLevel.FAIR).count(),
                'poor': latest_health.filter(health_level=HealthScore.HealthLevel.POOR).count(),
                'critical': latest_health.filter(health_level=HealthScore.HealthLevel.CRITICAL).count(),
            }
        })
    
    elif report_type == 'risk_assessment':
        latest_risk = RiskAssessment.objects.filter(is_latest=True)
        report_data.update({
            'title': _('风险评估报告'),
            'total_devices': latest_risk.count(),
            'avg_risk_score': latest_risk.aggregate(avg=Avg('risk_score'))['avg'] or 0,
            'risk_distribution': {
                'very_low': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.VERY_LOW).count(),
                'low': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.LOW).count(),
                'medium': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.MEDIUM).count(),
                'high': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.HIGH).count(),
                'critical': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.CRITICAL).count(),
            },
            'high_risk_unresolved': latest_risk.filter(
                risk_level__in=[RiskAssessment.RiskLevel.CRITICAL, RiskAssessment.RiskLevel.HIGH],
                is_resolved=False
            ).count()
        })
    
    elif report_type == 'tco_analysis':
        tco_year = TCORecord.objects.filter(cost_date__gte=year_start)
        report_data.update({
            'title': _('TCO成本分析报告'),
            'year_total': tco_year.aggregate(total=Sum('amount'))['total'] or 0,
            'tco_by_type': tco_year.values('cost_type').annotate(
                total=Sum('amount'),
                count=Count('id')
            ).order_by('-total')
        })
    
    context = {
        'page_title': _('生成报告'),
        'report_data': report_data,
    }
    return render(request, 'analytics/report_generate.html', context)


@login_required
def snapshot_list(request):
    snapshots = DashboardSnapshot.objects.order_by('-snapshot_date', '-created_at')
    
    snapshot_type = request.GET.get('type')
    if snapshot_type:
        snapshots = snapshots.filter(snapshot_type=snapshot_type)
    
    context = {
        'page_title': _('仪表盘快照列表'),
        'snapshots': snapshots,
        'snapshot_type': snapshot_type,
    }
    return render(request, 'analytics/snapshot_list.html', context)


@login_required
def snapshot_detail(request, pk):
    snapshot = get_object_or_404(DashboardSnapshot, pk=pk)
    
    context = {
        'page_title': _('仪表盘快照详情'),
        'snapshot': snapshot,
    }
    return render(request, 'analytics/snapshot_detail.html', context)


@login_required
def api_health_data(request):
    latest_health = HealthScore.objects.filter(is_latest=True)
    
    health_distribution = {
        'excellent': latest_health.filter(health_level=HealthScore.HealthLevel.EXCELLENT).count(),
        'good': latest_health.filter(health_level=HealthScore.HealthLevel.GOOD).count(),
        'fair': latest_health.filter(health_level=HealthScore.HealthLevel.FAIR).count(),
        'poor': latest_health.filter(health_level=HealthScore.HealthLevel.POOR).count(),
        'critical': latest_health.filter(health_level=HealthScore.HealthLevel.CRITICAL).count(),
    }
    
    avg_scores = latest_health.aggregate(
        avg_total=Avg('total_score'),
        avg_structural=Avg('structural_score'),
        avg_performance=Avg('performance_score'),
        avg_maintenance=Avg('maintenance_score'),
        avg_sensor=Avg('sensor_score'),
        avg_age=Avg('age_score'),
    )
    
    critical_devices = list(latest_health.filter(
        health_level__in=[HealthScore.HealthLevel.CRITICAL, HealthScore.HealthLevel.POOR]
    ).values(
        'facility__asset_code', 'facility__name', 'total_score', 'health_level'
    ).order_by('total_score')[:10])
    
    return JsonResponse({
        'success': True,
        'data': {
            'health_distribution': health_distribution,
            'avg_scores': {
                'total': float(avg_scores['avg_total'] or 0),
                'structural': float(avg_scores['avg_structural'] or 0),
                'performance': float(avg_scores['avg_performance'] or 0),
                'maintenance': float(avg_scores['avg_maintenance'] or 0),
                'sensor': float(avg_scores['avg_sensor'] or 0),
                'age': float(avg_scores['avg_age'] or 0),
            },
            'critical_devices': critical_devices,
        }
    })


@login_required
def api_risk_data(request):
    latest_risk = RiskAssessment.objects.filter(is_latest=True)
    
    risk_distribution = {
        'very_low': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.VERY_LOW).count(),
        'low': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.LOW).count(),
        'medium': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.MEDIUM).count(),
        'high': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.HIGH).count(),
        'critical': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.CRITICAL).count(),
    }
    
    high_risk_devices = list(latest_risk.filter(
        risk_level__in=[RiskAssessment.RiskLevel.CRITICAL, RiskAssessment.RiskLevel.HIGH],
        is_resolved=False
    ).values(
        'facility__asset_code', 'facility__name', 'risk_score', 'risk_level',
        'priority', 'recommended_due_days'
    ).order_by('-risk_score')[:15])
    
    avg_factors = latest_risk.aggregate(
        avg_importance=Avg('importance_score'),
        avg_failure_rate=Avg('failure_rate_score'),
        avg_age=Avg('age_score'),
        avg_maintenance=Avg('maintenance_backlog_score'),
        avg_sensor=Avg('sensor_anomaly_score'),
    )
    
    return JsonResponse({
        'success': True,
        'data': {
            'risk_distribution': risk_distribution,
            'high_risk_devices': high_risk_devices,
            'avg_factors': {
                'importance': float(avg_factors['avg_importance'] or 0),
                'failure_rate': float(avg_factors['avg_failure_rate'] or 0),
                'age': float(avg_factors['avg_age'] or 0),
                'maintenance': float(avg_factors['avg_maintenance'] or 0),
                'sensor': float(avg_factors['avg_sensor'] or 0),
            },
        }
    })


@login_required
def api_tco_data(request):
    now = timezone.now().date()
    year_start = now.replace(month=1, day=1)
    
    tco_year = TCORecord.objects.filter(cost_date__gte=year_start)
    
    tco_by_type = list(tco_year.values('cost_type').annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('-total'))
    
    tco_by_month = list(tco_year.annotate(
        month=TruncMonth('cost_date')
    ).values('month').annotate(
        total=Sum('amount')
    ).order_by('month'))
    
    total_year = tco_year.aggregate(total=Sum('amount'))['total'] or 0
    
    return JsonResponse({
        'success': True,
        'data': {
            'total_year': float(total_year),
            'tco_by_type': [
                {
                    'cost_type': item['cost_type'],
                    'total': float(item['total']),
                    'count': item['count']
                }
                for item in tco_by_type
            ],
            'tco_by_month': [
                {
                    'month': item['month'].isoformat() if item['month'] else None,
                    'total': float(item['total'])
                }
                for item in tco_by_month
            ],
        }
    })


@login_required
def api_dashboard_data(request):
    now = timezone.now().date()
    year_start = now.replace(month=1, day=1)
    
    latest_health = HealthScore.objects.filter(is_latest=True)
    latest_risk = RiskAssessment.objects.filter(is_latest=True)
    
    health_counts = {
        'excellent': latest_health.filter(health_level=HealthScore.HealthLevel.EXCELLENT).count(),
        'good': latest_health.filter(health_level=HealthScore.HealthLevel.GOOD).count(),
        'fair': latest_health.filter(health_level=HealthScore.HealthLevel.FAIR).count(),
        'poor': latest_health.filter(health_level=HealthScore.HealthLevel.POOR).count(),
        'critical': latest_health.filter(health_level=HealthScore.HealthLevel.CRITICAL).count(),
    }
    
    risk_counts = {
        'very_low': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.VERY_LOW).count(),
        'low': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.LOW).count(),
        'medium': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.MEDIUM).count(),
        'high': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.HIGH).count(),
        'critical': latest_risk.filter(risk_level=RiskAssessment.RiskLevel.CRITICAL).count(),
    }
    
    tco_total = TCORecord.objects.filter(cost_date__gte=year_start).aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    health_trend = list(HealthTrend.objects.filter(
        trend_type=HealthTrend.TrendType.DAILY,
        trend_date__gte=now - timedelta(days=30)
    ).values('trend_date').annotate(
        avg_score=Avg('avg_health_score')
    ).order_by('trend_date'))
    
    return JsonResponse({
        'success': True,
        'data': {
            'total_devices': latest_health.count(),
            'avg_health_score': float(latest_health.aggregate(avg=Avg('total_score'))['avg'] or 0),
            'health_counts': health_counts,
            'risk_counts': risk_counts,
            'tco_total': float(tco_total),
            'high_risk_count': latest_risk.filter(
                risk_level__in=[RiskAssessment.RiskLevel.CRITICAL, RiskAssessment.RiskLevel.HIGH],
                is_resolved=False
            ).count(),
            'health_trend': [
                {
                    'date': item['trend_date'].isoformat(),
                    'avg_score': float(item['avg_score'])
                }
                for item in health_trend
            ],
        }
    })
