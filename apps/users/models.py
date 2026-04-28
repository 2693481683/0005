from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class Department(models.Model):
    name = models.CharField(_('部门名称'), max_length=100)
    code = models.CharField(_('部门代码'), max_length=50, unique=True)
    description = models.TextField(_('描述'), blank=True, null=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='children',
        verbose_name=_('上级部门')
    )
    is_active = models.BooleanField(_('是否启用'), default=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('部门')
        verbose_name_plural = _('部门')
        ordering = ['code']

    def __str__(self):
        return self.name


class Area(models.Model):
    name = models.CharField(_('区域名称'), max_length=100)
    code = models.CharField(_('区域代码'), max_length=50, unique=True)
    description = models.TextField(_('描述'), blank=True, null=True)
    manager = models.ForeignKey(
        'User',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='managed_areas',
        verbose_name=_('区域负责人')
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='children',
        verbose_name=_('上级区域')
    )
    is_active = models.BooleanField(_('是否启用'), default=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('区域')
        verbose_name_plural = _('区域')
        ordering = ['code']

    def __str__(self):
        return self.name


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'admin', _('系统管理员')
        DEPARTMENT_HEAD = 'dept_head', _('部门负责人')
        AREA_MANAGER = 'area_manager', _('区域负责人')
        STAFF = 'staff', _('普通员工')
        MAINTENANCE = 'maintenance', _('维修人员')
        WAREHOUSE = 'warehouse', _('仓库管理员')
        FINANCE = 'finance', _('财务人员')

    role = models.CharField(
        _('角色'),
        max_length=20,
        choices=Role.choices,
        default=Role.STAFF
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='users',
        verbose_name=_('所属部门')
    )
    phone = models.CharField(_('联系电话'), max_length=20, blank=True, null=True)
    avatar = models.ImageField(_('头像'), upload_to='avatars/', blank=True, null=True)
    is_staff = models.BooleanField(_('员工状态'), default=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('用户')
        verbose_name_plural = _('用户')

    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.get_role_display()})'

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    @property
    def is_department_head(self):
        return self.role == self.Role.DEPARTMENT_HEAD

    @property
    def is_area_manager(self):
        return self.role == self.Role.AREA_MANAGER

    @property
    def is_maintenance(self):
        return self.role == self.Role.MAINTENANCE

    @property
    def is_warehouse(self):
        return self.role == self.Role.WAREHOUSE

    @property
    def is_finance(self):
        return self.role == self.Role.FINANCE
