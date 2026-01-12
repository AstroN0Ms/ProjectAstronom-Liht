
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Quest, Reward, Achievement, UserAchievement


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'level', 'coins', 'selected_theme']
    fieldsets = UserAdmin.fieldsets + (
        ('Игровые данные', {'fields': ('level', 'current_xp', 'total_xp', 'coins', 'selected_theme')}),
    )


@admin.register(Quest)
class QuestAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'difficulty', 'is_completed', 'created_at']


@admin.register(Reward)
class RewardAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'rarity', 'price', 'is_purchased']


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'condition_type', 'condition_value']


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ['user', 'achievement', 'unlocked_at']