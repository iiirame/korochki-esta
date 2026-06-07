from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from .models import CustomUser, Course, Application
import re
from datetime import datetime

def validate_username(username):
    """Проверка логина: только латиница и цифры, не менее 6 символов"""
    if len(username) < 6:
        return False, 'Логин должен содержать не менее 6 символов'
    if not re.match(r'^[a-zA-Z0-9]+$', username):
        return False, 'Логин должен содержать только латиницу и цифры'
    return True, ''

def validate_fio(fio):
    """Проверка ФИО: только кириллица и пробелы"""
    if not re.match(r'^[а-яА-ЯёЁ\s]+$', fio):
        return False, 'ФИО должно содержать только буквы кириллицы и пробелы'
    return True, ''

def validate_phone(phone):
    """Проверка телефона: формат 8(XXX)XXX-XX-XX"""
    if not re.match(r'^8\(\d{3}\)\d{3}-\d{2}-\d{2}$', phone):
        return False, 'Формат телефона: 8(XXX)XXX-XX-XX'
    return True, ''

def validate_password(password):
    """Проверка пароля: минимум 8 символов"""
    if len(password) < 8:
        return False, 'Пароль должен содержать не менее 8 символов'
    return True, ''

def register_view(request):
    """Страница регистрации"""
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        fio = request.POST.get('fio', '').strip()
        phone = request.POST.get('phone', '').strip()
        email = request.POST.get('email', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')
        
        errors = {}
        
        # Валидация логина
        valid, msg = validate_username(username)
        if not valid:
            errors['username'] = msg
        elif CustomUser.objects.filter(username=username).exists():
            errors['username'] = 'Пользователь с таким логином уже существует'
        
        # Валидация ФИО
        valid, msg = validate_fio(fio)
        if not valid:
            errors['fio'] = msg
        
        # Валидация телефона
        valid, msg = validate_phone(phone)
        if not valid:
            errors['phone'] = msg
        
        # Валидация email
        if not email:
            errors['email'] = 'Email обязателен для заполнения'
        elif CustomUser.objects.filter(email=email).exists():
            errors['email'] = 'Пользователь с таким email уже существует'
        
        # Валидация пароля
        valid, msg = validate_password(password1)
        if not valid:
            errors['password1'] = msg
        
        # Проверка совпадения паролей
        if password1 != password2:
            errors['password2'] = 'Пароли не совпадают'
        
        if errors:
            return render(request, 'courses/register.html', {'errors': errors, 'form_data': request.POST})
        
        # Создание пользователя
        user = CustomUser.objects.create_user(
            username=username,
            password=password1,
            fio=fio,
            phone=phone,
            email=email
        )
        messages.success(request, 'Регистрация успешна! Теперь вы можете войти в систему.')
        return redirect('login')
    
    return render(request, 'courses/register.html')

def login_view(request):
    """Страница авторизации"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.fio or user.username}!')
            return redirect('home')
        else:
            messages.error(request, 'Неверный логин или пароль')
    return render(request, 'courses/login.html')

def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.info(request, 'Вы вышли из системы')
    return redirect('login')

@login_required
def home_view(request):
    """Страница просмотра заявок"""
    applications = request.user.applications.all().order_by('-created_at')
    return render(request, 'courses/home.html', {'applications': applications})

@login_required
def create_application_view(request):
    """Страница формирования заявки"""
    if request.method == 'POST':
        course_name = request.POST.get('course')
        start_date = request.POST.get('start_date')
        payment_method = request.POST.get('payment_method')
        
        errors = {}
        
        # Проверка формата даты ДД.ММ.ГГГГ
        if start_date:
            try:
                # Преобразование из ДД.ММ.ГГГГ в YYYY-MM-DD
                date_obj = datetime.strptime(start_date, '%d.%m.%Y')
                start_date_db = date_obj.strftime('%Y-%m-%d')
            except ValueError:
                errors['start_date'] = 'Неверный формат даты. Используйте ДД.ММ.ГГГГ'
        
        if not errors:
            course = Course.objects.get(name=course_name)
            Application.objects.create(
                user=request.user,
                course=course,
                start_date=start_date_db,
                payment_method=payment_method
            )
            messages.success(request, 'Заявка успешно создана и направлена на рассмотрение!')
            return redirect('home')
        
        return render(request, 'courses/create_application.html', {'errors': errors, 'form_data': request.POST})
    
    return render(request, 'courses/create_application.html')

@login_required
def add_review_view(request, application_id):
    """Добавление отзыва (только после прохождения курса)"""
    application = get_object_or_404(Application, id=application_id, user=request.user)
    
    if not application.can_review():
        messages.error(request, 'Отзыв можно оставить только после завершения обучения')
        return redirect('home')
    
    if request.method == 'POST':
        review = request.POST.get('review')
        if review:
            application.review = review
            application.save()
            messages.success(request, 'Спасибо за ваш отзыв!')
        else:
            messages.error(request, 'Пожалуйста, введите текст отзыва')
        return redirect('home')
    
    return render(request, 'courses/add_review.html', {'application': application})

def is_admin(user):
    """Проверка на администратора (логин Admin, пароль KorokNET)"""
    return user.is_authenticated and user.username == 'Admin'

@user_passes_test(is_admin, login_url='login')
def admin_panel_view(request):
    """Панель администратора с фильтрацией и пагинацией"""
    applications_list = Application.objects.select_related('user', 'course').all().order_by('-created_at')
    
    # Фильтрация
    status_filter = request.GET.get('status', '')
    course_filter = request.GET.get('course', '')
    
    if status_filter:
        applications_list = applications_list.filter(status=status_filter)
    if course_filter:
        applications_list = applications_list.filter(course__name=course_filter)
    
    # Обновление статуса
    if request.method == 'POST':
        app_id = request.POST.get('application_id')
        new_status = request.POST.get('status')
        application = get_object_or_404(Application, id=app_id)
        application.status = new_status
        application.save()
        messages.success(request, f'Статус заявки #{app_id} изменен на "{application.get_status_display()}"')
        return redirect('admin_panel')
    
    # Пагинация (10 записей на страницу)
    paginator = Paginator(applications_list, 10)
    page_number = request.GET.get('page')
    applications = paginator.get_page(page_number)
    
    return render(request, 'courses/admin_panel.html', {
        'applications': applications,
        'status_filter': status_filter,
        'course_filter': course_filter,
        'status_choices': Application.STATUS_CHOICES,
        'courses': Course.objects.all(),
    })