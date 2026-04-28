from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.utils import timezone

from apps.core.models import TimeStampedModel


class HealthScore(TimeStampedModel):
    class HealthLevel(models.TextChoices):
        EXCELLENT = 'excellent', _('优秀 (90-100分)')
        GOOD = 'good', _('良好 (70-89分)')
        FAIR = 'fair', _('一般 (50-69分)')
        POOR = 'poor', _('较差 (30-49分)')
        CRITICAL = 'critical', _('危险 (0-29分)')

    facility = models.ForeignKey(
        'facilities.Facility',
        on_delete=models.CASCADE,
        related_name='health_scores',
        verbose_name=_('设备')
    )
    
    total_score = models.DecimalField(
        _('综合健康评分'),
        max_digits=5,
        decimal_places=2,
        default=100.00,
        help_text=_('0-100分，越高越好')
    )
    
    health_level = models.CharField(
        _('健康等级'),
        max_length=20,
        choices=HealthLevel.choices,
        default=HealthLevel.EXCELLENT
    )
    
    structural_score = models.DecimalField(
        _('结构健康评分'),
        max_digits=5,
        decimal_places=2,
        default=100.00,
        help_text=_('评估设备结构完整性的评分')
    )
    
    performance_score = models.DecimalField(
        _('性能健康评分'),
        max_digits=5,
        decimal_places=2,
        default=100.00,
        help_text=_('评估设备运行性能的评分')
    )
    
    maintenance_score = models.DecimalField(
        _('维护健康评分'),
        max_digits=5,
        decimal_places=2,
        default=100.00,
        help_text=_('评估设备维护状况的评分')
    )
    
    sensor_score = models.DecimalField(
        _('传感器健康评分'),
        max_digits=5,
        decimal_places=2,
        default=100.00,
        help_text=_('基于传感器数据的健康评分')
    )
    
    age_score = models.DecimalField(
        _('年限健康评分'),
        max_digits=5,
        decimal_places=2,
        default=100.00,
        help_text=_('基于使用年限的健康评分')
    )
    
    anomaly_count = models.PositiveIntegerField(_('异常检测次数'), default=0)
    recent_anomalies = models.PositiveIntegerField(_('近期异常次数'), default=0)
    
    last_maintenance_days = models.PositiveIntegerField(_('距上次维护天数'), default=0)
    overdue_maintenance_days = models.PositiveIntegerField(_('超期维护天数'), default=0)
    
    maintenance_count = models.PositiveIntegerField(_('历史维修次数'), default=0)
    critical_maintenance_count = models.PositiveIntegerField(_('重大维修次数'), default=0)
    
    predicted_failure_days = models.PositiveIntegerField(_('预测故障天数'), blank=True, null=True)
    failure_probability = models.FloatField(_('故障概率'), blank=True, null=True, help_text=_('0-1之间'))
    
    factors = models.JSONField(_('评分计算因子详情'), blank=True, null=True)
    
    score_time = models.DateTimeField(_('评分时间'), default=timezone.now)
    is_latest = models.BooleanField(_('是否为最新评分'), default=True)

    class Meta:
        verbose_name = _('健康评分记录')
        verbose_name_plural = _('健康评分记录')
        ordering = ['-score_time']
        indexes = [
            models.Index(fields=['facility', '-score_time']),
            models.Index(fields=['is_latest']),
            models.Index(fields=['health_level']),
            models.Index(fields=['total_score']),
        ]

    def __str__(self):
        return f'{self.facility.asset_code} - {self.total_score}分 ({self.get_health_level_display()})'

    def save(self, *args, **kwargs):
        if self.total_score >= 90:
            self.health_level = self.HealthLevel.EXCELLENT
        elif self.total_score >= 70:
            self.health_level = self.HealthLevel.GOOD
        elif self.total_score >= 50:
            self.health_level = self.HealthLevel.FAIR
        elif self.total_score >= 30:
            self.health_level = self.HealthLevel.POOR
        else:
            self.health_level = self.HealthLevel.CRITICAL
        
        if self.is_latest:
            HealthScore.objects.filter(
                facility=self.facility,
                is_latest=True
            ).exclude(pk=self.pk).update(is_latest=False)
        
        super().save(*args, **kwargs)

    def calculate_total_score(self):
        weights = {
            'structural': 0.25,
            'performance': 0.25,
            'maintenance': 0.20,
            'sensor': 0.20,
            'age': 0.10,
        }
        
        total = (
            float(self.structural_score) * weights['structural'] +
            float(self.performance_score) * weights['performance'] +
            float(self.maintenance_score) * weights['maintenance'] +
            float(self.sensor_score) * weights['sensor'] +
            float(self.age_score) * weights['age']
        )
        
        self.total_score = round(total, 2)
        return self.total_score


