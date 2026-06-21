from django.shortcuts import render, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import timedelta
import json

from .models import Task
from .serializers import TaskSerializer, UserSerializer


# ==================== АУТЕНТИФИКАЦИЯ ====================

@csrf_exempt
@require_http_methods(["POST"])
def register(request):
    """Регистрация пользователя"""
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return JsonResponse(
                {'error': 'Имя пользователя и пароль обязательны'},
                status=400
            )
        
        if User.objects.filter(username=username).exists():
            return JsonResponse(
                {'error': 'Пользователь уже существует'},
                status=400
            )
        
        user = User.objects.create_user(username=username, password=password)
        login(request, user)
        
        return JsonResponse({
            'message': 'Регистрация успешна',
            'user': UserSerializer(user).data
        })
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Неверный формат данных'}, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def login_user(request):
    """Вход пользователя"""
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return JsonResponse(
                {'error': 'Имя пользователя и пароль обязательны'},
                status=400
            )
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return JsonResponse({
                'message': 'Вход выполнен',
                'user': UserSerializer(user).data
            })
        else:
            return JsonResponse(
                {'error': 'Неверные учетные данные'},
                status=401
            )
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Неверный формат данных'}, status=400)


@require_http_methods(["POST"])
def logout_user(request):
    """Выход пользователя"""
    logout(request)
    return JsonResponse({'message': 'Выход выполнен'})


def get_current_user(request):
    """Получение текущего пользователя"""
    if request.user.is_authenticated:
        return JsonResponse(UserSerializer(request.user).data)
    return JsonResponse(
        {'error': 'Не авторизован'},
        status=401
    )


# ==================== ЗАДАЧИ ====================

@login_required
def get_tasks(request):
    """Получить все задачи пользователя"""
    tasks = Task.objects.filter(user=request.user)
    serializer = TaskSerializer(tasks, many=True)
    return JsonResponse(serializer.data, safe=False)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def create_task(request):
    """Создать задачу"""
    try:
        data = json.loads(request.body)
        
        task = Task.objects.create(
            user=request.user,
            title=data.get('title', 'Без названия'),
            description=data.get('description', ''),
            status=data.get('status', Task.Status.TODO),
            priority=data.get('priority', Task.Priority.MEDIUM),
            due_date=data.get('due_date')
        )
        
        serializer = TaskSerializer(task)
        return JsonResponse(serializer.data, status=201)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Неверный формат данных'}, status=400)


@login_required
def get_task(request, task_id):
    """Получить одну задачу"""
    task = get_object_or_404(Task, id=task_id, user=request.user)
    serializer = TaskSerializer(task)
    return JsonResponse(serializer.data)


@csrf_exempt
@login_required
@require_http_methods(["PUT", "PATCH"])
def update_task(request, task_id):
    """Обновить задачу"""
    task = get_object_or_404(Task, id=task_id, user=request.user)
    
    try:
        data = json.loads(request.body)
        
        # Обновляем поля
        if 'title' in data:
            task.title = data['title']
        if 'description' in data:
            task.description = data['description']
        if 'status' in data:
            old_status = task.status
            task.status = data['status']
            # Если задача завершена - ставим дату завершения
            if task.status == Task.Status.DONE and old_status != Task.Status.DONE:
                task.completed_at = timezone.now()
        if 'priority' in data:
            task.priority = data['priority']
        if 'due_date' in data:
            task.due_date = data['due_date']
        
        task.updated_at = timezone.now()
        task.save()
        
        serializer = TaskSerializer(task)
        return JsonResponse(serializer.data)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Неверный формат данных'}, status=400)


@login_required
@require_http_methods(["DELETE"])
def delete_task(request, task_id):
    """Удалить задачу"""
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.delete()
    return JsonResponse({'message': 'Задача удалена'})


@csrf_exempt
@login_required
@require_http_methods(["PATCH"])
def update_task_status(request, task_id):
    """Обновить только статус задачи"""
    task = get_object_or_404(Task, id=task_id, user=request.user)
    
    try:
        data = json.loads(request.body)
        new_status = data.get('status')
        
        if not new_status:
            return JsonResponse(
                {'error': 'Статус обязателен'},
                status=400
            )
        
        if new_status not in dict(Task.Status.choices):
            return JsonResponse(
                {'error': 'Неверный статус'},
                status=400
            )
        
        old_status = task.status
        task.status = new_status
        
        if new_status == Task.Status.DONE and old_status != Task.Status.DONE:
            task.completed_at = timezone.now()
        elif new_status != Task.Status.DONE:
            task.completed_at = None
        
        task.updated_at = timezone.now()
        task.save()
        
        serializer = TaskSerializer(task)
        return JsonResponse(serializer.data)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Неверный формат данных'}, status=400)


@login_required
def get_task_stats(request):
    """Получить статистику по задачам"""
    tasks = Task.objects.filter(user=request.user)
    
    total = tasks.count()
    
    # По статусам
    by_status = {}
    for status in Task.Status.values:
        by_status[status] = tasks.filter(status=status).count()
    
    # По приоритетам
    by_priority = {}
    for priority in Task.Priority.values:
        by_priority[priority] = tasks.filter(priority=priority).count()
    
    # Выполненные
    completed = tasks.filter(status=Task.Status.DONE)
    completed_count = completed.count()
    
    # За неделю
    week_ago = timezone.now() - timedelta(days=7)
    tasks_this_week = tasks.filter(created_at__gte=week_ago).count()
    completed_this_week = completed.filter(completed_at__gte=week_ago).count()
    
    return JsonResponse({
        'total': total,
        'by_status': by_status,
        'by_priority': by_priority,
        'completed_count': completed_count,
        'completion_rate': round(completed_count / total * 100, 1) if total > 0 else 0,
        'tasks_this_week': tasks_this_week,
        'completed_this_week': completed_this_week
    })