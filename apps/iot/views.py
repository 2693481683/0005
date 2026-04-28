from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.db.models import Avg, Max, Min, Count, Q
from django.db.models.functions import TruncHour, TruncDay, TruncWeek
from datetime import timedelta

from .models import SensorType, Sensor, SensorData, DeviceStatus, AIPrediction


@login_required
def dashboard(request):
    now = timezone.now()
    yesterday = now - timedelta(days=1)
    last_7_days = now - timedelta(days=7)
    
    total_sensors = Sensor.objects.filter(is_active=True).count()
    active_sensors = Sensor.objects.filter(
        is_active=True,
        status=Sensor.Status.ACTIVE
    ).count()
    offline_sensors = Sensor.objects.filter(
        is_active=True,
        status=Sensor.Status.OFFLINE
    ).count()
    error_sensors = Sensor.objects.filter(
        is_active=True,
        status=Sensor.Status.ERROR
    ).count()
    
    total_anomalies = SensorData.objects.filter(
        is_anomaly=True,
        timestamp__gte=last_7_days
    ).count()
    
    total_predictions = AIPrediction.objects.filter(
        predicted_time__gte=last_7_days
    ).count()
    unacknowledged_predictions = AIPrediction.objects.filter(
        is_acknowledged=False
    ).count()
    
    critical_predictions = AIPrediction.objects.filter(
        is_acknowledged=False,
        prediction_score__gte=0.8
    ).order_by('-predicted_time')[:10]
    
    high_risk_devices = DeviceStatus.objects.filter(
        is_latest=True,
        health_score__lte=50
    ).select_related('facility').order_by('health_score')[:10]
    
    recent_anomalies = SensorData.objects.filter(
        is_anomaly=True
    ).select_related('sensor').order_by('-timestamp')[:20]
    
    active_sensor_list = Sensor.objects.filter(
        is_active=True
    ).select_related('sensor_type', 'facility').order_by('-last_data_time')[:10]
    
    context = {
        'page_title': _('IoT传感器仪表盘'),
        
        'total_sensors': total_sensors,
        'active_sensors': active_sensors,
        'offline_sensors': offline_sensors,
        'error_sensors': error_sensors,
        
        'total_anomalies': total_anomalies,
        'total_predictions': total_predictions,
        'unacknowledged_predictions': unacknowledged_predictions,
        
        'critical_predictions': critical_predictions,
        'high_risk_devices': high_risk_devices,
        'recent_anomalies': recent_anomalies,
        'active_sensors': active_sensor_list,
    }
    return render(request, 'iot/dashboard.html', context)


@login_required
def sensor_type_list(request):
    sensor_types = SensorType.objects.filter(is_active=True).order_by('code')
    
    context = {
        'page_title': _('传感器类型列表'),
        'sensor_types': sensor_types,
    }
    return render(request, 'iot/sensor_type_list.html', context)


@login_required
def sensor_type_detail(request, pk):
    sensor_type = get_object_or_404(SensorType, pk=pk)
    sensors = Sensor.objects.filter(
        sensor_type=sensor_type,
        is_active=True
    ).order_by('sensor_code')
    
    context = {
        'page_title': _('传感器类型详情'),
        'sensor_type': sensor_type,
        'sensors': sensors,
    }
    return render(request, 'iot/sensor_type_detail.html', context)


@login_required
def sensor_type_create(request):
    context = {
        'page_title': _('新建传感器类型'),
    }
    return render(request, 'iot/sensor_type_form.html', context)


@login_required
def sensor_type_edit(request, pk):
    sensor_type = get_object_or_404(SensorType, pk=pk)
    
    context = {
        'page_title': _('编辑传感器类型'),
        'sensor_type': sensor_type,
    }
    return render(request, 'iot/sensor_type_form.html', context)


@login_required
def sensor_list(request):
    sensors = Sensor.objects.select_related(
        'sensor_type', 'facility'
    ).order_by('sensor_code')
    
    status_filter = request.GET.get('status')
    if status_filter:
        sensors = sensors.filter(status=status_filter)
    
    context = {
        'page_title': _('传感器列表'),
        'sensors': sensors,
    }
    return render(request, 'iot/sensor_list.html', context)


@login_required
def sensor_detail(request, pk):
    sensor = get_object_or_404(Sensor, pk=pk)
    
    now = timezone.now()
    last_24_hours = now - timedelta(hours=24)
    last_7_days = now - timedelta(days=7)
    
    recent_data = SensorData.objects.filter(
        sensor=sensor,
        timestamp__gte=last_24_hours
    ).order_by('-timestamp')[:100]
    
    anomalies = SensorData.objects.filter(
        sensor=sensor,
        is_anomaly=True,
        timestamp__gte=last_7_days
    ).order_by('-timestamp')
    
    predictions = AIPrediction.objects.filter(
        sensor=sensor
    ).order_by('-predicted_time')[:20]
    
    context = {
        'page_title': _('传感器详情'),
        'sensor': sensor,
        'recent_data': recent_data,
        'anomalies': anomalies,
        'predictions': predictions,
    }
    return render(request, 'iot/sensor_detail.html', context)


@login_required
def sensor_create(request):
    context = {
        'page_title': _('新建传感器'),
    }
    return render(request, 'iot/sensor_form.html', context)


@login_required
def sensor_edit(request, pk):
    sensor = get_object_or_404(Sensor, pk=pk)
    
    context = {
        'page_title': _('编辑传感器'),
        'sensor': sensor,
    }
    return render(request, 'iot/sensor_form.html', context)


@login_required
def sensor_data_list(request, pk):
    sensor = get_object_or_404(Sensor, pk=pk)
    
    now = timezone.now()
    date_filter = request.GET.get('date', '7d')
    
    if date_filter == '24h':
        start_time = now - timedelta(hours=24)
    elif date_filter == '7d':
        start_time = now - timedelta(days=7)
    elif date_filter == '30d':
        start_time = now - timedelta(days=30)
    else:
        start_time = now - timedelta(days=7)
    
    data_records = SensorData.objects.filter(
        sensor=sensor,
        timestamp__gte=start_time
    ).order_by('-timestamp')
    
    context = {
        'page_title': _('传感器数据'),
        'sensor': sensor,
        'data_records': data_records,
        'date_filter': date_filter,
    }
    return render(request, 'iot/sensor_data_list.html', context)


@login_required
def device_status_list(request):
    device_statuses = DeviceStatus.objects.filter(
        is_latest=True
    ).select_related(
        'facility'
    ).order_by('health_score')
    
    health_filter = request.GET.get('health')
    if health_filter:
        device_statuses = device_statuses.filter(health_status=health_filter)
    
    context = {
        'page_title': _('设备状态列表'),
        'device_statuses': device_statuses,
    }
    return render(request, 'iot/device_status_list.html', context)


@login_required
def device_status_detail(request, pk):
    device_status = get_object_or_404(DeviceStatus, pk=pk)
    
    history = DeviceStatus.objects.filter(
        facility=device_status.facility
    ).order_by('-status_time')[:30]
    
    context = {
        'page_title': _('设备状态详情'),
        'device_status': device_status,
        'history': history,
    }
    return render(request, 'iot/device_status_detail.html', context)


@login_required
def latest_device_status(request):
    device_statuses = DeviceStatus.objects.filter(
        is_latest=True
    ).select_related(
        'facility'
    ).order_by('health_score')
    
    context = {
        'page_title': _('最新设备状态'),
        'device_statuses': device_statuses,
    }
    return render(request, 'iot/device_status_list.html', context)


@login_required
def prediction_list(request):
    predictions = AIPrediction.objects.select_related(
        'facility', 'sensor'
    ).order_by('-predicted_time')
    
    type_filter = request.GET.get('type')
    if type_filter:
        predictions = predictions.filter(prediction_type=type_filter)
    
    acknowledged_filter = request.GET.get('acknowledged')
    if acknowledged_filter == 'no':
        predictions = predictions.filter(is_acknowledged=False)
    elif acknowledged_filter == 'yes':
        predictions = predictions.filter(is_acknowledged=True)
    
    context = {
        'page_title': _('AI预测列表'),
        'predictions': predictions,
    }
    return render(request, 'iot/prediction_list.html', context)


@login_required
def prediction_detail(request, pk):
    prediction = get_object_or_404(AIPrediction, pk=pk)
    
    context = {
        'page_title': _('AI预测详情'),
        'prediction': prediction,
    }
    return render(request, 'iot/prediction_detail.html', context)


@login_required
def prediction_acknowledge(request, pk):
    prediction = get_object_or_404(AIPrediction, pk=pk)
    
    if request.method == 'POST':
        prediction.acknowledge(request.user)
        messages.success(request, _('预测已确认！'))
    
    return redirect('iot:prediction_detail', pk=prediction.pk)