class RiskAssessment(TimeStampedModel):
    class RiskLevel(models.TextChoices):
        VERY_LOW = 'very_low', _('极低风险')
        LOW = 'low', _('低风险')
        MEDIUM = 'medium', _('中风险')
        HIGH = 'high', _('高风险')
        CRITICAL = 'critical', _('极高风险')

    class Priority(models.TextChoices):
        P1 = 'p1', _('紧急处置')
        P2 = 'p2', _('优先处置')
        P3 = 'p3', _('常规处置')
        P4 = 'p4', _('计划处置')

    facility = models.ForeignKey(
        'facilities.Facility',
        on_delete=models.CASCADE,
        related_name='risk_assessments',
        verbose_name=_('设备')
    )
    
    risk_score = models.DecimalField(
        _('风险评分'),
        max_digits=5,
        decimal_places=2,
        default=0,
        help_text=_('0-100分，越高风险越大')
    )
    
    risk_level = models.CharField(
        _('风险等级'),
        max_length=20,
        choices=RiskLevel.choices,
        default=RiskLevel.LOW
    )
    
    priority = models.CharField(
        _('处置优先级'),
        max_length=10,
        choices=Priority.choices,
        default=Priority.P4
    )
    
    importance_score = models.DecimalField(
        _('重要性评分'),
        max_digits=5,
        decimal_places=2,
        default=50,
        help_text=_('0-100分，评估设备对教学/运营的重要程度')
    )
    
    failure_rate_score = models.DecimalField(
        _('故障率评分'),
        max_digits=5,
        decimal_places=2,
        default=50,
        help_text=_('0-100分，越高故障率越高')
    )
    
    age_score = models.DecimalField(
        _('年限评分'),
        max_digits=5,
        decimal_places=2,
        default=50,
        help_text=_('0-100分，越高老化风险越大')
    )
    
    maintenance_backlog_score = models.DecimalField(
        _('维护欠账评分'),
        max_digits=5,
        decimal_places=2,
        default=0,
        help_text=_('0-100分，越高维护欠账越多')
    )
    
    sensor_anomaly_score = models.DecimalField(
        _('传感器异常评分'),
        max_digits=5,
        decimal_places=2,
        default=0,
        help_text=_('0-100分，越高异常越频繁')
    )
    
    failure_consequence = models.TextField(
        _('故障后果分析'),
        blank=True,
        null=True,
        help_text=_('描述该设备故障可能造成的影响')
    )
    
    recommended_action = models.TextField(
        _('推荐处置措施'),
        blank=True,
        null=True,
        help_text=_('针对该风险等级的处置建议')
    )
    
    estimated_cost = models.DecimalField(
        _('预计处置成本'),
        max_digits=14,
        decimal_places=2,
        blank=True,
        null=True,
        help_text=_('预计的维修/更换成本')
    )
    
    recommended_due_days = models.PositiveIntegerField(
        _('建议处置期限(天)'),
        default=30,
        help_text=_('建议在多少天内处置')
    )
    
    factors = models.JSONField(_('风险评估因子详情'), blank=True, null=True)
    
    assessment_time = models.DateTimeField(_('评估时间'), default=timezone.now)
    is_latest = models.BooleanField(_('是否为最新评估'), default=True)
    
    is_resolved = models.BooleanField(_('是否已处置'), default=False)
    resolved_time = models.DateTimeField(_('处置时间'), blank=True, null=True)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='resolved_risks',
        verbose_name=_('处置人'),
        blank=True,
        null=True
    )
    resolution_notes = models.TextField(_('处置说明'), blank=True, null=True)

    class Meta:
        verbose_name = _('风险评估记录')
        verbose_name_plural = _('风险评估记录')
        ordering = ['-assessment_time']
        indexes = [
            models.Index(fields=['facility', '-assessment_time']),
            models.Index(fields=['is_latest']),
            models.Index(fields=['risk_level']),
            models.Index(fields=['priority']),
            models.Index(fields=['is_resolved']),
        ]

    def __str__(self):
        return f'{self.facility.asset_code} - {self.get_risk_level_display()} ({self.risk_score}分)'

    def save(self, *args, **kwargs):
        weights = {
            'importance': 0.30,
            'failure_rate': 0.25,
            'age': 0.15,
            'maintenance_backlog': 0.15,
            'sensor_anomaly': 0.15,
        }
        
        self.risk_score = round(
            float(self.importance_score) * weights['importance'] +
            float(self.failure_rate_score) * weights['failure_rate'] +
            float(self.age_score) * weights['age'] +
            float(self.maintenance_backlog_score) * weights['maintenance_backlog'] +
            float(self.sensor_anomaly_score) * weights['sensor_anomaly'],
            2
        )
        
        if self.risk_score >= 80:
            self.risk_level = self.RiskLevel.CRITICAL
            self.priority = self.Priority.P1
        elif self.risk_score >= 60:
            self.risk_level = self.RiskLevel.HIGH
            self.priority = self.Priority.P2
        elif self.risk_score >= 40:
            self.risk_level = self.RiskLevel.MEDIUM
            self.priority = self.Priority.P3
        elif self.risk_score >= 20:
            self.risk_level = self.RiskLevel.LOW
            self.priority = self.Priority.P4
        else:
            self.risk_level = self.RiskLevel.VERY_LOW
            self.priority = self.Priority.P4
        
        if self.risk_score >= 80:
            self.recommended_due_days = 7
        elif self.risk_score >= 60:
            self.recommended_due_days = 14
        elif self.risk_score >= 40:
            self.recommended_due_days = 30
        else:
            self.recommended_due_days = 90
        
        if self.is_latest:
            RiskAssessment.objects.filter(
                facility=self.facility,
                is_latest=True
            ).exclude(pk=self.pk).update(is_latest=False)
        
        super().save(*args, **kwargs)


