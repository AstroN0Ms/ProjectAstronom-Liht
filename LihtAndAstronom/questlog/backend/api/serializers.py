

from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Quest, Reward, Achievement, UserAchievement

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    xp_for_next_level = serializers.ReadOnlyField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'level', 'current_xp', 
            'total_xp', 'xp_for_next_level', 'coins', 'selected_theme', 'created_at'
        ]
        read_only_fields = ['id', 'level', 'current_xp', 'total_xp', 'coins', 'created_at']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    password2 = serializers.CharField(write_only=True, min_length=6)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2']
    
    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({'password': 'Пароли не совпадают'})
        return data
    
    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        return user


class QuestSerializer(serializers.ModelSerializer):
    xp_reward = serializers.ReadOnlyField()
    coin_reward = serializers.ReadOnlyField()
    
    class Meta:
        model = Quest
        fields = [
            'id', 'title', 'description', 'difficulty', 
            'xp_reward', 'coin_reward', 'is_completed', 
            'completed_at', 'created_at'
        ]
        read_only_fields = ['id', 'is_completed', 'completed_at', 'created_at']


class RewardSerializer(serializers.ModelSerializer):
    price = serializers.ReadOnlyField()
    can_afford = serializers.SerializerMethodField()
    
    class Meta:
        model = Reward
        fields = [
            'id', 'name', 'description', 'rarity', 'custom_price',
            'price', 'is_purchased', 'purchased_at', 'created_at', 'can_afford'
        ]
        read_only_fields = ['id', 'is_purchased', 'purchased_at', 'created_at']
    
    def get_can_afford(self, obj):
        return obj.user.coins >= obj.price


class AchievementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Achievement
        fields = ['id', 'name', 'description', 'icon', 'condition_type', 'condition_value']


class UserAchievementSerializer(serializers.ModelSerializer):
    achievement = AchievementSerializer(read_only=True)
    
    class Meta:
        model = UserAchievement
        fields = ['id', 'achievement', 'unlocked_at']