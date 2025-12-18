from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .views import (
    PlayerViewSet,
    DonationItemViewSet,
    PlayerDonationViewSet
)

router = DefaultRouter()
router.register(r'players', PlayerViewSet)
router.register(r'donation-items', DonationItemViewSet)
router.register(r'player-donations', PlayerDonationViewSet)

# Веб-маршруты
web_patterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.player_profile, name='player_profile'),
    path('top-up-balance/', views.top_up_balance, name='top_up_balance'),
    path('buy-item/', views.buy_donation_item, name='buy_item'),
    path('reviews/', views.reviews, name='reviews'),
    path('bug-reports/', views.bug_reports, name='bug_reports'),
    path('bug-reports/<int:bug_report_id>/respond/', views.respond_to_bug_report, name='respond_to_bug_report'),
    path('bug-reports/<int:bug_report_id>/status/', views.update_bug_report_status, name='update_bug_report_status'),
    path('players/', views.player_list, name='player_list'),
    path('players/<int:pk>/', views.player_detail, name='player_detail'),
    path('donation-items/', views.donation_items_list, name='donation_items_list'),
    path('shop/', views.user_donation_items, name='user_donation_items'),
    path('rules/', views.rules, name='rules'),
    path('send-chat-message/', views.send_chat_message, name='send_chat_message'),
    path('chat-history/<str:chat_type>/', views.chat_history, name='chat_history'),
]

# API маршруты
api_patterns = [
    path('', include(router.urls)),
]

urlpatterns = web_patterns + [
    path('api/v1/', include(api_patterns)),
]