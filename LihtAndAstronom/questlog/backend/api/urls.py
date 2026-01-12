
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (
    RegisterView, ProfileView, QuestViewSet, RewardViewSet,
    AchievementListView, MyAchievementsView
)

router = DefaultRouter()
router.register(r'quests', QuestViewSet, basename='quest')
router.register(r'rewards', RewardViewSet, basename='reward')

urlpatterns = [
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('achievements/', AchievementListView.as_view(), name='achievements'),
    path('my-achievements/', MyAchievementsView.as_view(), name='my-achievements'),
    path('', include(router.urls)),
]