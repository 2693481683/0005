import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campus_management.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.users.models import Department, Area
from apps.core.models import FacilityCategory, Supplier, ApprovalStep
from apps.notifications.models import NotificationType


def create_initial_data():
    print("Creating initial data...")
    
    User = get_user_model()
    
    print("Creating admin user...")
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@example.com',
            'first_name': '系统',
            'last_name': '管理员',
            'role': User.Role.ADMIN,
            'is_staff': True,
            'is_superuser': True,
        }
    )
    if created:
        admin_user.set_password('admin123')
        admin_user.save()
        print(f"Admin user created: admin / admin123")
    else:
        print(f"Admin user already exists")
    
    print("Creating departments...")
    departments = [
        ('ADMIN', '行政办公室', None),
        ('IT', '信息技术部', None),
        ('FACILITY', '设施管理部', None),
        ('FINANCE', '财务部', None),
        ('EDUCATION', '教务处', None),
        ('STUDENT', '学生处', None),
    ]
    
    dept_map = {}
    for code, name, parent_code in departments:
        parent = dept_map.get(parent_code) if parent_code else None
        dept, created = Department.objects.get_or_create(
            code=code,
            defaults={
                'name': name,
                'parent': parent,
                'description': f'{name}部门',
            }
        )
        dept_map[code] = dept
        if created:
            print(f"Department created: {name}")
        else:
            print(f"Department already exists: {name}")
    
    print("Creating areas...")
    areas = [
        ('MAIN', '主校区', None),
        ('EAST', '东校区', None),
        ('WEST', '西校区', None),
        ('NORTH', '北校区', None),
    ]
    
    area_map = {}
    for code, name, parent_code in areas:
        parent = area_map.get(parent_code) if parent_code else None
        area, created = Area.objects.get_or_create(
            code=code,
            defaults={
                'name': name,
                'parent': parent,
                'description': f'{name}区域',
            }
        )
        area_map[code] = area
        if created:
            print(f"Area created: {name}")
        else:
            print(f"Area already exists: {name}")
    
    print("Creating facility categories...")
    categories = [
        ('COMPUTER', '计算机设备', None, 30, 90, 5),
        ('NETWORK', '网络设备', None, 30, 90, 5),
        ('PRINTER', '打印设备', None, 30, 90, 3),
        ('PROJECTOR', '投影设备', None, 30, 180, 5),
        ('AIRCON', '空调设备', None, 90, 180, 10),
        ('FURNITURE', '办公家具', None, 180, 365, 15),
        ('SECURITY', '安防设备', None, 30, 90, 5),
        ('ELECTRICAL', '电力设备', None, 30, 180, 10),
        ('OTHER', '其他设备', None, 90, 365, 5),
    ]
    
    cat_map = {}
    for code, name, parent_code, inspection_days, maintenance_days, lifespan in categories:
        parent = cat_map.get(parent_code) if parent_code else None
        category, created = FacilityCategory.objects.get_or_create(
            code=code,
            defaults={
                'name': name,
                'parent': parent,
                'description': f'{name}分类',
                'inspection_cycle_days': inspection_days,
                'maintenance_cycle_days': maintenance_days,
                'expected_lifespan_years': lifespan,
            }
        )
        cat_map[code] = category
        if created:
            print(f"Category created: {name}")
        else:
            print(f"Category already exists: {name}")
    
    print("Creating suppliers...")
    suppliers = [
        ('SUP001', '联想科技有限公司', '张经理', '13800138001', '北京市海淀区联想大厦'),
        ('SUP002', '惠普中国有限公司', '李经理', '13800138002', '上海市浦东新区惠普大厦'),
        ('SUP003', '戴尔中国有限公司', '王经理', '13800138003', '广州市天河区戴尔大厦'),
        ('SUP004', '华为技术有限公司', '赵经理', '13800138004', '深圳市龙岗区华为基地'),
        ('SUP005', '格力电器股份有限公司', '钱经理', '13800138005', '珠海市香洲区格力总部'),
    ]
    
    for code, name, contact, phone, address in suppliers:
        supplier, created = Supplier.objects.get_or_create(
            code=code,
            defaults={
                'name': name,
                'contact_person': contact,
                'phone': phone,
                'address': address,
                'description': f'{name}供应商',
            }
        )
        if created:
            print(f"Supplier created: {name}")
        else:
            print(f"Supplier already exists: {name}")
    
    print("Creating notification types...")
    notification_types = [
        ('SYSTEM', '系统通知', 'fa-cog', 'primary', 5, False),
        ('APPROVAL', '审批通知', 'fa-check-square', 'info', 7, True),
        ('MAINTENANCE', '维保预警', 'fa-wrench', 'warning', 8, True),
        ('BORROW', '借用提醒', 'fa-exchange', 'info', 5, False),
        ('BUDGET', '预算预警', 'fa-money', 'danger', 10, True),
        ('INVENTORY', '盘点通知', 'fa-list-ol', 'info', 5, False),
        ('INSPECTION', '巡检提醒', 'fa-search', 'warning', 7, True),
    ]
    
    for code, name, icon, color, priority, urgent in notification_types:
        notif_type, created = NotificationType.objects.get_or_create(
            code=code,
            defaults={
                'name': name,
                'icon': icon,
                'color': color,
                'default_priority': priority,
                'is_urgent': urgent,
                'description': f'{name}类型',
            }
        )
        if created:
            print(f"Notification type created: {name}")
        else:
            print(f"Notification type already exists: {name}")
    
    print("Creating test users...")
    test_users = [
        ('dept_head', '部门', '负责人', User.Role.DEPARTMENT_HEAD, dept_map.get('ADMIN')),
        ('area_manager', '区域', '负责人', User.Role.AREA_MANAGER, dept_map.get('FACILITY')),
        ('maintenance', '维修', '人员', User.Role.MAINTENANCE, dept_map.get('FACILITY')),
        ('warehouse', '仓库', '管理员', User.Role.WAREHOUSE, dept_map.get('FACILITY')),
        ('finance', '财务', '人员', User.Role.FINANCE, dept_map.get('FINANCE')),
        ('staff', '普通', '员工', User.Role.STAFF, dept_map.get('ADMIN')),
    ]
    
    for username, first, last, role, dept in test_users:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': f'{username}@example.com',
                'first_name': first,
                'last_name': last,
                'role': role,
                'department': dept,
                'is_staff': True,
                'phone': f'13800{username[-4:].zfill(4)}',
            }
        )
        if created:
            user.set_password('123456')
            user.save()
            print(f"Test user created: {username} / 123456")
        else:
            print(f"Test user already exists: {username}")
    
    print("Initial data creation completed!")
    print("\n" + "="*50)
    print("Created accounts:")
    print("="*50)
    print(f"管理员: admin / admin123")
    print(f"部门负责人: dept_head / 123456")
    print(f"区域负责人: area_manager / 123456")
    print(f"维修人员: maintenance / 123456")
    print(f"仓库管理员: warehouse / 123456")
    print(f"财务人员: finance / 123456")
    print(f"普通员工: staff / 123456")
    print("="*50)


if __name__ == '__main__':
    create_initial_data()
