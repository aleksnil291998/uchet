from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator


class Division(models.Model):
    """Подразделение/направление"""
    name = models.CharField(max_length=200, unique=True, verbose_name="Наименование подразделения")
    code = models.CharField(max_length=50, unique=True, verbose_name="Код подразделения")
    description = models.TextField(blank=True, verbose_name="Описание")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Подразделение"
        verbose_name_plural = "Подразделения"
        ordering = ['name']
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class CustomUser(AbstractUser):
    """Пользователь с расширенными полями"""
    division = models.ForeignKey(
        Division, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='users',
        verbose_name="Подразделение"
    )
    phone = models.CharField(
        max_length=20, 
        blank=True,
        validators=[RegexValidator(r'^\+?[\d\s\-\(\)]+$', 'Неверный формат телефона')],
        verbose_name="Телефон"
    )
    position = models.CharField(max_length=200, blank=True, verbose_name="Должность")
    is_division_admin = models.BooleanField(default=False, verbose_name="Администратор подразделения")
    
    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
    
    def __str__(self):
        return f"{self.username} ({self.get_full_name()})"


class DroneType(models.Model):
    """Тип дрона"""
    name = models.CharField(max_length=200, unique=True, verbose_name="Наименование типа")
    manufacturer = models.CharField(max_length=200, blank=True, verbose_name="Производитель")
    category = models.CharField(
        max_length=100,
        choices=[
            ('recon', 'Разведывательный'),
            ('strike', 'Ударный'),
            ('transport', 'Транспортный'),
            ('kamikaze', 'Барражирующий боеприпас'),
            ('other', 'Другой'),
        ],
        default='other',
        verbose_name="Категория"
    )
    max_flight_time = models.IntegerField(
        help_text="Максимальное время полета (минут)",
        validators=[MinValueValidator(0)],
        verbose_name="Макс. время полета (мин)"
    )
    max_range = models.IntegerField(
        help_text="Максимальная дальность (км)",
        validators=[MinValueValidator(0)],
        verbose_name="Макс. дальность (км)"
    )
    weight = models.DecimalField(
        max_digits=8, 
        decimal_places=2,
        help_text="Вес (кг)",
        validators=[MinValueValidator(0)],
        verbose_name="Вес (кг)"
    )
    
    class Meta:
        verbose_name = "Тип дрона"
        verbose_name_plural = "Типы дронов"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class TechnicalStatus(models.Model):
    """Техническое состояние"""
    name = models.CharField(max_length=100, unique=True, verbose_name="Наименование состояния")
    code = models.CharField(max_length=50, unique=True, verbose_name="Код состояния")
    is_operational = models.BooleanField(default=True, verbose_name="Боеспособен")
    color = models.CharField(
        max_length=7,
        default='#28a745',
        help_text="HEX цвет для отображения",
        verbose_name="Цвет индикации"
    )
    description = models.TextField(blank=True, verbose_name="Описание")
    
    class Meta:
        verbose_name = "Техническое состояние"
        verbose_name_plural = "Технические состояния"
        ordering = ['code']
    
    def __str__(self):
        return self.name


class FrequencyBand(models.Model):
    """Частотный диапазон"""
    name = models.CharField(max_length=100, unique=True, verbose_name="Наименование диапазона")
    min_frequency = models.DecimalField(
        max_digits=12, 
        decimal_places=3,
        help_text="Минимальная частота (МГц)",
        validators=[MinValueValidator(0)],
        verbose_name="Мин. частота (МГц)"
    )
    max_frequency = models.DecimalField(
        max_digits=12, 
        decimal_places=3,
        help_text="Максимальная частота (МГц)",
        validators=[MinValueValidator(0)],
        verbose_name="Макс. частота (МГц)"
    )
    band_type = models.CharField(
        max_length=50,
        choices=[
            ('control', 'Управление'),
            ('video', 'Видеоканал'),
            ('both', 'Управление и видео'),
            ('other', 'Другое'),
        ],
        default='both',
        verbose_name="Тип диапазона"
    )
    encryption_required = models.BooleanField(
        default=True,
        verbose_name="Требуется шифрование"
    )
    description = models.TextField(blank=True, verbose_name="Описание")
    
    class Meta:
        verbose_name = "Частотный диапазон"
        verbose_name_plural = "Частотные диапазоны"
        ordering = ['min_frequency']
    
    def __str__(self):
        return f"{self.name} ({self.min_frequency}-{self.max_frequency} МГц)"


