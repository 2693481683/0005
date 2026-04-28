from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.utils import timezone

from apps.core.models import TimeStampedModel


class SensorType(models.Model):
    class DataType(models.TextChoices):
        VIBRATION = 'vibration', _('振动')
        TEMPERATURE = 'temperature', _('温度')
        HUMIDITY = 'humidity', _('湿度')
        PRESSURE = 'pressure', _('压力')
        ELECTRICITY = 'electricity', _('电力')
        NOISE = 'noise', _('噪音')
        MOTION = 'motion', _('运动')
        OTHER = 'other', _('其他')

    name = models.CharField(_('传感器类型名称'), max_length=100)
    code = models.CharField(_('类型代码'), max_length=50, unique=True)
    data_type = models.CharField(
        _('数据类型'),
        max_length=30,
        choices=DataType.choices,
        default=DataType.OTHER
    )
    unit = models.CharField(_('数据单位'), max_length=20, blank=True, null=True)
    
    min_threshold = models.FloatField(_('最小值阈值'), blank=True, null=True)
    max_threshold = models.FloatField(_('最大值阈值'), blank=True, null=True)
    warning_min_threshold = models.FloatField(_('预警最小值阈值'), blank=True, null=True)
    warning_max_threshold = models.FloatField(_('预警最大值阈值'), blank=True, null=True)
    
    description = models.TextField(_('描述'), blank=True, null=True)
    is_active = models.BooleanField(_('是否启用'), default=True)
    
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('传感器类型')
        verbose_name_plural = _('传感器类型')
        ordering = ['code']

    def __str__(self):
        return self.name


class Sensor(TimeStampedModel):
    class Status(models.TextChoices):
        ACTIVE = 'active', _('正常运行')
        INACTIVE = 'inactive', _('停用')
        MAINTENANCE = 'maintenance', _('维护中')
        ERROR = 'error', _('故障')
        OFFLINE = 'offline', _('离线')

    sensor_code = models.CharField(_('传感器编号'), max_length=50, unique=True)
    name = models.CharField(_('传感器名称'), max_length=200)
    
    sensor_type = models.ForeignKey(
        SensorType,
        on_delete=models.PROTECT,
        related_name='sensors',
        verbose_name=_('传感器类型')
    )
    
    facility = models.ForeignKey(
        'facilities.Facility',
        on_delete=models.SET_NULL,
        related_name='sensors',
        verbose_name=_('关联设备'),
        blank=True,
        null=True,
        help_text=_('安装该传感器的设施')
    )
    
    status = models.CharField(
        _('状态'),
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE
    )
    
    location_description = models.CharField(_('安装位置描述'), max_length=200, blank=True, null=True)
    
    mac_address = models.CharField(_('MAC地址'), max_length=20, blank=True, null=True)
    ip_address = models.CharField(_('IP地址'), max_length=50, blank=True, null=True)
    
    manufacturer = models.CharField(_('制造商'), max_length=100, blank=True, null=True)
    model = models.CharField(_('型号'), max_length=100, blank=True, null=True)
    serial_number = models.CharField(_('序列号'), max_length=100, blank=True, null=True)
    
    installation_date = models.DateField(_('安装日期'), blank=True, null=True)
    last_calibration_date = models.DateField(_('最后校准日期'), blank=True, null=True)
    calibration_interval_days = models.PositiveIntegerField(_('校准间隔(天)'), default=365)
    
    sampling_interval_seconds = models.PositiveIntegerField(_('采样间隔(秒)'), default=60)
    
    min_threshold = models.FloatField(_('自定义最小值阈值'), blank=True, null=True, help_text=_('为空时使用传感器类型默认值'))
    max_threshold = models.FloatField(_('自定义最大值阈值'), blank=True, null=True, help_text=_('为空时使用传感器类型默认值'))
    warning_min_threshold = models.FloatField(_('自定义预警最小值阈值'), blank=True, null=True)
    warning_max_threshold = models.FloatField(_('自定义预警最大值阈值'), blank=True, null=True)
    
    last_data_time = models.DateTimeField(_('最后数据接收时间'), blank=True, null=True)
    last_data_value = models.FloatField(_('最后数据值'), blank=True, null=True)
    
    is_alert_enabled = models.BooleanField(_('是否启用异常告警'), default=True)
    alert_cooldown_minutes = models.PositiveIntegerField(_('告警冷却时间(分钟)'), default=30)
    last_alert_time = models.DateTimeField(_('最后告警时间'), blank=True, null=True)
    
    description = models.TextField(_('描述'), blank=True, null=True)
    is_active = models.BooleanField(_('是否启用'), default=True)

    class Meta:
        verbose_name = _('传感器')
        verbose_name_plural = _('传感器')
        ordering = ['sensor_code']
        indexes = [
            models.Index(fields=['sensor_code']),
            models.Index(fields=['facility']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f'{self.sensor_code} - {self.name}'

    def get_effective_min_threshold(self):
        return self.min_threshold if self.min_threshold is not None else self.sensor_type.min_threshold

    def get_effective_max_threshold(self):
        return self.max_threshold if self.max_threshold is not None else self.sensor_type.max_threshold

    def get_effective_warning_min_threshold(self):
        return self.warning_min_threshold if self.warning_min_threshold is not None else self.sensor_type.warning_min_threshold

    def get_effective_warning_max_threshold(self):
        return self.warning_max_threshold if self.warning_max_threshold is not None else self.sensor_type.warning_max_threshold

    def check_value_anomaly(self, value):
        min_th = self.get_effective_min_threshold()
        max_th = self.get_effective_max_threshold()
        warning_min_th = self.get_effective_warning_min_threshold()
        warning_max_th = self.get_effective_warning_max_threshold()
        
        is_anomaly = False
        anomaly_level = 'normal'
        anomaly_message = ''
        
        if max_th is not None and value > max_th:
            is_anomaly = True
            anomaly_level = 'critical'
            anomaly_message = _('数值超过最大阈值')
        elif min_th is not None and value < min_th:
            is_anomaly = True
            anomaly_level = 'critical'
            anomaly_message = _('数值低于最小阈值')
        elif warning_max_th is not None and value > warning_max_th:
            is_anomaly = True
            anomaly_level = 'warning'
            anomaly_message = _('数值接近最大阈值')
        elif warning_min_th is not None and value < warning_min_th:
            is_anomaly = True
            anomaly_level = 'warning'
            anomaly_message = _('数值接近最小阈值')
        
        return {
            'is_anomaly': is_anomaly,
            'anomaly_level': anomaly_level,
            'anomaly_message': anomaly_message
        }


class SensorData(models.Model):
    sensor = models.ForeignKey(
        Sensor,
        on_delete=models.CASCADE,
        related_name='data_records',
        verbose_name=_('传感器')
    )
    
    data_value = models.FloatField(_('数据值'))
    
    timestamp = models.DateTimeField(_('数据时间'), db_index=True)
    received_at = models.DateTimeField(_('接收时间'), auto_now_add=True)
    
    is_anomaly = models.BooleanField(_('是否异常'), default=False)
    anomaly_level = models.CharField(
        _('异常级别'),
        max_length=20,
        default='normal'
    )
    anomaly_message = models.TextField(_('异常描述'), blank=True, null=True)
    
    raw_data = models.JSONField(_('原始数据'), blank=True, null=True, help_text=_('存储传感器原始JSON数据'))

    class Meta:
        verbose_name = _('传感器数据')
        verbose_name_plural = _('传感器数据')
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['sensor', '-timestamp']),
            models.Index(fields=['-timestamp']),
            models.Index(fields=['is_anomaly']),
        ]

    def __str__(self):
        return f'{self.sensor.sensor_code} - {self.data_value} @ {self.timestamp}'


