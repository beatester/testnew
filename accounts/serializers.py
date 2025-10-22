from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import User as CustomUser

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'phone', 'branch']
        extra_kwargs = {
            'password': {'write_only': True}
        }