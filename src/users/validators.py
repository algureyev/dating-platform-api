from django.core.exceptions import ValidationError
import re

def validate_age(value):
    """Валидатор возраста"""
    if value < 18:
        raise ValidationError('Возраст должен быть не менее 18 лет')
    if value > 100:
        raise ValidationError('Укажите реальный возраст')

def validate_name(value):
    """Валидатор имени/фамилии"""
    if not re.match(r'^[а-яА-Яa-zA-Z\- ]+$', value):
        raise ValidationError('Имя может содержать только буквы и дефисы')
    
def validate_email_unique(value):
    """Валидатор уникальности email"""
    if User.objects.filter(email=value).exists():
        raise ValidationError('Пользователь с таким email уже существует')
    