class DeviceStatus(TimeStampedModel):
    class HealthStatus(models.TextChoices):
        EXCELLENT = 'excellent', _('优秀')
        GOOD = 'good', _('良好')
        FAIR = 'fair', _('一般')
        POOR = 'poor', _('较差')
        CRITICAL = 'critical', _('严重')

    facility = models.ForeignKey(
        'facilities.Facility',
        on_delete=models.CASCADE,
        related_name='status_records',
        verbose_name=_('设备')
    )
    
    health_score = models.DecimalField(
        _('健康评分'),
        max_digits=5,
        decimal_places=2,
        default=100.00,
        help_text=_('0-100分，越高越好')
    )
    
    health_status = models.CharField(
        _('健康状态'),
        max_length=20,
        choices=HealthStatus.choices,
        default=HealthStatus.EXCELLENT
    )
    
    vibration_level = models.FloatField(_('振动水平'), blank=True, null=True)
    temperature = models.FloatField(_('温度'), blank=True, null=True)
    humidity = models.FloatField(_('湿度'), blank=True, null=True)
    power_consumption = models.FloatField(_('功耗'), blank=True, null=True)
    noise_level = models.FloatField(_('噪音水平'), blank=True, null=True)
    
    vibration_anomaly = models.BooleanField(_('振动异常'), default=False)
    temperature_anomaly = models.BooleanField(_('温度异常'), default=False)
    humidity_anomaly = models.BooleanField(_('湿度异常'), default=False)
    power_anomaly = models.BooleanField(_('功耗异常'), default=False)
    noise_anomaly = models.BooleanField(_('噪音异常'), default=False)
    
    runtime_hours = models.DecimalField(
        _('运行时长(小时)'),
        max_digits=12,
        decimal_places=2,
        default=0
    )
    
    last_maintenance_days = models.PositiveIntegerField(_('距上次维护天数'), default=0)
    expected_remaining_life_days = models.PositiveIntegerField(_('预期剩余寿命(天)'), blank=True, null=True)
    
    risk_level = models.CharField(
        _('风险等级'),
        max_length=20,
        default='low'
    )
    
    predicted_failure_days = models.PositiveIntegerField(_('预测故障天数'), blank=True, null=True)
    predicted_failure_probability = models.FloatField(_('预测故障概率'), blank=True, null=True)
    
    factors = models.JSONField(_('影响因素详情'), blank=True, null=True)
    
    status_time = models.DateTimeField(_('状态时间'), default=timezone.now)
    is_latest = models.BooleanField(_('是否为最新状态'), default=True)

    class Meta:
        verbose_name = _('设备状态记录')
        verbose_name_plural = _('设备状态记录')
        ordering = ['-status_time']
        indexes = [
            models.Index(fields=['facility', '-status_time']),
            models.Index(fields=['is_latest']),
            models.Index(fields=['health_status']),
        ]

    def __str__(self):
        return f'{self.facility.asset_code} - {self.health_score}分 @ {self.status_time}'

    def save(self, *args, **kwargs):
        if self.is_latest:
            DeviceStatus.objects.filter(
                facility=self.facility,
                is_latest=True
            ).exclude(pk=self.pk).update(is_latest=False)
        super().save(*args, **kwargs)


