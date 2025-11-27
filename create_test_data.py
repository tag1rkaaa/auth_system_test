import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auth_system.settings')
django.setup()

from core.models import Role, BusinessElement, AccessRule, User
from core.utils import hash_password

def create_test_data():
    print("Creating test data...")

    admin_role, _ = Role.objects.get_or_create(name='admin', defaults={'description': 'Administrator'})
    user_role, _ = Role.objects.get_or_create(name='user', defaults={'description': 'Regular user'})
    
    elements_data = [
        ('user', 'User management'),
        ('product', 'Products'),
        ('order', 'Orders'),
        ('access_rule', 'Access rules'),
    ]
    
    for element_name, description in elements_data:
        BusinessElement.objects.get_or_create(
            name=element_name, 
            defaults={'description': description}
        )

    for element in BusinessElement.objects.all():
        AccessRule.objects.get_or_create(
            role=admin_role,
            element=element,
            defaults={
                'can_read': True, 'can_read_all': True,
                'can_create': True, 'can_update': True, 'can_update_all': True,
                'can_delete': True, 'can_delete_all': True,
            }
        )

    product_element = BusinessElement.objects.get(name='product')
    AccessRule.objects.get_or_create(
        role=user_role,
        element=product_element,
        defaults={
            'can_read': True, 'can_create': True, 
            'can_update': True, 'can_delete': True,
        }
    )

    if not User.objects.filter(email='admin@example.com').exists():
        User.objects.create(
            email='admin@example.com',
            first_name='Admin',
            last_name='User',
            password_hash=hash_password('admin123'),
            role=admin_role,
            is_active=True
        )
        print("Admin user created: admin@example.com / admin123")
    
    print("Test data created successfully!")

if __name__ == '__main__':
    create_test_data()