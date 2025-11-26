from rest_framework import serializers
from .models import User, UserPhoto

class UserPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPhoto
        fields = ['id', 'photo', 'is_main', 'uploaded_at']

class UserSerializer(serializers.ModelSerializer):
    photos = UserPhotoSerializer(many=True, read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'middle_name', 
                 'gender', 'age', 'city', 'hobbies', 'status', 'likes_count', 
                 'is_private', 'photos']