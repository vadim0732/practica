from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Task


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор пользователя"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class TaskSerializer(serializers.ModelSerializer):
    """Сериализатор задачи"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'user', 'title', 'description', 
            'status', 'priority',
            'status_display', 'priority_display',
            'created_at', 'updated_at', 'due_date', 'completed_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'completed_at', 'user']