class TCORecord(TimeStampedModel):
    class CostType(models.TextChoices):
        PURCHASE = 'purchase', _('采购成本')
        INSTALLATION = 'installation', _('安装成本')
        MAINTENANCE = 'maintenance', _('维护成本')
        REPAIR = 'repair', _('维修成本')
        REPLACEMENT = 'replacement', _('更换成本')
        DISPOSAL = 'disposal', _('处置成本')
        ENERGY = 'energy', _('能耗成本')
        INSURANCE = 'insurance', _('保险成本')
        OTHER = 'other', _('其他成本')

    facility = models.ForeignKey(
        'facilities.Facility',
        on_delete=models.CASCADE,
        related_name='tco_records',
        verbose_name=_('设备')
    )
    
    cost_type = models.CharField(
        _('成本类型'),
        max_length=30,
        choices=CostType.choices
    )
    
    amount = models.DecimalField(
        _('金额'),
        max_digits=14,
        decimal_places=2,
        default=0
    )
    
    cost_date = models.DateField(_('发生日期'))
    description = models.TextField(_('描述'), blank=True, null=True)
    
    related_maintenance = models.ForeignKey(
        'maintenance.MaintenanceRequest',
        on_delete=models.SET_NULL,
        related_name='tco_records',
        verbose_name=_('关联维修工单'),
        blank=True,
        null=True
    )
    
    related_purchase = models.ForeignKey(
        'procurement.PurchaseOrder',
        on_delete=models.SET_NULL,
        related_name='tco_records',
        verbose_name=_('关联采购订单'),
        blank=True,
        null=True
    )
    
    vendor = models.CharField(_('供应商/服务商'), max_length=200, blank=True, null=True)
    invoice_number = models.CharField(_('发票号'), max_length=100, blank=True, null=True)
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='created_tco_records',
        verbose_name=_('录入人'),
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = _('全生命周期成本记录')
        verbose_name_plural = _('全生命周期成本记录')
        ordering = ['-cost_date']
        indexes = [
            models.Index(fields=['facility', '-cost_date']),
            models.Index(fields=['cost_type']),
            models.Index(fields=['cost_date']),
        ]

    def __str__(self):
        return f'{self.facility.asset_code} - {self.get_cost_type_display()}: ¥{self.amount}'


