from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from .models import (
    User,
    DonationItem,
    PlayerDonation,
    Role,
    Review,
    BugReport
)

class UserSerializer(serializers.ModelSerializer):
    """Сериализатор для модели пользователя"""
    role_name = serializers.CharField(source='role.name', read_only=True)
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'phone', 'balance', 'role', 'role_name', 'date_joined', 'password']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        return super().create(validated_data)

class DonationItemSerializer(serializers.ModelSerializer):
    """Сериализатор для донат предметов и проходок"""
    class Meta:
        model = DonationItem
        fields = '__all__'

class PlayerDonationSerializer(serializers.ModelSerializer):
    """Сериализатор для покупок пользователей"""
    player_username = serializers.CharField(source='player.username', read_only=True)
    item_name = serializers.CharField(source='item.name', read_only=True)

    class Meta:
        model = PlayerDonation
        fields = '__all__'

class RoleSerializer(serializers.ModelSerializer):
    """Сериализатор для ролей пользователей"""
    class Meta:
        model = Role
        fields = '__all__'

class ReviewSerializer(serializers.ModelSerializer):
    """Сериализатор для отзывов"""
    author_username = serializers.CharField(source='author.username', read_only=True)

    class Meta:
        model = Review
        fields = '__all__'

class BugReportSerializer(serializers.ModelSerializer):
    """Сериализатор для сообщений об ошибках"""
    reporter_username = serializers.CharField(source='reporter.username', read_only=True)

    class Meta:
        model = BugReport
        fields = '__all__'
