from django.contrib.auth.models import AbstractUser
from django.db import models
from .validators import validate_age, validate_name, validate_email_unique

class User(AbstractUser):
    GENDER_CHOICES = [
        ('M', 'Мужской'),
        ('F', 'Женский'),
    ]
    
    STATUS_CHOICES = [
        ('looking', 'В поиске'),
        ('busy', 'Занят'),
        ('complicated', 'Все сложно'),
    ]
    
    username = None
    email = models.EmailField(
        unique=True, 
        verbose_name='Email',
        validators=[validate_email_unique]
    )
    first_name = models.CharField(
        max_length=30, 
        verbose_name='Имя', 
        validators=[validate_name]
    )
    last_name = models.CharField(
        max_length=30, 
        verbose_name='Фамилия', 
        validators=[validate_name]
    )
    middle_name = models.CharField(
        max_length=30, 
        blank=True, 
        verbose_name='Отчество',
        validators=[validate_name]
    )
    gender = models.CharField(
        max_length=1, 
        choices=GENDER_CHOICES, 
        verbose_name='Пол'
    )
    age = models.PositiveIntegerField(
        verbose_name='Возраст', 
        validators=[validate_age]
    )
    city = models.CharField(max_length=100, verbose_name='Город')
    hobbies = models.TextField(blank=True, verbose_name='Увлечения')
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='looking', 
        verbose_name='Статус'
    )
    likes_count = models.PositiveIntegerField(default=0, verbose_name='Количество лайков')
    is_private = models.BooleanField(default=False, verbose_name='Приватный профиль')
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'gender', 'age', 'city']
    
    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"


class UserPhoto(models.Model):
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='photos', 
        verbose_name='Пользователь'
    )
    photo = models.ImageField(
        upload_to='user_photos/', 
        verbose_name='Фотография'
    )
    is_main = models.BooleanField(
        default=False, 
        verbose_name='Главная фотография'
    )
    uploaded_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name='Дата загрузки'
    )
    
    class Meta:
        verbose_name = 'Фотография пользователя'
        verbose_name_plural = 'Фотографии пользователей'
        ordering = ['-is_main', '-uploaded_at']
    
    def __str__(self):
        return f"Фото {self.user.first_name} {self.user.last_name}"
    
    def save(self, *args, **kwargs):
        if self.is_main:
            # Снимаем флаг главной фотографии у других фото пользователя
            UserPhoto.objects.filter(user=self.user, is_main=True).update(is_main=False)
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        """Удаление файла с диска при удалении записи"""
        import os
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            # Удаляем файл с диска
            if self.photo:
                if os.path.isfile(self.photo.path):
                    os.remove(self.photo.path)
                    logger.info(f"Файл {self.photo.path} успешно удален")
        except (OSError, IOError) as e:
            logger.error(f"Ошибка удаления файла {self.photo.path}: {e}")
        finally:
            super().delete(*args, **kwargs)