from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from .models import UserPhoto

User = get_user_model()

class UserModelTests(APITestCase):
    def setUp(self):
        self.user_data = {
            'email': 'test@example.com',
            'password': 'password123',
            'first_name': 'Иван',
            'last_name': 'Петров',
            'gender': 'M',
            'age': 25,
            'city': 'Москва'
        }

    def test_create_user(self):
        """Тест создания пользователя"""
        user = User.objects.create(**self.user_data)
        user.set_password('password123')
        user.save()
        
        self.assertEqual(user.email, 'test@example.com')
        self.assertEqual(user.first_name, 'Иван')
        self.assertEqual(user.age, 25)
        self.assertTrue(user.check_password('password123'))

    def test_email_unique_validation(self):
        """Тест уникальности email"""
        User.objects.create(**self.user_data)
        
        with self.assertRaises(Exception):
            User.objects.create(
                email='test@example.com',
                first_name='Другой',
                last_name='Пользователь',
                gender='F',
                age=30,
                city='СПб'
            )

    def test_age_validation(self):
        """Тест валидации возраста"""
        with self.assertRaises(Exception):
            User.objects.create(
                email='young@example.com',
                first_name='Молодой',
                last_name='Пользователь',
                gender='M',
                age=17,  # Слишком молод
                city='Москва'
            )

class UserAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create(
            email='user@test.com',
            password='password123',
            first_name='Тест',
            last_name='Юзер',
            gender='M',
            age=25,
            city='Москва'
        )
        self.user.set_password('password123')
        self.user.save()
        
        self.client.force_authenticate(user=self.user)

    def test_user_list(self):
        """Тест получения списка пользователей"""
        response = self.client.get('/api/users/users/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_user_filters(self):
        """Тест фильтров пользователей"""
        response = self.client.get('/api/users/users/?gender=M&city=Москва')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_random_profile(self):
        """Тест получения случайного профиля"""
        response = self.client.get('/api/users/users/random_profile/')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_404_NOT_FOUND])

class UserPhotoTests(TestCase):
    def setUp(self):
        self.user = User.objects.create(
            email='photo@test.com',
            password='password123',
            first_name='Фото',
            last_name='Юзер',
            gender='M',
            age=25,
            city='Москва'
        )

    def test_main_photo_auto_set(self):
        """Тест автоматической установки главной фотографии"""
        photo1 = UserPhoto.objects.create(user=self.user, is_main=True)
        photo2 = UserPhoto.objects.create(user=self.user, is_main=True)
        
        photo1.refresh_from_db()
        photo2.refresh_from_db()
        
        self.assertFalse(photo1.is_main)
        self.assertTrue(photo2.is_main)