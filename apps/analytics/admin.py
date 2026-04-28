from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import HealthScore, RiskAssessment, TCORecord, DashboardSnapshot, HealthTrend


class HealthTrendInline(admin.TabularInline):
    model = HealthTrend
    extra = 0
    readonly_fields = [
        'trend_type', 'trend_date', 'avg_health_score',
        'min_health_score', 'max_health_score', 'avg_risk_score'
    ]
    can_delete = False
    max_num = 10


@admin.register(HealthScore)
class HealthScoreAdmin(admin.ModelAdmin):
    list_display = [
        'facility', 'total_score', 'health_level',
        'structural_score', 'performance_score', 'maintenance_score',
        'sensor_score', 'age_score',
        'predicted_failure_days', 'failure_probability',
        'score_time', 'is_latest'
    ]
    list_filter = [
        'health_level', 'is_latest', 'score_time'
    ]
    search_fields = [
        'facility__asset_code', 'facility__name'
    ]
    readonly_fields = [
        'total_score', 'health_level', 'score_time'
    ]
    ordering = ['-score_time']
    raw_id_fields = ['facility']
    date_hierarchy = 'score_time'
    fieldsets = (
        (_('基本信息'), {
            'fields': ('facility', 'score_time', 'is_latest')
        }),
        (_('综合评分'), {
            'fields': ('total_score', 'health_level')
        }),
        (_('分项评分'), {
            'fields': (
                'structural_score', 'performance_score',
                'maintenance_score', 'sensor_score', 'age_score'
            )
        }),
        (_('异常统计'), {
            'fields': ('anomaly_count', 'recent_anomalies')
        }),
        (_('维护统计'), {
            'fields': (
                'last_maintenance_days', 'overdue_maintenance_days',
                'maintenance_count', 'critical_maintenance_count'
            )
        }),
        (_('预测信息'), {
            'fields': ('predicted_failure_days', 'failure_probability')
        }),
        (_('详细数据'), {
            'fields': ('factors',),
            'classes': ('collapse',)
        }),
    )


@admin.register(RiskAssessment)
class RiskAssessmentAdmin(admin.ModelAdmin):
    list_display = [
        'facility', 'risk_score', 'risk_level', 'priority',
        'importance_score', 'failure_rate_score', 'age_score',
        'maintenance_backlog_score', 'sensor_anomaly_score',
        'recommended_due_days', 'is_resolved',
        'assessment_time', 'is_latest'
    ]
    list_filter = [
        'risk_level', 'priority', 'is_latest', 'is_resolved',
        'assessment_time'
    ]
    search_fields = [
        'facility__asset_code', 'facility__name',
        'failure_consequence', 'recommended_action'
    ]
    readonly_fields = [
        'risk_score', 'risk_level', 'priority', 'recommended_due_days',
        'assessment_time'
    ]
    ordering = ['-assessment_time']
    raw_id_fields = ['facility', 'resolved_by']
    date_hierarchy = 'assessment_time'
    fieldsets = (
        (_('基本信息'), {
            'fields': ('facility', 'assessment_time', 'is_latest')
        }),
        (_('风险评级'), {
            'fields': ('risk_score', 'risk_level', 'priority', 'recommended_due_days')
        }),
        (_('风险因子'), {
            'fields': (
                'importance_score', 'failure_rate_score',
                'age_score', 'maintenance_backlog_score',
                'sensor_anomaly_score'
            )
        }),
        (_('分析与建议'), {
            'fields': (
                'failure_consequence', 'recommended_action',
                'estimated_cost'
            )
        }),
        (_('处置状态'), {
            'fields': (
                'is_resolved', 'resolved_time', 'resolved_by',
                'resolution_notes'
            )
        }),
        (_('详细数据'), {
            'fields': ('factors',),
            'classes': ('collapse',)
        }),
    )


