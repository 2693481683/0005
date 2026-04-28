from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class InventoryCheckConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.inventory_check'
    verbose_name = _('盘点统计')
