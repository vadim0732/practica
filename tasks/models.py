from django.db import models
from django.contrib.auth.models import User


class Task(models.Model):
    """Модель задачи"""
    
    class Status(models.TextChoices):
        TODO = 'todo', 'Нужно сделать'
        IN_PROGRESS = 'in_progress', 'В процессе'
        DONE = 'done', 'Готово'
        CANCELLED = 'cancelled', 'Отменено'
    
    class Priority(models.TextChoices):
        LOW = 'low', 'Низкий'
        MEDIUM = 'medium', 'Средний'
        HIGH = 'high', 'Высокий'
        CRITICAL = 'critical', 'Критический'
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='tasks',
        verbose_name='Пользователь'
    )
    title = models.CharField('Название', max_length=200)
    description = models.TextField('Описание', blank=True)
    status = models.CharField(
        'Статус',
        max_length=20,
        choices=Status.choices,
        default=Status.TODO
    )
    priority = models.CharField(
        'Приоритет',
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )
    created_at = models.DateTimeField('Создана', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлена', auto_now=True)
    due_date = models.DateTimeField('Дедлайн', null=True, blank=True)
    completed_at = models.DateTimeField('Завершена', null=True, blank=True)
    
    class Meta:
        verbose_name = 'Задача'
        verbose_name_plural = 'Задачи'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"