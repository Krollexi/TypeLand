from django.contrib import admin
from .models import (
    User,
    DonationItem,
    PlayerDonation,
    Role,
    Review,
    BugReport
)

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """Админка для управления ролями пользователей"""
    list_display = ('id', 'name', 'description')
    search_fields = ('name', 'description')

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """Админка для управления пользователями"""
    list_display = ('username', 'email', 'phone', 'balance', 'role', 'is_active')
    list_filter = ('is_active', 'role')
    search_fields = ('username', 'email', 'phone')
    ordering = ('username',)

@admin.register(DonationItem)
class DonationItemAdmin(admin.ModelAdmin):
    """Админка для управления донат предметами"""
    list_display = (
        'name',
        'price',
        'image',
        'name_color',
        'is_available',
        'created_at'
    )
    list_filter = ('is_available',)
    search_fields = ('name', 'description')

@admin.register(PlayerDonation)
class PlayerDonationAdmin(admin.ModelAdmin):
    """Админка для просмотра покупок игроков"""
    list_display = ('player', 'item', 'purchased_at', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('player__username', 'item__name')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Админка для модерации отзывов"""
    list_display = ('author', 'title', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('author__username', 'title', 'content')

@admin.register(BugReport)
class BugReportAdmin(admin.ModelAdmin):
    """Админка для обработки сообщений об ошибках"""
    list_display = ('reporter', 'title', 'severity', 'status', 'manager_response', 'responded_at', 'responded_by', 'created_at')
    list_filter = ('severity', 'status', 'responded_by')
    search_fields = ('reporter__username', 'title', 'description', 'manager_response')
    list_editable = ('status', 'manager_response')
    readonly_fields = ('reporter', 'title', 'description', 'severity', 'created_at', 'updated_at')

    def save_model(self, request, obj, form, change):
        if obj.manager_response and not obj.responded_by:
            obj.responded_by = request.user
            obj.responded_at = obj.updated_at  # or use timezone.now()
        super().save_model(request, obj, form, change)
