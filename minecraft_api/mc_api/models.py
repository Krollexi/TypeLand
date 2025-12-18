from django.db import models
from django.contrib.auth.models import AbstractUser

class Role(models.Model):
    """
    Модель для определения ролей пользователей в системе Minecraft сервера.
    """
    name = models.CharField(
        max_length=50,
        unique=True,
        help_text="Уникальное название роли (Игрок, Менеджер)"
    )
    description = models.TextField(
        blank=True,
        help_text="Подробное описание роли и её прав"
    )

    class Meta:
        verbose_name = "Роль пользователя"
        verbose_name_plural = "Роли пользователей"

    def __str__(self):
        return self.name

class User(AbstractUser):

    # Контактная информация
    phone = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        help_text="Номер телефона пользователя (без +7)"
    )

    # Игровая экономика
    balance = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text="Баланс пользователя в рублях для донат покупок"
    )

    # Система ролей
    role = models.ForeignKey(
        Role,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Роль пользователя определяющая права доступа"
    )

    # Флаг бота
    is_bot = models.BooleanField(
        default=False,
        help_text="Является ли пользователь ботом"
    )

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return f"{self.username} ({self.get_full_name() or 'Пользователь'})"

    def get_full_name(self):
       
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name if full_name else self.username

    def get_short_name(self):

        return self.first_name or self.username

    def save(self, *args, **kwargs):

        if not self.role_id:
            player_role, created = Role.objects.get_or_create(
                name='Игрок',
                defaults={'description': 'Обычный игрок сервера'}
            )
            self.role = player_role
        super().save(*args, **kwargs)

    @property
    def is_manager(self):

        return self.role and self.role.name == 'Менеджер'

    @property
    def is_player(self):

        return self.role and self.role.name == 'Игрок'

    @property
    def purchase_history(self):
 
        return self.donations.all().order_by('-purchased_at')

class DonationItem(models.Model):

    name = models.CharField(
        max_length=200,
        help_text="Название предмета или услуги"
    )
    description = models.TextField(
        help_text="Подробное описание предмета"
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Цена в рублях"
    )
    image = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        help_text="Путь к изображению"
    )
    name_color = models.CharField(
        max_length=7,
        default='#ffffff',
        help_text="Цвет названия предмета (hex, например #ff0000)"
    )
    is_available = models.BooleanField(
        default=True,
        help_text="Доступен ли предмет для покупки"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Дата создания предмета"
    )

    class Meta:
        verbose_name = "Донат предмет"
        verbose_name_plural = "Донат предметы"
        ordering = ['name']

    def __str__(self):
        return self.name

class PlayerDonation(models.Model):
    """Модель покупки донат предмета пользователем"""
    player = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='donations',
        help_text="Пользователь, совершивший покупку"
    )
    item = models.ForeignKey(
        DonationItem,
        on_delete=models.CASCADE,
        help_text="Купленный предмет"
    )
    purchased_at = models.DateTimeField(auto_now_add=True, help_text="Время покупки")
    is_active = models.BooleanField(default=True, help_text="Активна ли покупка")

    class Meta:
        verbose_name = "Покупка"
        verbose_name_plural = "Покупки"
        ordering = ['-purchased_at']

    def __str__(self):
        return f"{self.player.username} - {self.item.name}"

class Review(models.Model):
    """Модель отзыва о сервере от пользователя"""
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews',
        help_text="Автор отзыва"
    )
    title = models.CharField(max_length=200, help_text="Заголовок отзыва")
    content = models.TextField(help_text="Текст отзыва")
    rating = models.IntegerField(
        choices=[(i, f"{i} звезд") for i in range(1, 6)],
        default=5,
        help_text="Рейтинг от 1 до 5 звезд"
    )
    created_at = models.DateTimeField(auto_now_add=True, help_text="Время создания отзыва")

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.author.username}: {self.title}"

class BugReport(models.Model):
    """Модель сообщения об ошибке или баге от пользователя"""
    reporter = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bug_reports',
        help_text="Пользователь, сообщивший об ошибке"
    )
    title = models.CharField(max_length=200, help_text="Заголовок сообщения об ошибке")
    description = models.TextField(help_text="Подробное описание ошибки")
    severity = models.CharField(max_length=20, choices=[
        ('low', 'Низкая'),
        ('medium', 'Средняя'),
        ('high', 'Высокая'),
        ('critical', 'Критическая')
    ],
    default='medium',
    help_text="Уровень критичности ошибки"
    )
    status = models.CharField(max_length=20, choices=[
        ('open', 'Открыта'),
        ('in_progress', 'В работе'),
        ('resolved', 'Решена'),
        ('closed', 'Закрыта')
    ],
    default='open',
    help_text="Текущий статус обработки"
    )
    manager_response = models.TextField(blank=True, null=True, help_text="Ответ менеджера")
    responded_at = models.DateTimeField(blank=True, null=True, help_text="Время ответа менеджера")
    responded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='responded_bug_reports',
        help_text="Менеджер, ответивший на сообщение"
    )
    created_at = models.DateTimeField(auto_now_add=True, help_text="Время создания сообщения")
    updated_at = models.DateTimeField(auto_now=True, help_text="Время последнего обновления")

    class Meta:
        verbose_name = "Сообщение об ошибке"
        verbose_name_plural = "Сообщения об ошибках"
        ordering = ['-created_at']

    def __str__(self):
        return f"Баг: {self.title} от {self.reporter.username}"

class ChatMessage(models.Model):
    """Модель сообщения чата"""
    chat_type = models.CharField(
        max_length=20,
        choices=[
            ('manager', 'Чат с менеджером'),
            ('players', 'Чат с пользователями'),
            ('private', 'Личный чат с менеджером')
        ],
        help_text="Тип чата"
    )
    message = models.TextField(help_text="Текст сообщения")
    created_at = models.DateTimeField(auto_now_add=True, help_text="Время отправки сообщения")
    is_from_admin = models.BooleanField(default=False, help_text="Отправлено ли администратором")
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='chat_messages',
        help_text="Автор сообщения"
    )
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_messages',
        null=True,
        blank=True,
        help_text="Получатель (для личных сообщений)"
    )

    class Meta:
        verbose_name = "Сообщение чата"
        verbose_name_plural = "Сообщения чата"
        ordering = ['created_at']

    def __str__(self):
        return f"{self.author.username}: {self.message[:50]}"
