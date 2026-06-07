from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    fio = models.CharField('ФИО', max_length=200)
    phone = models.CharField('Телефон', max_length=16)
    email = models.EmailField('Email', unique=True)
    
    def __str__(self):
        return self.fio or self.username

class Course(models.Model):
    COURSE_CHOICES = [
        ('algo', 'Основы алгоритмизации и программирования'),
        ('web', 'Основы веб-дизайна'),
        ('db', 'Основы проектирования баз данных'),
    ]
    
    name = models.CharField('Название курса', max_length=50, choices=COURSE_CHOICES, unique=True)
    
    def __str__(self):
        return self.get_name_display()

class Application(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('in_progress', 'Идет обучение'),
        ('completed', 'Обучение завершено'),
    ]
    
    PAYMENT_CHOICES = [
        ('cash', 'Наличными'),
        ('transfer', 'Перевод по номеру телефона'),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='applications')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    start_date = models.DateField('Желаемая дата начала обучения')
    payment_method = models.CharField('Способ оплаты', max_length=20, choices=PAYMENT_CHOICES)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    review = models.TextField('Отзыв', blank=True, null=True)
    
    def can_review(self):
        return self.status == 'completed'