

from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import get_user_model

from .models import Quest, Reward, Achievement, UserAchievement
from .serializers import (
    UserSerializer, RegisterSerializer, QuestSerializer,
    RewardSerializer, AchievementSerializer, UserAchievementSerializer
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """Регистрация нового пользователя"""
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            'message': 'Регистрация успешна!',
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)


class ProfileView(generics.RetrieveUpdateAPIView):
    """Профиль текущего пользователя"""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        return self.request.user


class QuestViewSet(viewsets.ModelViewSet):
    """CRUD для квестов"""
    serializer_class = QuestSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Quest.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Выполнить квест"""
        quest = self.get_object()
        
        if quest.is_completed:
            return Response({'error': 'Квест уже выполнен!'}, status=status.HTTP_400_BAD_REQUEST)
        
        result = quest.complete()
        self.check_achievements(request.user)
        
        return Response({
            'message': f'Квест "{quest.title}" выполнен!',
            'rewards': result,
            'user': UserSerializer(request.user).data
        })
    
    def check_achievements(self, user):
        """Проверяет и выдаёт достижения"""
        completed_quests = Quest.objects.filter(user=user, is_completed=True).count()
        completed_bosses = Quest.objects.filter(user=user, is_completed=True, difficulty='boss').count()
        
        for achievement in Achievement.objects.all():
            if UserAchievement.objects.filter(user=user, achievement=achievement).exists():
                continue
            
            earned = False
            if achievement.condition_type == 'quests_completed':
                earned = completed_quests >= achievement.condition_value
            elif achievement.condition_type == 'boss_completed':
                earned = completed_bosses >= achievement.condition_value
            elif achievement.condition_type == 'level_reached':
                earned = user.level >= achievement.condition_value
            
            if earned:
                UserAchievement.objects.create(user=user, achievement=achievement)


class RewardViewSet(viewsets.ModelViewSet):
    """CRUD для наград"""
    serializer_class = RewardSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Reward.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def purchase(self, request, pk=None):
        """Купить награду"""
        reward = self.get_object()
        
        if reward.is_purchased:
            return Response({'error': 'Награда уже куплена!'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Проверяем, хватает ли монет
        if request.user.coins < reward.price:
            return Response({
                'error': 'Недостаточно монет',
                'need': reward.price,
                'have': request.user.coins
            }, status=status.HTTP_400_BAD_REQUEST)
        
        result = reward.purchase()
        
        if result['success']:
            # Обновляем объект из базы
            reward.refresh_from_db()
            request.user.refresh_from_db()
            
            return Response({
                'message': f'Награда "{reward.name}" куплена! 🎉',
                'remaining_coins': result['remaining_coins'],
                # ДОБАВЛЕНО: возвращаем обновлённую награду
                'reward': RewardSerializer(reward).data,
                'user': UserSerializer(request.user).data
            })
        return Response(result, status=status.HTTP_400_BAD_REQUEST)


class AchievementListView(generics.ListAPIView):
    queryset = Achievement.objects.all()
    serializer_class = AchievementSerializer
    permission_classes = [IsAuthenticated]


class MyAchievementsView(generics.ListAPIView):
    serializer_class = UserAchievementSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return UserAchievement.objects.filter(user=self.request.user)