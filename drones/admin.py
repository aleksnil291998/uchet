from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import (
    Division, CustomUser, DroneType, TechnicalStatus, 
    FrequencyBand, Drone, MaintenanceLog, AccessLog
)


@admin.register(Division)
class DivisionAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'description', 'created_at')
    search_fields = ('name', 'code', 'description')
    ordering = ('code',)
    verbose_name = "Подразделение"
    verbose_name_plural = "Подразделения"


class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'division', 'position', 'is_staff', 'is_active')
    list_filter = ('is_staff', 'is_active', 'is_division_admin', 'division')
    ordering = ('username',)
    search_fields = ('username', 'email', 'first_name', 'last_name', 'position')
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Персональная информация', {'fields': ('first_name', 'last_name', 'email')}),
        ('Подразделение', {'fields': ('division', 'position', 'phone')}),
        ('Права доступа', {'fields': ('is_active', 'is_staff', 'is_superuser', 'is_division_admin', 'groups', 'user_permissions')}),
        ('Даты', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'division', 'position'),
        }),
    )


admin.site.register(CustomUser, UserAdmin)


@admin.register(DroneType)
class DroneTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'manufacturer', 'category', 'max_flight_time', 'max_range', 'weight')
    list_filter = ('category', 'manufacturer')
    search_fields = ('name', 'manufacturer')
    ordering = ('name',)


@admin.register(TechnicalStatus)
class TechnicalStatusAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'is_operational', 'color_colored')
    list_filter = ('is_operational',)
    search_fields = ('name', 'code')
    ordering = ('code',)
    
    def color_colored(self, obj):
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            obj.color,
            obj.name
        )
    color_colored.short_description = 'Состояние'


@admin.register(FrequencyBand)
class FrequencyBandAdmin(admin.ModelAdmin):
    list_display = ('name', 'min_frequency', 'max_frequency', 'band_type', 'encryption_required')
    list_filter = ('band_type', 'encryption_required')
    search_fields = ('name', 'description')
    ordering = ('min_frequency',)


class MaintenanceLogInline(admin.TabularInline):
    model = MaintenanceLog
    extra = 0
    fields = ('maintenance_date', 'maintenance_type', 'description', 'performed_by')
    readonly_fields = ('maintenance_date',)


@admin.register(Drone)
class DroneAdmin(admin.ModelAdmin):
    list_display = (
        'serial_number', 'tactical_number', 'drone_type', 'division', 
        'technical_status_colored', 'control_frequency', 'video_frequency',
        'flight_hours', 'is_active'
    )
    list_filter = (
        'drone_type', 'division', 'technical_status', 
        'control_frequency', 'video_frequency', 'is_active'
    )
    search_fields = ('serial_number', 'tactical_number', 'notes')
    ordering = ('-created_at',)
    inlines = [MaintenanceLogInline]
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('serial_number', 'tactical_number', 'drone_type', 'division')
        }),
        ('Техническое состояние', {
            'fields': ('technical_status', 'control_frequency', 'video_frequency')
        }),
        ('Эксплуатация', {
            'fields': (
                'purchase_date', 'last_maintenance', 'next_maintenance',
                'flight_hours', 'battery_cycles'
            )
        }),
        ('Дополнительно', {
            'fields': ('notes', 'is_active')
        }),
        ('Системные поля', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def technical_status_colored(self, obj):
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            obj.technical_status.color,
            obj.technical_status.name
        )
    technical_status_colored.short_description = 'Состояние'


@admin.register(MaintenanceLog)
class MaintenanceLogAdmin(admin.ModelAdmin):
    list_display = ('drone', 'maintenance_date', 'maintenance_type', 'performed_by', 'next_maintenance_date')
    list_filter = ('maintenance_type', 'maintenance_date')
    search_fields = ('drone__serial_number', 'description', 'parts_replaced')
    ordering = ('-maintenance_date',)
    readonly_fields = ('maintenance_date',)


@admin.register(AccessLog)
class AccessLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'user', 'action', 'ip_address', 'success')
    list_filter = ('success', 'timestamp', 'action')
    search_fields = ('user__username', 'action', 'ip_address', 'details')
    ordering = ('-timestamp',)
    readonly_fields = ('timestamp',)
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


# Админ панель с кастомным заголовком
admin.site.site_header = "Админ-панель ВС РФ"
admin.site.site_title = "Учет дронов ВС РФ"
admin.site.index_title = "Система учета беспилотных летательных аппаратов"
