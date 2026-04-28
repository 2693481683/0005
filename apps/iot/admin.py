from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import SensorType, Sensor, SensorData, DeviceStatus, AIPrediction


class SensorDataInline(admin.TabularInline):
    model = SensorData
    extra = 0
    readonly_fields = ['timestamp', 'data_value', 'is_anomaly', 'anomaly_level']
    can_delete = False
    max_num = 50


class AIPredictionInline(admin.TabularInline):
    model = AIPrediction
    extra = 0
    readonly_fields = [
        'prediction_type', 'model_type', 'prediction_score',
        'prediction_label', 'predicted_time', 'is_acknowledged'
    ]
    can_delete = False
    max_num = 20


class DeviceStatusInline(admin.TabularInline):
    model = DeviceStatus
    extra = 0
    readonly_fields = [
        'health_score', 'health_status', 'risk_level',
        'predicted_failure_days', 'predicted_failure_probability',
        'status_time'
    ]
    can_delete = False
    max_num = 10


@admin.register(SensorType)
class SensorTypeAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'code', 'data_type', 'unit',
        'min_threshold', 'max_threshold',
        'warning_min_threshold', 'warning_max_threshold',
        'is_active', 'created_at'
    ]
    list_filter = ['data_type', 'is_active', 'created_at']
    search_fields = ['name', 'code', 'description']
    ordering = ['code']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    fieldsets = (
        (_('基本信息'), {
            'fields': ('name', 'code', 'data_type', 'unit')
        }),
        (_('阈值设置'), {
            'fields': (
                'min_threshold', 'max_threshold',
                'warning_min_threshold', 'warning_max_threshold'
            )
        }),
        (_('其他信息'), {
            'fields': ('description', 'is_active')
        }),
    )


@admin.register(Sensor)
class SensorAdmin(admin.ModelAdmin):
    list_display = [
        'sensor_code', 'name', 'sensor_type', 'facility',
        'status', 'last_data_time', 'last_data_value',
        'is_alert_enabled', 'is_active'
    ]
    list_filter = [
        'sensor_type', 'status', 'is_active',
        'is_alert_enabled', 'created_at'
    ]
    search_fields = [
        'sensor_code', 'name', 'mac_address', 'ip_address',
        'facility__asset_code', 'facility__name'
    ]
    readonly_fields = ['last_data_time', 'last_data_value', 'last_alert_time']
    ordering = ['sensor_code']
    inlines = [SensorDataInline, AIPredictionInline]
    raw_id_fields = ['sensor_type', 'facility']
    date_hierarchy = 'created_at'
    fieldsets = (
        (_('基本信息'), {
            'fields': ('sensor_code', 'name', 'sensor_type', 'facility')
        }),
        (_('状态信息'), {
            'fields': ('status', 'is_active', 'location_description')
        }),
        (_('网络信息'), {
            'fields': ('mac_address', 'ip_address')
        }),
        (_('设备信息'), {
            'fields': ('manufacturer', 'model', 'serial_number')
        }),
        (_('安装校准'), {
            'fields': (
                'installation_date', 'last_calibration_date',
                'calibration_interval_days'
            )
        }),
        (_('采样设置'), {
            'fields': ('sampling_interval_seconds',)
        }),
        (_('自定义阈值'), {
            'fields': (
                'min_threshold', 'max_threshold',
                'warning_min_threshold', 'warning_max_threshold'
            ),
            'description': _('为空时使用传感器类型的默认阈值')
        }),
        (_('告警设置'), {
            'fields': ('is_alert_enabled', 'alert_cooldown_minutes')
        }),
        (_('最后状态'), {
            'fields': ('last_data_time', 'last_data_value', 'last_alert_time'),
            'classes': ('collapse',)
        }),
        (_('描述'), {
            'fields': ('description',)
        }),
    )


