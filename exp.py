import os
import sys
import django
import json
from datetime import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cafepos.settings')
django.setup()

from branches.models import Branch
from accounts.models import User
from menu.models import Category, Product

data = []

# Export Branches
for branch in Branch.objects.all():
    data.append({
        'model': 'branches.branch',
        'pk': branch.pk,
        'fields': {
            'name': branch.name,
            'address': branch.address,
            'phone': branch.phone,
            'email': branch.email or '',
            'is_active': branch.is_active,
            'created_at': branch.created_at.isoformat(),
            'updated_at': branch.updated_at.isoformat(),
        }
    })

# Export Users با فیلدهای کامل
for user in User.objects.all():
    user_data = {
        'model': 'accounts.user',
        'pk': user.pk,
        'fields': {
            'password': user.password,
            'last_login': user.last_login.isoformat() if user.last_login else None,
            'is_superuser': user.is_superuser,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email or '',
            'is_staff': user.is_staff,
            'is_active': user.is_active,
            'date_joined': user.date_joined.isoformat(),
            'role': user.role,
            'phone': user.phone or '',
            'branch': user.branch.pk if user.branch else None,
            'birth_date': user.birth_date.isoformat() if user.birth_date else None,
            'address': user.address or '',
            'loyalty_points': getattr(user, 'loyalty_points', 0),
            'is_phone_verified': getattr(user, 'is_phone_verified', False),
            'is_email_verified': getattr(user, 'is_email_verified', False),
            'created_at': getattr(user, 'created_at', datetime.now()).isoformat(),
            'updated_at': getattr(user, 'updated_at', datetime.now()).isoformat(),
        }
    }
    data.append(user_data)

# Export Categories
for category in Category.objects.all():
    data.append({
        'model': 'menu.category',
        'pk': category.pk,
        'fields': {
            'name': category.name,
            'description': category.description or '',
            'image': category.image or '',
            'is_active': category.is_active,
            'created_at': category.created_at.isoformat(),
        }
    })

# Export Products با فیلدهای کامل
for product in Product.objects.all():
    product_data = {
        'model': 'menu.product',
        'pk': product.pk,
        'fields': {
            'name': product.name,
            'description': product.description or '',
            'category': product.category.pk,
            'price': str(product.price),
            'image': product.image or '',
            'is_available': product.is_available,
            'preparation_time': product.preparation_time,
            'stock_quantity': getattr(product, 'stock_quantity', 0),
            'allow_cashier_stock_update': getattr(product, 'allow_cashier_stock_update', False),
            'low_stock_threshold': getattr(product, 'low_stock_threshold', 5),
            'created_at': product.created_at.isoformat(),
            'updated_at': product.updated_at.isoformat(),
        }
    }
    data.append(product_data)

with open('data_new.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"✅ {len(data)} رکورد با موفقیت export شد!")