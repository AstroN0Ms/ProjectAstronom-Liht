

from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Расширенная модель пользователя с игровыми полями"""
    
    THEME_CHOICES = [
        ('classic-rpg', 'Classic RPG'),
        ('dark-fantasy', 'Dark Fantasy'),
        ('cyberpunk', 'Cyberpunk'),
        ('anime', 'Anime'),
    ]
    
    level = models.IntegerField(default=1)
    current_xp = models.IntegerField(default=0)
    total_xp = models.IntegerField(default=0)
    coins = models.IntegerField(default=0)
    selected_theme = models.CharField(
        max_length=20, 
        choices=THEME_CHOICES, 
        default='classic-rpg'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    def xp_for_next_level(self):
        """XP нужный для следующего уровня"""
        return self.level * 100
    
    def add_xp(self, amount):
        """Добавляет XP и проверяет повышение уровня"""
        self.current_xp += amount
        self.total_xp += amount
        
        while self.current_xp >= self.xp_for_next_level():
            self.current_xp -= self.xp_for_next_level()
            self.level += 1
        
        self.save()
        return self.level
    
    def add_coins(self, amount):
        """Добавляет монеты"""
        self.coins += amount
        self.save()
    
    def spend_coins(self, amount):
        """Тратит монеты, возвращает True если хватило"""
        if self.coins >= amount:
            self.coins -= amount
            self.save()
            return True
        return False
    
    def __str__(self):
        return f"{self.username} (Lv.{self.level})"
    
class Quest(models.Model):
    """Модель квеста (задачи)"""
    
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
        ('boss', 'Boss'),
    ]
    
    REWARDS = {
        'easy': {'xp': 20, 'coins': 10},
        'medium': {'xp': 50, 'coins': 25},
        'hard': {'xp': 100, 'coins': 50},
        'boss': {'xp': 150, 'coins': 100},
    }
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quests')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='easy')
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    @property
    def xp_reward(self):
        return self.REWARDS[self.difficulty]['xp']
    
    @property
    def coin_reward(self):
        return self.REWARDS[self.difficulty]['coins']
    
    def complete(self):
        """Выполняет квест и начисляет награды"""
        from django.utils import timezone
        
        if not self.is_completed:
            self.is_completed = True
            self.completed_at = timezone.now()
            self.save()
            
            self.user.add_xp(self.xp_reward)
            self.user.add_coins(self.coin_reward)
            
            return {
                'xp_earned': self.xp_reward,
                'coins_earned': self.coin_reward,
                'new_level': self.user.level,
                'current_xp': self.user.current_xp,
                'total_coins': self.user.coins,
            }
        return None
    
    def __str__(self):
        status = "✅" if self.is_completed else "⬜"
        return f"{status} {self.title} ({self.difficulty})"
    
    class Meta:
        ordering = ['-created_at']


class Reward(models.Model):
    """Модель награды (поощрения)"""
    
    RARITY_CHOICES = [
        ('common', 'Common'),
        ('rare', 'Rare'),
        ('epic', 'Epic'),
        ('legendary', 'Legendary'),
    ]
    
    RARITY_PRICES = {
        'common': 50,
        'rare': 150,
        'epic': 300,
        'legendary': 500,
    }
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rewards')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    rarity = models.CharField(max_length=10, choices=RARITY_CHOICES, default='common')
    custom_price = models.IntegerField(blank=True, null=True)
    is_purchased = models.BooleanField(default=False)
    purchased_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    @property
    def price(self):
        if self.custom_price:
            return self.custom_price
        return self.RARITY_PRICES[self.rarity]
    
    def purchase(self):
        """Покупает награду"""
        from django.utils import timezone
        
        if not self.is_purchased:
            if self.user.spend_coins(self.price):
                self.is_purchased = True
                self.purchased_at = timezone.now()
                self.save()
                return {'success': True, 'remaining_coins': self.user.coins}
            return {'success': False, 'error': 'Недостаточно монет', 'need': self.price, 'have': self.user.coins}
        return {'success': False, 'error': 'Уже куплено'}
    
    def __str__(self):
        status = "🎁" if self.is_purchased else "🔒"
        return f"{status} {self.name} ({self.rarity})"
    
    class Meta:
        ordering = ['-created_at']


class Achievement(models.Model):
    """Модель достижения"""
    
    CONDITION_TYPES = [
        ('quests_completed', 'Выполнено квестов'),
        ('boss_completed', 'Убито боссов'),
        ('level_reached', 'Достигнут уровень'),
        ('coins_earned', 'Заработано монет'),
        ('rewards_purchased', 'Куплено наград'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=10, default='🏆')
    condition_type = models.CharField(max_length=20, choices=CONDITION_TYPES)
    condition_value = models.IntegerField()
    
    def __str__(self):
        return f"{self.icon} {self.name}"


class UserAchievement(models.Model):
    """Связь пользователь-достижение"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    unlocked_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'achievement']
    
    def __str__(self):
        return f"{self.user.username} - {self.achievement.name}"