@admin.register(TCORecord)
class TCORecordAdmin(admin.ModelAdmin):
    list_display = [
        'facility', 'cost_type', 'amount',
        'cost_date', 'description',
        'vendor', 'invoice_number',
        'created_by', 'created_at'
    ]
    list_filter = [
        'cost_type', 'cost_date', 'created_at'
    ]
    search_fields = [
        'facility__asset_code', 'facility__name',
        'description', 'vendor', 'invoice_number'
    ]
    readonly_fields = ['created_at']
    ordering = ['-cost_date', '-created_at']
    raw_id_fields = ['facility', 'related_maintenance', 'related_purchase', 'created_by']
    date_hierarchy = 'cost_date'
    fieldsets = (
        (_('基本信息'), {
            'fields': ('facility', 'cost_type', 'amount')
        }),
        (_('日期与描述'), {
            'fields': ('cost_date', 'description')
        }),
        (_('关联记录'), {
            'fields': ('related_maintenance', 'related_purchase')
        }),
        (_('财务信息'), {
            'fields': ('vendor', 'invoice_number')
        }),
        (_('创建信息'), {
            'fields': ('created_by', 'created_at')
        }),
    )


@admin.register(DashboardSnapshot)
class DashboardSnapshotAdmin(admin.ModelAdmin):
    list_display = [
        'snapshot_type', 'snapshot_date',
        'total_facilities', 'active_facilities',
        'average_health_score',
        'risk_critical', 'risk_high',
        'budget_utilization_percentage',
        'created_at'
    ]
    list_filter = [
        'snapshot_type', 'snapshot_date', 'created_at'
    ]
    search_fields = ['snapshot_date']
    readonly_fields = ['created_at']
    ordering = ['-snapshot_date', '-created_at']
    raw_id_fields = ['created_by']
    date_hierarchy = 'snapshot_date'
    fieldsets = (
        (_('基本信息'), {
            'fields': ('snapshot_type', 'snapshot_date', 'created_by', 'created_at')
        }),
        (_('设备统计'), {
            'fields': (
                'total_facilities', 'active_facilities'
            )
        }),
        (_('健康状态'), {
            'fields': (
                'health_excellent', 'health_good', 'health_fair',
                'health_poor', 'health_critical', 'average_health_score'
            )
        }),
        (_('风险状态'), {
            'fields': (
                'risk_critical', 'risk_high', 'risk_medium', 'risk_low'
            )
        }),
        (_('维修统计'), {
            'fields': (
                'maintenance_pending', 'maintenance_in_progress',
                'maintenance_completed', 'maintenance_total_cost'
            )
        }),
        (_('预算与成本'), {
            'fields': ('total_tco', 'budget_utilization_percentage')
        }),
        (_('IoT数据'), {
            'fields': (
                'sensor_data_count', 'anomaly_count',
                'ai_predictions_count', 'predicted_failures'
            )
        }),
        (_('详细数据'), {
            'fields': ('snapshot_data',),
            'classes': ('collapse',)
        }),
    )


@admin.register(HealthTrend)
class HealthTrendAdmin(admin.ModelAdmin):
    list_display = [
        'facility', 'trend_type', 'trend_date',
        'avg_health_score', 'min_health_score', 'max_health_score',
        'avg_risk_score', 'anomaly_count', 'maintenance_count'
    ]
    list_filter = [
        'trend_type', 'trend_date'
    ]
    search_fields = [
        'facility__asset_code', 'facility__name'
    ]
    readonly_fields = [
        'avg_health_score', 'min_health_score', 'max_health_score',
        'avg_risk_score'
    ]
    ordering = ['facility', '-trend_date']
    raw_id_fields = ['facility']
    date_hierarchy = 'trend_date'
    fieldsets = (
        (_('基本信息'), {
            'fields': ('facility', 'trend_type', 'trend_date')
        }),
        (_('健康评分趋势'), {
            'fields': ('avg_health_score', 'min_health_score', 'max_health_score')
        }),
        (_('风险评分趋势'), {
            'fields': ('avg_risk_score',)
        }),
        (_('统计数据'), {
            'fields': ('anomaly_count', 'maintenance_count', 'sensor_data_count')
        }),
        (_('详细数据'), {
            'fields': ('trend_data',),
            'classes': ('collapse',)
        }),
    )