@admin.register(SensorData)
class SensorDataAdmin(admin.ModelAdmin):
    list_display = [
        'sensor', 'data_value', 'timestamp',
        'is_anomaly', 'anomaly_level', 'received_at'
    ]
    list_filter = [
        'sensor__sensor_type', 'is_anomaly', 'anomaly_level',
        'timestamp', 'received_at'
    ]
    search_fields = [
        'sensor__sensor_code', 'sensor__name',
        'anomaly_message'
    ]
    readonly_fields = ['sensor', 'data_value', 'timestamp', 'received_at']
    ordering = ['-timestamp']
    raw_id_fields = ['sensor']
    date_hierarchy = 'timestamp'
    fieldsets = (
        (_('基本信息'), {
            'fields': ('sensor', 'data_value', 'timestamp', 'received_at')
        }),
        (_('异常信息'), {
            'fields': ('is_anomaly', 'anomaly_level', 'anomaly_message')
        }),
        (_('原始数据'), {
            'fields': ('raw_data',),
            'classes': ('collapse',)
        }),
    )


@admin.register(DeviceStatus)
class DeviceStatusAdmin(admin.ModelAdmin):
    list_display = [
        'facility', 'health_score', 'health_status',
        'vibration_level', 'temperature', 'power_consumption',
        'risk_level', 'predicted_failure_days',
        'predicted_failure_probability', 'status_time', 'is_latest'
    ]
    list_filter = [
        'health_status', 'risk_level', 'is_latest',
        'vibration_anomaly', 'temperature_anomaly',
        'power_anomaly', 'status_time'
    ]
    search_fields = [
        'facility__asset_code', 'facility__name'
    ]
    readonly_fields = [
        'health_score', 'health_status', 'risk_level',
        'predicted_failure_days', 'predicted_failure_probability',
        'is_latest'
    ]
    ordering = ['-status_time']
    raw_id_fields = ['facility']
    date_hierarchy = 'status_time'
    fieldsets = (
        (_('基本信息'), {
            'fields': ('facility', 'status_time', 'is_latest')
        }),
        (_('健康评分'), {
            'fields': ('health_score', 'health_status', 'risk_level')
        }),
        (_('传感器数据'), {
            'fields': (
                'vibration_level', 'vibration_anomaly',
                'temperature', 'temperature_anomaly',
                'humidity', 'humidity_anomaly',
                'power_consumption', 'power_anomaly',
                'noise_level', 'noise_anomaly'
            )
        }),
        (_('运行统计'), {
            'fields': ('runtime_hours', 'last_maintenance_days', 'expected_remaining_life_days')
        }),
        (_('预测信息'), {
            'fields': ('predicted_failure_days', 'predicted_failure_probability')
        }),
        (_('详细数据'), {
            'fields': ('factors',),
            'classes': ('collapse',)
        }),
    )


@admin.register(AIPrediction)
class AIPredictionAdmin(admin.ModelAdmin):
    list_display = [
        'prediction_type', 'model_type', 'facility', 'sensor',
        'prediction_label', 'prediction_score', 'confidence',
        'is_acknowledged', 'auto_action_taken', 'predicted_time'
    ]
    list_filter = [
        'prediction_type', 'model_type', 'is_acknowledged',
        'auto_action_taken', 'is_false_positive', 'predicted_time'
    ]
    search_fields = [
        'facility__asset_code', 'facility__name',
        'sensor__sensor_code', 'prediction_label', 'explanation'
    ]
    readonly_fields = [
        'prediction_score', 'prediction_label', 'confidence',
        'predicted_time', 'features_used', 'explanation'
    ]
    ordering = ['-predicted_time']
    raw_id_fields = ['facility', 'sensor', 'created_maintenance_request', 'acknowledged_by']
    date_hierarchy = 'predicted_time'
    fieldsets = (
        (_('基本信息'), {
            'fields': ('prediction_type', 'model_type', 'model_version', 'predicted_time')
        }),
        (_('关联对象'), {
            'fields': ('facility', 'sensor')
        }),
        (_('预测结果'), {
            'fields': (
                'prediction_label', 'prediction_score',
                'prediction_value', 'confidence', 'predicted_event_time'
            )
        }),
        (_('解释说明'), {
            'fields': ('features_used', 'explanation'),
            'classes': ('collapse',)
        }),
        (_('确认信息'), {
            'fields': ('is_acknowledged', 'acknowledged_by', 'acknowledged_at')
        }),
        (_('自动操作'), {
            'fields': ('auto_action_taken', 'auto_action', 'created_maintenance_request')
        }),
        (_('误报标记'), {
            'fields': ('is_false_positive', 'false_positive_reason')
        }),
    )
