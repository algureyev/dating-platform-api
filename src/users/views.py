from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
import random
from .models import User
from .serializers import UserSerializer
from .filters import UserFilter


class UserViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        return User.objects.all().prefetch_related('photos')
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_class = UserFilter
    
    @action(detail=False, methods=['get'])
    def random_profile(self, request):
        """Возвращает случайный профиль с учетом фильтров"""
        filtered_users = UserFilter(request.GET, queryset=User.objects.all()).qs
        if filtered_users.exists():
            random_user = random.choice(list(filtered_users))
            serializer = self.get_serializer(random_user)
            return Response(serializer.data)
        return Response({"detail": "No users found matching filters"}, status=404)