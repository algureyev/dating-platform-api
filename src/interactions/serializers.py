from rest_framework import serializers
from .models import UserInteraction, Match, DateInvitation

class UserInteractionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserInteraction
        fields = ['id', 'from_user', 'to_user', 'action', 'created_at']