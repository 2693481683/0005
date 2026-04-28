from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.core.models import TimeStampedModel, StatusMixin, FacilityCategory
from apps.users.models import Area


class Facility(TimeStampedModel):
    class Condition(models.TextChoices):
        EXCELLENT = 'excellent', _('优秀')
        GOOD = 'good', _('良好')
        FAIR = 'fair', _('一般')
        POOR = 'poor', _('较差')
        BROKEN = 'broken', _('故障')

    class UsageStatus(models.TextChoices):
        IN_USE = 'in_use', _('使用中')
        IDLE = 'idle', _('闲置')
        MAINTENANCE = 'maintenance', _('维修中')
        BORROWED = 'borrowed', _('已借出')
        SCRAPPED = 'scrapped', _('已报废')

    asset_code = models.CharField(_('资产编号'), max_length=50, unique=True)
    name = models.CharField(_('设施名称'), max_length=200)
    category = models.ForeignKey(
        FacilityCategory,
        on_delete=models.PROTECT,
        related_name='facilities',
        verbose_name=_('设施分类')
    )
    specification = models.CharField(_('规格型号'), max_length=200, blank=True, null=True)
    brand = models.CharField(_('品牌'), max_length=100, blank=True, null=True)
    model = models.CharField(_('型号'), max_length=100, blank=True, null=True)
    serial_number = models.CharField(_('序列号'), max_length=100, blank=True, null=True)
    
    purchase_date = models.DateField(_('采购日期'), blank=True, null=True)
    purchase_price = models.DecimalField(_('采购价格'), max_digits=12, decimal_places=2, blank=True, null=True)
    supplier = models.ForeignKey(
        'core.Supplier',
        on_delete=models.SET_NULL,
        related_name='facilities',
        verbose_name=_('供应商'),
        blank=True,
        null=True
    )
    
    area = models.ForeignKey(
        Area,
        on_delete=models.SET_NULL,
        related_name='facilities',
        verbose_name=_('所属区域'),
        blank=True,
        null=True
    )
    location = models.CharField(_('具体位置'), max_length=200, blank=True, null=True)
    responsible_person = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='responsible_facilities',
        verbose_name=_('责任人'),
        blank=True,
        null=True
    )
    
    condition = models.CharField(
        _('设备状况'),
        max_length=20,
        choices=Condition.choices,
        default=Condition.GOOD
    )
    usage_status = models.CharField(
        _('使用状态'),
        max_length=20,
        choices=UsageStatus.choices,
        default=UsageStatus.IDLE
    )
    
    expected_lifespan_years = models.PositiveIntegerField(_('预期使用年限'), default=5)
    last_maintenance_date = models.DateField(_('最后维护日期'), blank=True, null=True)
    maintenance_count = models.PositiveIntegerField(_('维修次数'), default=0)
    repair_count = models.PositiveIntegerField(_('返修次数'), default=0)
    
    description = models.TextField(_('设施描述'), blank=True, null=True)
    image = models.ImageField(_('设施图片'), upload_to='facilities/', blank=True, null=True)
    qr_code = models.ImageField(_('二维码'), upload_to='qrcodes/', blank=True, null=True)
    
    is_active = models.BooleanField(_('是否启用'), default=True)
    is_scrapped = models.BooleanField(_('是否已报废'), default=False)
    
    class Meta:
        verbose_name = _('设施档案')
        verbose_name_plural = _('设施档案')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.asset_code} - {self.name}'

    @property
    def service_years(self):
        if self.purchase_date:
            from django.utils import timezone
            today = timezone.now().date()
            return (today - self.purchase_date).days / 365.25
        return 0

    @property
    def is_near_end_of_life(self):
        return self.service_years >= self.expected_lifespan_years * 0.8

    @property
    def next_inspection_date(self):
        if self.last_maintenance_date and self.category:
            from datetime import timedelta
            return self.last_maintenance_date + timedelta(days=self.category.inspection_cycle_days)
        return None


class FacilityAttachment(TimeStampedModel):
    facility = models.ForeignKey(
        Facility,
        on_delete=models.CASCADE,
        related_name='attachments',
        verbose_name=_('关联设施')
    )
    name = models.CharField(_('附件名称'), max_length=200)
    file = models.FileField(_('附件文件'), upload_to='facility_attachments/')
    description = models.TextField(_('附件描述'), blank=True, null=True)

    class Meta:
        verbose_name = _('设施附件')
        verbose_name_plural = _('设施附件')
        ordering = ['-created_at']

    def __str__(self):
        return self.name