class AIPrediction(TimeStampedModel):
    class PredictionType(models.TextChoices):
        FAILURE = 'failure', _('故障预测')
        MAINTENANCE = 'maintenance', _('维护需求预测')
        LIFETIME = 'lifetime', _('剩余寿命预测')
        ANOMALY = 'anomaly', _('异常检测')
        RISK = 'risk', _('风险评估')

    class ModelType(models.TextChoices):
        RULE_BASED = 'rule_based', _('规则引擎')
        STATISTICAL = 'statistical', _('统计模型')
        MACHINE_LEARNING = 'ml', _('机器学习')
        DEEP_LEARNING = 'dl', _('深度学习')
        HYBRID = 'hybrid', _('混合模型')

    prediction_type = models.CharField(
        _('预测类型'),
        max_length=20,
        choices=PredictionType.choices
    )
    
    model_type = models.CharField(
        _('模型类型'),
        max_length=20,
        choices=ModelType.choices,
        default=ModelType.RULE_BASED
    )
    
    model_version = models.CharField(_('模型版本'), max_length=50, blank=True, null=True)
    
    facility = models.ForeignKey(
        'facilities.Facility',
        on_delete=models.CASCADE,
        related_name='predictions',
        verbose_name=_('设备'),
        blank=True,
        null=True
    )
    
    sensor = models.ForeignKey(
        Sensor,
        on_delete=models.SET_NULL,
        related_name='predictions',
        verbose_name=_('关联传感器'),
        blank=True,
        null=True
    )
    
    prediction_score = models.FloatField(_('预测分数'), help_text=_('0-1之间的概率值'))
    prediction_label = models.CharField(_('预测标签'), max_length=100)
    prediction_value = models.FloatField(_('预测数值'), blank=True, null=True)
    
    confidence = models.FloatField(_('置信度'), blank=True, null=True, help_text=_('0-1之间'))
    
    predicted_time = models.DateTimeField(_('预测时间'), default=timezone.now)
    predicted_event_time = models.DateTimeField(_('预测事件发生时间'), blank=True, null=True)
    
    is_acknowledged = models.BooleanField(_('是否已确认'), default=False)
    acknowledged_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='acknowledged_predictions',
        verbose_name=_('确认人'),
        blank=True,
        null=True
    )
    acknowledged_at = models.DateTimeField(_('确认时间'), blank=True, null=True)
    
    auto_action_taken = models.BooleanField(_('是否已执行自动操作'), default=False)
    auto_action = models.CharField(_('执行的自动操作'), max_length=100, blank=True, null=True)
    
    created_maintenance_request = models.ForeignKey(
        'maintenance.MaintenanceRequest',
        on_delete=models.SET_NULL,
        related_name='predictions',
        verbose_name=_('创建的维修工单'),
        blank=True,
        null=True
    )
    
    features_used = models.JSONField(_('使用的特征'), blank=True, null=True)
    explanation = models.TextField(_('预测解释'), blank=True, null=True)
    
    is_false_positive = models.BooleanField(_('是否为误报'), default=False)
    false_positive_reason = models.TextField(_('误报原因'), blank=True, null=True)

    class Meta:
        verbose_name = _('AI预测记录')
        verbose_name_plural = _('AI预测记录')
        ordering = ['-predicted_time']
        indexes = [
            models.Index(fields=['facility', '-predicted_time']),
            models.Index(fields=['prediction_type']),
            models.Index(fields=['is_acknowledged']),
        ]

    def __str__(self):
        return f'{self.get_prediction_type_display()} - {self.prediction_label} ({self.prediction_score:.2f})'

    def acknowledge(self, user):
        from django.utils import timezone
        self.is_acknowledged = True
        self.acknowledged_by = user
        self.acknowledged_at = timezone.now()
        self.save()
