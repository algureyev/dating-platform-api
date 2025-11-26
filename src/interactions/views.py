from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction, models, DatabaseError, IntegrityError
from .models import UserInteraction, Match, DateInvitation
from .serializers import UserInteractionSerializer


class UserInteractionViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        return UserInteraction.objects.select_related('from_user', 'to_user')
    
    serializer_class = UserInteractionSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['post'])
    def like(self, request):
        return self._create_interaction(request, 'like')

    @action(detail=False, methods=['post'])
    def dislike(self, request):
        return self._create_interaction(request, 'dislike')

    def _create_interaction(self, request, action_type):
        to_user_id = request.data.get('to_user_id')
        if not to_user_id:
            return Response({"error": "ID пользователя обязателен"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            with transaction.atomic():
                interaction, created = UserInteraction.objects.get_or_create(
                    from_user=request.user,
                    to_user_id=to_user_id,
                    action=action_type,
                    defaults={'action': action_type}
                )
                
                # Проверяем на взаимный лайк
                if action_type == 'like':
                    mutual_like = UserInteraction.objects.filter(
                        from_user_id=to_user_id,
                        to_user=request.user,
                        action='like'
                    ).exists()
                    
                    if mutual_like:
                        # Создаем мэтч
                        Match.objects.get_or_create(
                            user1=request.user,
                            user2_id=to_user_id
                        )
                        return Response({"match": True, "message": "Это совпадение! 💕"})
                
                action_name = "лайк" if action_type == 'like' else "дизлайк"
                return Response({"match": False, "created": created, "message": f"{action_name} отправлен"})
                
        except (DatabaseError, IntegrityError) as e:
            return Response(
                {"error": "Ошибка базы данных. Попробуйте еще раз."}, 
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        except Exception as e:
            return Response(
                {"error": "Произошла непредвиденная ошибка"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def my_likes(self, request):
        """Список пользователей, которых я лайкнул"""
        try:
            liked_users = UserInteraction.objects.filter(
                from_user=request.user, 
                action='like'
            ).select_related('to_user')
            serializer = self.get_serializer(liked_users, many=True)
            return Response(serializer.data)
        except DatabaseError:
            return Response(
                {"error": "Не удалось загрузить список лайков"}, 
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

    @action(detail=False, methods=['get'])
    def my_dislikes(self, request):
        """Список пользователей, которых я дизлайкнул"""
        try:
            disliked_users = UserInteraction.objects.filter(
                from_user=request.user, 
                action='dislike'
            ).select_related('to_user')
            serializer = self.get_serializer(disliked_users, many=True)
            return Response(serializer.data)
        except DatabaseError:
            return Response(
                {"error": "Не удалось загрузить список дизлайков"}, 
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

    @action(detail=False, methods=['get'])
    def liked_me(self, request):
        """Список пользователей, которые лайкнули меня"""
        try:
            liked_me = UserInteraction.objects.filter(
                to_user=request.user, 
                action='like'
            ).select_related('from_user')
            serializer = self.get_serializer(liked_me, many=True)
            return Response(serializer.data)
        except DatabaseError:
            return Response(
                {"error": "Не удалось загрузить список пользователей, которые вас лайкнули"}, 
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
    
    @action(detail=False, methods=['post'])
    def view_profile(self, request):
        """Зафиксировать просмотр профиля"""
        to_user_id = request.data.get('to_user_id')
        if not to_user_id:
            return Response({"error": "ID пользователя обязателен"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Создаем запись о просмотре
            UserInteraction.objects.get_or_create(
                from_user=request.user,
                to_user_id=to_user_id,
                action='view'
            )
            return Response({"message": "Просмотр профиля записан"})
            
        except (DatabaseError, IntegrityError):
            return Response(
                {"error": "Не удалось записать просмотр профиля"}, 
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

    @action(detail=False, methods=['get'])
    def view_history(self, request):
        """История просмотренных мной профилей"""
        try:
            viewed_profiles = UserInteraction.objects.filter(
                from_user=request.user,
                action='view'
            ).select_related('to_user').order_by('-created_at')
            serializer = self.get_serializer(viewed_profiles, many=True)
            return Response(serializer.data)
        except DatabaseError:
            return Response(
                {"error": "Не удалось загрузить историю просмотров"}, 
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
    
    @action(detail=False, methods=['get'])
    def matches(self, request):
        """Список моих совпадений (взаимные лайки)"""
        try:
            user_matches = Match.objects.filter(
                is_active=True
            ).filter(
                models.Q(user1=request.user) | models.Q(user2=request.user)
            ).select_related('user1', 'user2')
            
            matches_data = []
            for match in user_matches:
                other_user = match.user2 if match.user1 == request.user else match.user1
                matches_data.append({
                    'match_id': match.id,
                    'user': {
                        'id': other_user.id,
                        'email': other_user.email,
                        'first_name': other_user.first_name,
                        'last_name': other_user.last_name
                    },
                    'created_at': match.created_at
                })
            
            return Response(matches_data)
        except DatabaseError:
            return Response(
                {"error": "Не удалось загрузить список совпадений"}, 
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
    
    @action(detail=False, methods=['post'])
    def invite_date(self, request):
        """Отправить приглашение на свидание"""
        match_id = request.data.get('match_id')
        message = request.data.get('message', '')
        
        if not match_id:
            return Response({"error": "ID совпадения обязателен"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            match = Match.objects.get(id=match_id, is_active=True)
            # Проверяем что пользователь участник мэтча
            if request.user not in [match.user1, match.user2]:
                return Response({"error": "Вы не участник этого совпадения"}, status=status.HTTP_403_FORBIDDEN)
            
            # Создаем приглашение
            invitation = DateInvitation.objects.create(
                match=match,
                invited_by=request.user,
                message=message
            )
            
            return Response({
                "invitation_id": invitation.id,
                "message": "Приглашение на свидание отправлено"
            })
            
        except Match.DoesNotExist:
            return Response({"error": "Совпадение не найдено"}, status=status.HTTP_404_NOT_FOUND)
        except (DatabaseError, IntegrityError):
            return Response(
                {"error": "Не удалось отправить приглашение"}, 
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )