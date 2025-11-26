from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from .models import UserInteraction, Match, DateInvitation

User = get_user_model()

class InteractionSystemTests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create(
            email='user1@test.com',
            password='password123',
            first_name='User1',
            last_name='Test',
            gender='M',
            age=25,
            city='Moscow'
        )
        self.user2 = User.objects.create(
            email='user2@test.com',
            password='password123',
            first_name='User2',
            last_name='Test', 
            gender='F',
            age=23,
            city='Moscow'
        )
        self.user3 = User.objects.create(
            email='user3@test.com',
            password='password123',
            first_name='User3',
            last_name='Test',
            gender='M',
            age=28,
            city='SPb'
        )
        
        self.user1.set_password('password123')
        self.user2.set_password('password123')
        self.user3.set_password('password123')
        self.user1.save()
        self.user2.save()
        self.user3.save()
        
        self.client.force_authenticate(user=self.user1)

    def test_like_user(self):
        """Тест лайка пользователя"""
        response = self.client.post('/api/interactions/interactions/like/', {
            'to_user_id': self.user2.id
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('match', response.data)
        
        self.assertTrue(UserInteraction.objects.filter(
            from_user=self.user1,
            to_user=self.user2,
            action='like'
        ).exists())

    def test_mutual_like_creates_match(self):
        """Тест что взаимный лайк создает мэтч"""
        UserInteraction.objects.create(
            from_user=self.user2,
            to_user=self.user1,
            action='like'
        )
        
        response = self.client.post('/api/interactions/interactions/like/', {
            'to_user_id': self.user2.id
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['match'])
        
        self.assertTrue(Match.objects.filter(
            user1=self.user1,
            user2=self.user2
        ).exists())

    def test_dislike_user(self):
        """Тест дизлайка пользователя"""
        response = self.client.post('/api/interactions/interactions/dislike/', {
            'to_user_id': self.user2.id
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.assertTrue(UserInteraction.objects.filter(
            from_user=self.user1,
            to_user=self.user2,
            action='dislike'
        ).exists())

    def test_view_profile(self):
        """Тест записи просмотра профиля"""
        response = self.client.post('/api/interactions/interactions/view_profile/', {
            'to_user_id': self.user2.id
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.assertTrue(UserInteraction.objects.filter(
            from_user=self.user1,
            to_user=self.user2,
            action='view'
        ).exists())

    def test_my_likes_list(self):
        """Тест списка моих лайков"""
        UserInteraction.objects.create(
            from_user=self.user1,
            to_user=self.user2,
            action='like'
        )
        
        response = self.client.get('/api/interactions/interactions/my_likes/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_liked_me_list(self):
        """Тест списка кто лайкнул меня"""
        UserInteraction.objects.create(
            from_user=self.user2,
            to_user=self.user1,
            action='like'
        )
        
        response = self.client.get('/api/interactions/interactions/liked_me/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_view_history(self):
        """Тест истории просмотров"""
        UserInteraction.objects.create(
            from_user=self.user1,
            to_user=self.user2,
            action='view'
        )
        UserInteraction.objects.create(
            from_user=self.user1,
            to_user=self.user3,
            action='view'
        )
        
        response = self.client.get('/api/interactions/interactions/view_history/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_matches_list(self):
        """Тест списка мэтчей"""
        match = Match.objects.create(user1=self.user1, user2=self.user2)
        
        response = self.client.get('/api/interactions/interactions/matches/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_date_invitation(self):
        """Тест приглашения на свидание"""
        match = Match.objects.create(user1=self.user1, user2=self.user2)
        
        response = self.client.post('/api/interactions/interactions/invite_date/', {
            'match_id': match.id,
            'message': 'Давай встретимся!'
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(DateInvitation.objects.filter(match=match).exists())

class ValidationTests(TestCase):
    def test_duplicate_interaction_prevention(self):
        """Тест предотвращения дублирующихся взаимодействий"""
        user1 = User.objects.create(
            email='u1@test.com', first_name='A', last_name='B', gender='M', age=25, city='M'
        )
        user2 = User.objects.create(
            email='u2@test.com', first_name='C', last_name='D', gender='F', age=25, city='M'
        )
        
        # Первое взаимодействие
        UserInteraction.objects.create(
            from_user=user1, to_user=user2, action='like'
        )
        
        # Попытка создать дубликат
        with self.assertRaises(Exception):
            UserInteraction.objects.create(
                from_user=user1, to_user=user2, action='like'
            )