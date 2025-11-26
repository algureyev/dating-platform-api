from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, UserPhoto


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'gender', 'age', 'city', 'status', 'likes_count')
    list_filter = ('gender', 'status', 'city', 'is_private')
    search_fields = ('email', 'first_name', 'last_name', 'city')
    ordering = ('email',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Персональная информация', {'fields': ('first_name', 'last_name', 'middle_name', 'gender', 'age', 'city', 'hobbies', 'status')}),
        ('Статистика', {'fields': ('likes_count',)}),
        ('Настройки', {'fields': ('is_private', 'is_active', 'is_staff', 'is_superuser')}),
        ('Важные даты', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'first_name', 'last_name', 'gender', 'age', 'city'),
        }),
    )


@admin.register(UserPhoto)
class UserPhotoAdmin(admin.ModelAdmin):
    list_display = ('user', 'photo', 'is_main', 'uploaded_at')
    list_filter = ('is_main', 'uploaded_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name')
    list_editable = ('is_main',)