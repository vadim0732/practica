from django.urls import path
from . import views

urlpatterns = [
    # Аутентификация
    path('auth/register/', views.register, name='register'),
    path('auth/login/', views.login_user, name='login'),
    path('auth/logout/', views.logout_user, name='logout'),
    path('auth/me/', views.get_current_user, name='me'),
    
    # Задачи
    path('tasks/', views.get_tasks, name='tasks_list'),
    path('tasks/create/', views.create_task, name='task_create'),
    path('tasks/<int:task_id>/', views.get_task, name='task_detail'),
    path('tasks/<int:task_id>/update/', views.update_task, name='task_update'),
    path('tasks/<int:task_id>/delete/', views.delete_task, name='task_delete'),
    path('tasks/<int:task_id>/status/', views.update_task_status, name='task_status'),
    path('tasks/stats/', views.get_task_stats, name='task_stats'),
]