@login_required
def unacknowledged_predictions(request):
    predictions = AIPrediction.objects.filter(
        is_acknowledged=False
    ).select_related(
        'facility', 'sensor'
    ).order_by('-prediction_score', '-predicted_time')
    
    context = {
        'page_title': _('未确认的预测'),
        'predictions': predictions,
    }
    return render(request, 'iot/prediction_list.html', context)


@login_required
def anomaly_list(request):
    now = timezone.now()
    last_7_days = now - timedelta(days=7)
    
    anomalies = SensorData.objects.filter(
        is_anomaly=True,
        timestamp__gte=last_7_days
    ).select_related(
        'sensor', 'sensor__sensor_type', 'sensor__facility'
    ).order_by('-timestamp')
    
    level_filter = request.GET.get('level')
    if level_filter:
        anomalies = anomalies.filter(anomaly_level=level_filter)
    
    context = {
        'page_title': _('异常数据列表'),
        'anomalies': anomalies,
    }
    return render(request, 'iot/anomaly_list.html', context)


@login_required
def recent_anomalies(request):
    now = timezone.now()
    last_24_hours = now - timedelta(hours=24)
    
    anomalies = SensorData.objects.filter(
        is_anomaly=True,
        timestamp__gte=last_24_hours
    ).select_related(
        'sensor', 'sensor__sensor_type', 'sensor__facility'
    ).order_by('-timestamp')
    
    context = {
        'page_title': _('最近24小时异常'),
        'anomalies': anomalies,
    }
    return render(request, 'iot/anomaly_list.html', context)


def predict_failure_from_sensor_data(sensor, recent_data):
    if not recent_data:
        return None
    
    values = [d.data_value for d in recent_data]
    if not values:
        return None
    
    avg_value = sum(values) / len(values)
    max_value = max(values)
    min_value = min(values)
    value_range = max_value - min_value
    
    anomaly_count = recent_data.filter(is_anomaly=True).count()
    
    risk_score = 0.0
    
    if anomaly_count > 0:
        risk_score += anomaly_count * 0.2
    
    min_th = sensor.get_effective_min_threshold()
    max_th = sensor.get_effective_max_threshold()
    
    if max_th and max_value > max_th:
        risk_score += 0.3
    if min_th and min_value < min_th:
        risk_score += 0.3
    
    if value_range > 0:
        if max_th:
            deviation = abs(avg_value - max_th) / max_th if max_th else 0
            risk_score += min(deviation * 0.5, 0.5)
    
    risk_score = min(risk_score, 1.0)
    
    prediction_label = _('正常')
    if risk_score >= 0.8:
        prediction_label = _('高风险，建议立即检查')
    elif risk_score >= 0.5:
        prediction_label = _('中风险，建议近期维护')
    elif risk_score >= 0.3:
        prediction_label = _('低风险，建议关注')
    
    predicted_days = None
    if risk_score >= 0.8:
        predicted_days = 3
    elif risk_score >= 0.5:
        predicted_days = 14
    elif risk_score >= 0.3:
        predicted_days = 30
    
    return {
        'prediction_score': risk_score,
        'prediction_label': prediction_label,
        'predicted_days': predicted_days,
        'confidence': 0.7 + risk_score * 0.2,
        'factors': {
            'anomaly_count': anomaly_count,
            'avg_value': round(avg_value, 2),
            'max_value': round(max_value, 2),
            'min_value': round(min_value, 2),
            'value_range': round(value_range, 2),
        }
    }


def auto_create_maintenance_from_prediction(prediction):
    from apps.maintenance.models import MaintenanceRequest, MaintenanceCategory
    
    if not prediction.facility:
        return None
    
    if prediction.prediction_score < 0.5:
        return None
    
    category = MaintenanceCategory.objects.filter(is_active=True).first()
    
    description = _("""
AI预测自动生成维修工单：
- 预测类型: {prediction_type}
- 预测分数: {score:.2%}
- 预测标签: {label}
- 置信度: {confidence:.2%}
    """).format(
        prediction_type=prediction.get_prediction_type_display(),
        score=prediction.prediction_score,
        label=prediction.prediction_label,
        confidence=prediction.confidence or 0
    )
    
    maintenance_request = MaintenanceRequest.objects.create(
        reporter=None,
        facility=prediction.facility,
        category=category,
        title=_('AI预测：{}').format(prediction.prediction_label),
        description=description,
        is_auto_generated=True,
        auto_generation_source='ai_prediction',
    )
    
    prediction.created_maintenance_request = maintenance_request
    prediction.auto_action_taken = True
    prediction.auto_action = 'create_maintenance'
    prediction.save()
    
    return maintenance_request