class Drone(models.Model):
    """Дрон - основная модель учета"""
    serial_number = models.CharField(
        max_length=100, 
        unique=True,
        validators=[RegexValidator(r'^[A-Z0-9\-_]+$', 'Неверный формат серийного номера')],
        verbose_name="Серийный номер"
    )
    tactical_number = models.CharField(
        max_length=50, 
        blank=True,
        verbose_name="Тактический номер"
    )
    drone_type = models.ForeignKey(
        DroneType, 
        on_delete=models.PROTECT,
        related_name='drones',
        verbose_name="Тип дрона"
    )
    division = models.ForeignKey(
        Division,
        on_delete=models.SET_NULL,
        null=True,
        related_name='drones',
        verbose_name="Подразделение"
    )
    technical_status = models.ForeignKey(
        TechnicalStatus,
        on_delete=models.PROTECT,
        related_name='drones',
        verbose_name="Техническое состояние"
    )
    control_frequency = models.ForeignKey(
        FrequencyBand,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='control_drones',
        verbose_name="Частота управления"
    )
    video_frequency = models.ForeignKey(
        FrequencyBand,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='video_drones',
        verbose_name="Частота видеоканала"
    )
    purchase_date = models.DateField(null=True, blank=True, verbose_name="Дата приобретения")
    last_maintenance = models.DateField(null=True, blank=True, verbose_name="Последнее ТО")
    next_maintenance = models.DateField(null=True, blank=True, verbose_name="Следующее ТО")
    flight_hours = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Налет часов"
    )
    battery_cycles = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Циклов АКБ"
    )
    notes = models.TextField(blank=True, verbose_name="Примечания")
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    class Meta:
        verbose_name = "Дрон"
        verbose_name_plural = "Дроны"
        ordering = ['-created_at']
        permissions = [
            ('can_view_all_divisions', 'Может просматривать все подразделения'),
            ('can_edit_all_divisions', 'Может редактировать все подразделения'),
        ]
    
    def __str__(self):
        return f"{self.serial_number} ({self.drone_type.name})"


class MaintenanceLog(models.Model):
    """Журнал технического обслуживания"""
    drone = models.ForeignKey(
        Drone,
        on_delete=models.CASCADE,
        related_name='maintenance_logs',
        verbose_name="Дрон"
    )
    maintenance_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата ТО")
    maintenance_type = models.CharField(
        max_length=100,
        choices=[
            ('routine', 'Плановое'),
            ('repair', 'Ремонт'),
            ('inspection', 'Инспекция'),
            ('upgrade', 'Модернизация'),
            ('other', 'Другое'),
        ],
        verbose_name="Тип ТО"
    )
    description = models.TextField(verbose_name="Описание работ")
    performed_by = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="Выполнил"
    )
    parts_replaced = models.TextField(blank=True, verbose_name="Замененные детали")
    next_maintenance_date = models.DateField(null=True, blank=True, verbose_name="Следующее ТО")
    
    class Meta:
        verbose_name = "Запись ТО"
        verbose_name_plural = "Журнал ТО"
        ordering = ['-maintenance_date']
    
    def __str__(self):
        return f"{self.drone.serial_number} - {self.maintenance_date.strftime('%Y-%m-%d')}"


class AccessLog(models.Model):
    """Журнал доступа для аудита безопасности"""
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="Пользователь"
    )
    action = models.CharField(max_length=200, verbose_name="Действие")
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name="IP адрес")
    user_agent = models.TextField(blank=True, verbose_name="User Agent")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Время")
    success = models.BooleanField(default=True, verbose_name="Успешно")
    details = models.TextField(blank=True, verbose_name="Детали")
    
    class Meta:
        verbose_name = "Запись журнала доступа"
        verbose_name_plural = "Журнал доступа"
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.user.username if self.user else 'Anonymous'} - {self.action}"
