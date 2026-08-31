from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from .models import Drone, Division, TechnicalStatus, DroneType, FrequencyBand, AccessLog


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def log_access(request, action, success=True, details=''):
    """Логирование действий пользователя для аудита безопасности"""
    AccessLog.objects.create(
        user=request.user if request.user.is_authenticated else None,
        action=action,
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
        success=success,
        details=details[:1000]
    )


def index(request):
    """Главная страница со статистикой"""
    total_drones = Drone.objects.count()
    operational_statuses = TechnicalStatus.objects.filter(is_operational=True)
    operational_drones = Drone.objects.filter(technical_status__in=operational_statuses).count()
    maintenance_drones = total_drones - operational_drones
    total_divisions = Division.objects.count()
    
    recent_drones = Drone.objects.select_related(
        'drone_type', 'division', 'technical_status', 
        'control_frequency', 'video_frequency'
    ).order_by('-created_at')[:10]
    
    context = {
        'total_drones': total_drones,
        'operational_drones': operational_drones,
        'maintenance_drones': maintenance_drones,
        'total_divisions': total_divisions,
        'recent_drones': recent_drones,
    }
    
    log_access(request, 'Просмотр главной страницы')
    return render(request, 'index.html', context)


@login_required
def drone_list(request):
    """Список всех дронов с фильтрацией"""
    drones = Drone.objects.select_related(
        'drone_type', 'division', 'technical_status',
        'control_frequency', 'video_frequency'
    ).all()
    
    # Фильтрация по подразделению (если пользователь не суперпользователь)
    if not request.user.is_superuser and not request.user.has_perm('drones.can_view_all_divisions'):
        if request.user.division:
            drones = drones.filter(division=request.user.division)
        else:
            drones = drones.filter(division__isnull=True)
    
    # Поиск
    search_query = request.GET.get('search', '')
    if search_query:
        drones = drones.filter(
            Q(serial_number__icontains=search_query) |
            Q(tactical_number__icontains=search_query) |
            Q(drone_type__name__icontains=search_query) |
            Q(notes__icontains=search_query)
        )
    
    # Фильтры
    division_id = request.GET.get('division', '')
    if division_id:
        drones = drones.filter(division_id=division_id)
    
    status_id = request.GET.get('status', '')
    if status_id:
        drones = drones.filter(technical_status_id=status_id)
    
    type_id = request.GET.get('drone_type', '')
    if type_id:
        drones = drones.filter(drone_type_id=type_id)
    
    divisions = Division.objects.all()
    statuses = TechnicalStatus.objects.all()
    drone_types = DroneType.objects.all()
    
    context = {
        'drones': drones,
        'divisions': divisions,
        'statuses': statuses,
        'drone_types': drone_types,
        'search_query': search_query,
    }
    
    log_access(request, 'Просмотр списка дронов', details=f'Поиск: {search_query}')
    return render(request, 'drones/drone_list.html', context)


def login_view(request):
    """Страница входа"""
    if request.user.is_authenticated:
        return redirect('index')
    
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            log_access(request, 'Успешный вход', success=True)
            messages.success(request, f'Добро пожаловать, {user.get_full_name() or user.username}!')
            return redirect('index')
        else:
            log_access(request, 'Неудачная попытка входа', success=False, details=f'Username: {username}')
            messages.error(request, 'Неверное имя пользователя или пароль')
    
    return render(request, 'registration/login.html')


def logout_view(request):
    """Выход из системы"""
    log_access(request, 'Выход из системы')
    logout(request)
    messages.info(request, 'Вы успешно вышли из системы')
    return redirect('login')