class DashboardSnapshot(TimeStampedModel):
    class SnapshotType(models.TextChoices):
        DAILY = 'daily', _('日报')
        WEEKLY = 'weekly', _('周报')
        MONTHLY = 'monthly', _('月报')
        QUARTERLY = 'quarterly', _('季报')
        YEARLY = 'yearly', _('年报')

    snapshot_type = models.CharField(
        _('快照类型'),
        max_length=20,
        choices=SnapshotType.choices,
        default=SnapshotType.DAILY
    )
    
    snapshot_date = models.DateField(_('快照日期'))
    
    total_facilities = models.PositiveIntegerField(_('设备总数'), default=0)
    active_facilities = models.PositiveIntegerField(_('在用设备数'), default=0)
    
    health_excellent = models.PositiveIntegerField(_('优秀设备数'), default=0)
    health_good = models.PositiveIntegerField(_('良好设备数'), default=0)
    health_fair = models.PositiveIntegerField(_('一般设备数'), default=0)
    health_poor = models.PositiveIntegerField(_('较差设备数'), default=0)
    health_critical = models.PositiveIntegerField(_('危险设备数'), default=0)
    
    average_health_score = models.DecimalField(
        _('平均健康评分'),
        max_digits=5,
        decimal_places=2,
        default=0
    )
    
    risk_critical = models.PositiveIntegerField(_('极高风险设备数'), default=0)
    risk_high = models.PositiveIntegerField(_('高风险设备数'), default=0)
    risk_medium = models.PositiveIntegerField(_('中风险设备数'), default=0)
    risk_low = models.PositiveIntegerField(_('低风险设备数'), default=0)
    
    maintenance_pending = models.PositiveIntegerField(_('待维修数'), default=0)
    maintenance_in_progress = models.PositiveIntegerField(_('维修中数'), default=0)
    maintenance_completed = models.PositiveIntegerField(_('已完成维修数'), default=0)
    
    maintenance_total_cost = models.DecimalField(
        _('维修总成本'),
        max_digits=14,
        decimal_places=2,
        default=0
    )
    
    total_tco = models.DecimalField(
        _('全生命周期总成本'),
        max_digits=14,
        decimal_places=2,
        default=0
    )
    
    budget_utilization_percentage = models.DecimalField(
        _('预算使用率(%)'),
        max_digits=5,
        decimal_places=2,
        default=0
    )
    
    sensor_data_count = models.PositiveIntegerField(_('传感器数据条数'), default=0)
    anomaly_count = models.PositiveIntegerField(_('异常数据条数'), default=0)
    
    ai_predictions_count = models.PositiveIntegerField(_('AI预测记录数'), default=0)
    predicted_failures = models.PositiveIntegerField(_('预测故障数'), default=0)
    
    snapshot_data = models.JSONField(_('快照详细数据'), blank=True, null=True)
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='dashboard_snapshots',
        verbose_name=_('创建人'),
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = _('仪表盘快照')
        verbose_name_plural = _('仪表盘快照')
        ordering = ['-snapshot_date', '-created_at']
        indexes = [
            models.Index(fields=['snapshot_type', 'snapshot_date']),
            models.Index(fields=['snapshot_date']),
        ]
        unique_together = ['snapshot_type', 'snapshot_date']

    def __str__(self):
        return f'{self.get_snapshot_type_display()} - {self.snapshot_date}'


class HealthTrend(TimeStampedModel):
    class TrendType(models.TextChoices):
        DAILY = 'daily', _('日趋势')
        WEEKLY = 'weekly', _('周趋势')
        MONTHLY = 'monthly', _('月趋势')

    facility = models.ForeignKey(
        'facilities.Facility',
        on_delete=models.CASCADE,
        related_name='health_trends',
        verbose_name=_('设备')
    )
    
    trend_type = models.CharField(
        _('趋势类型'),
        max_length=20,
        choices=TrendType.choices,
        default=TrendType.DAILY
    )
    
    trend_date = models.DateField(_('趋势日期'))
    
    avg_health_score = models.DecimalField(
        _('平均健康评分'),
        max_digits=5,
        decimal_places=2,
        default=0
    )
    
    min_health_score = models.DecimalField(
        _('最低健康评分'),
        max_digits=5,
        decimal_places=2,
        default=0
    )
    
    max_health_score = models.DecimalField(
        _('最高健康评分'),
        max_digits=5,
        decimal_places=2,
        default=0
    )
    
    avg_risk_score = models.DecimalField(
        _('平均风险评分'),
        max_digits=5,
        decimal_places=2,
        default=0
    )
    
    anomaly_count = models.PositiveIntegerField(_('异常次数'), default=0)
    maintenance_count = models.PositiveIntegerField(_('维修次数'), default=0)
    
    sensor_data_count = models.PositiveIntegerField(_('传感器数据条数'), default=0)
    
    trend_data = models.JSONField(_('趋势详细数据'), blank=True, null=True)

    class Meta:
        verbose_name = _('健康趋势记录')
        verbose_name_plural = _('健康趋势记录')
        ordering = ['facility', '-trend_date']
        indexes = [
            models.Index(fields=['facility', 'trend_type', '-trend_date']),
            models.Index(fields=['trend_date']),
        ]
        unique_together = ['facility', 'trend_type', 'trend_date']

    def __str__(self):
        return f'{self.facility.asset_code} - {self.get_trend_type_display()} - {self.trend_date}'
