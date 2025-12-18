from django import template
from mc_api.models import PlayerDonation

register = template.Library()

@register.filter(name='has_role')
def has_role(user, role_name):
    """Проверяет, имеет ли пользователь указанную роль"""
    return user.role and user.role.name == role_name

@register.filter(name='is_manager')
def is_manager(user):
    """Проверяет, является ли пользователь менеджером"""
    return user.is_manager

@register.filter(name='is_admin')
def is_admin(user):
    """Проверяет, является ли пользователь администратором"""
    return user.is_authenticated and (user.is_superuser or user.is_staff)