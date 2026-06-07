from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Course, Application

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'fio', 'email', 'phone', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительная информация', {'fields': ('fio', 'phone')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительная информация', {'fields': ('fio', 'phone', 'email')}),
    )

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Course)
admin.site.register(Application)