import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auth_system.settings')
django.setup()

from core.models import Role

Role.objects.create(name='admin', description='Administrator')
Role.objects.create(name='user', description='Regular user')

print("Роли созданы")