from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class DisposalConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.disposal'
    verbose_name = _('报废处置')
