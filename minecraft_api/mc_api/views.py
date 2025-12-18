from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import logout
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.db import models
import json
from decimal import Decimal
from rest_framework import viewsets
from .models import (
    User,
    Role,
    DonationItem,
    PlayerDonation,
    Review,
    BugReport,
    ChatMessage
)
from .forms import CustomUserCreationForm, ReviewForm, BugReportForm, UserProfileForm
from .serializers import (
    UserSerializer,
    DonationItemSerializer,
    PlayerDonationSerializer
)

# Веб-представления
def home(request):
    """Главная страница для пользователей"""
    if request.user.is_authenticated:
        # Менеджеры видят dashboard, обычные игроки - home
        if request.user.is_manager:
            return redirect('dashboard')

        # Для обычных игроков контекст без специальных проверок
        context = {}
        return render(request, 'home.html', context)

    return render(request, 'home.html')

@login_required
def dashboard(request):
    """Главная страница дашборда - только для менеджеров"""
    if not request.user.is_manager:
        from django.http import Http404
        raise Http404("Доступ запрещен")

    total_players = User.objects.count()
    total_donations = PlayerDonation.objects.count()
    total_balance = sum(player.balance for player in User.objects.all())

    recent_players = User.objects.all().order_by('-date_joined')[:5]
    recent_donations = PlayerDonation.objects.all().order_by('-purchased_at')[:5]

    # Получаем последние сообщения об ошибках для управления
    recent_bug_reports = BugReport.objects.all().order_by('-created_at')[:5]

    context = {
        'total_players': total_players,
        'total_donations': total_donations,
        'total_balance': total_balance,
        'recent_players': recent_players,
        'recent_donations': recent_donations,
        'recent_bug_reports': recent_bug_reports,
    }
    return render(request, 'dashboard.html', context)

@login_required
def player_profile(request):
    """Отображение профиля текущего пользователя"""
    # Получаем активные покупки пользователя
    active_donations = request.user.donations.filter(is_active=True)
    # Получаем историю всех покупок
    purchase_history = request.user.purchase_history

    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль успешно обновлен!')
            return redirect('player_profile')
        else:
            messages.error(request, 'Ошибка при обновлении профиля. Проверьте введенные данные.')
    else:
        form = UserProfileForm(instance=request.user)

    context = {
        'user': request.user,
        'player': request.user,  # Для обратной совместимости
        'donations': active_donations,
        'purchase_history': purchase_history,
        'form': form,
    }
    return render(request, 'players/profile.html', context)



@login_required
def reviews(request):
    """Отображение страницы отзывов и обработка новых отзывов"""
    reviews_list = Review.objects.all()
    form = ReviewForm()

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.author = request.user
            review.save()
            messages.success(request, 'Спасибо за отзыв! Он опубликован.')
            return redirect('reviews')

    context = {
        'reviews': reviews_list,
        'form': form,
    }
    return render(request, 'reviews.html', context)

@login_required
def bug_reports(request):
    """Отображение сообщений об ошибках и создание новых"""
    is_manager = request.user.is_manager

    if is_manager:
        # Менеджер видит все сообщения об ошибках
        bug_reports_list = BugReport.objects.all()
    else:
        # Игрок видит только свои сообщения
        bug_reports_list = BugReport.objects.filter(reporter=request.user)

    form = BugReportForm()

    if request.method == 'POST':
        form = BugReportForm(request.POST)
        if form.is_valid():
            bug_report = form.save(commit=False)
            bug_report.reporter = request.user
            bug_report.save()
            messages.success(request, 'Спасибо за сообщение! Мы рассмотрим проблему.')
            return redirect('bug_reports')

    context = {
        'bug_reports': bug_reports_list,
        'form': form,
        'is_admin': is_manager,
    }
    return render(request, 'bug_reports.html', context)

@login_required
@require_POST
def respond_to_bug_report(request, bug_report_id):
    """Ответ менеджера на сообщение об ошибке"""
    if not request.user.is_manager:
        return JsonResponse({
            'success': False,
            'message': 'Доступ запрещен'
        })

    try:
        bug_report = get_object_or_404(BugReport, id=bug_report_id)
        data = json.loads(request.body)
        response_text = data.get('response', '').strip()

        if not response_text:
            return JsonResponse({
                'success': False,
                'message': 'Ответ не может быть пустым'
            })

        # Обновляем сообщение об ошибке
        bug_report.manager_response = response_text
        bug_report.responded_by = request.user
        bug_report.responded_at = models.functions.Now()
        bug_report.status = 'resolved'  # Автоматически меняем статус на "решена"
        bug_report.save()

        return JsonResponse({
            'success': True,
            'message': 'Ответ отправлен',
            'response': response_text,
            'responded_by': request.user.username,
            'responded_at': bug_report.responded_at.strftime('%d.%m.%Y %H:%M')
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Ошибка при отправке ответа: {str(e)}'
        })

@login_required
@require_POST
def update_bug_report_status(request, bug_report_id):
    """Изменение статуса сообщения об ошибке"""
    if not request.user.is_manager:
        return JsonResponse({
            'success': False,
            'message': 'Доступ запрещен'
        })

    try:
        bug_report = get_object_or_404(BugReport, id=bug_report_id)
        data = json.loads(request.body)
        new_status = data.get('status')

        if new_status not in ['open', 'in_progress', 'resolved', 'closed']:
            return JsonResponse({
                'success': False,
                'message': 'Неверный статус'
            })

        bug_report.status = new_status
        bug_report.save()

        return JsonResponse({
            'success': True,
            'message': 'Статус обновлен',
            'new_status': new_status,
            'status_display': bug_report.get_status_display()
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Ошибка при обновлении статуса: {str(e)}'
        })



@login_required
@require_POST
def top_up_balance(request):
    """Пополнение баланса игрока донат валютой"""
    try:
        data = json.loads(request.body)
        amount = Decimal(str(data.get('amount', 0)))

        if amount <= 0:
            return JsonResponse({
                'success': False,
                'message': 'Некорректная сумма'
            })

        player = request.user
        player.balance += amount
        player.save()

        return JsonResponse({
            'success': True,
            'message': f'Баланс успешно пополнен на {amount} руб.',
            'new_balance': float(player.balance)
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Ошибка при пополнении: {str(e)}'
        })

@login_required
@require_POST
def buy_donation_item(request):
    """Покупка донат предмета или проходки"""
    try:
        data = json.loads(request.body)
        item_id = int(data.get('item_id', 0))

        item = DonationItem.objects.get(id=item_id, is_available=True)
        player = request.user

        # Проверяем, не куплен ли уже этот предмет
        if player.donations.filter(item=item, is_active=True).exists():
            return JsonResponse({
                'success': False,
                'message': f'Предмет "{item.name}" уже куплен и активен'
            })

        # Проверяем баланс
        if player.balance < item.price:
            return JsonResponse({
                'success': False,
                'message': 'Недостаточно средств на балансе'
            })

        # Снимаем деньги и создаем покупку
        player.balance -= item.price
        player.save()

        PlayerDonation.objects.create(
            player=player,
            item=item
        )

        return JsonResponse({
            'success': True,
            'message': f'Предмет "{item.name}" успешно куплен!',
            'new_balance': float(player.balance)
        })

    except DonationItem.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Предмет не найден или недоступен'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Ошибка при покупке: {str(e)}'
        })

@login_required
def player_list(request):
    """Список пользователей"""
    players = User.objects.all()
    roles = Role.objects.all()
    return render(request, 'players/list.html', {'players': players, 'roles': roles})

@login_required
def player_detail(request, pk):
    """Отображение детальной информации о пользователе для администраторов"""
    player = get_object_or_404(User, pk=pk)
    donations = player.donations.all()  # Включает и предметы и проходки

    return render(request, 'players/detail.html', {
        'player': player,
        'donations': donations,
    })

@login_required
def donation_items_list(request):
    """Список донатных предметов"""
    items = DonationItem.objects.all()
    return render(request, 'donation_items/list.html', {'items': items})

def user_donation_items(request):
    """Страница донатных предметов для пользователей"""
    items = DonationItem.objects.filter(is_available=True)
    return render(request, 'donation_items/user_list.html', {'items': items})

@login_required
def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.success(request, 'Вы успешно вышли из системы.')
    return redirect('login')

def rules(request):
    """Страница правил сервера"""
    return render(request, 'rules.html')

def register(request):
    """Регистрация нового пользователя"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Аккаунт создан успешно! Теперь вы можете войти.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'auth/register.html', {'form': form})

# API Views
class PlayerViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

class DonationItemViewSet(viewsets.ModelViewSet):
    queryset = DonationItem.objects.all()
    serializer_class = DonationItemSerializer

class PlayerDonationViewSet(viewsets.ModelViewSet):
    queryset = PlayerDonation.objects.all()
    serializer_class = PlayerDonationSerializer

@login_required
@require_POST
def send_chat_message(request):
    """Отправка сообщения в чат"""
    try:
        # Проверяем, что пользователь не бот
        if request.user.is_bot or request.user.username == 'Игрок4':
            return JsonResponse({
                'success': False,
                'message': 'Боты не могут отправлять сообщения'
            })

        data = json.loads(request.body)
        chat_type = data.get('chat_type')
        message = data.get('message', '').strip()

        if not message:
            return JsonResponse({
                'success': False,
                'message': 'Сообщение не может быть пустым'
            })

        if chat_type not in ['players', 'manager', 'private']:
            return JsonResponse({
                'success': False,
                'message': 'Неверный тип чата'
            })

        # Создаем сообщение
        chat_message = ChatMessage.objects.create(
            chat_type=chat_type,
            message=message,
            author=request.user,
            is_from_admin=request.user.is_manager
        )

        return JsonResponse({
            'success': True,
            'message': 'Сообщение отправлено',
            'message_id': chat_message.id
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Ошибка при отправке сообщения: {str(e)}'
        })

@login_required
def chat_history(request, chat_type):
    """Получение истории чата"""
    try:
        if chat_type not in ['players', 'manager', 'private']:
            return JsonResponse({
                'success': False,
                'message': 'Неверный тип чата'
            })

        # Получаем сообщения в зависимости от типа чата, исключая сообщения от ботов
        if chat_type == 'players':
            # Все сообщения для игроков
            messages = ChatMessage.objects.filter(chat_type='players').exclude(author__is_bot=True).exclude(author__username='Игрок4').order_by('created_at')
        elif chat_type == 'manager':
            # Сообщения для менеджеров (только менеджеры могут видеть)
            if not request.user.is_manager:
                return JsonResponse({
                    'success': False,
                    'message': 'Доступ запрещен'
                })
            messages = ChatMessage.objects.filter(chat_type='manager').exclude(author__is_bot=True).exclude(author__username='Игрок4').order_by('created_at')
        elif chat_type == 'private':
            # Личные сообщения для текущего пользователя
            messages = ChatMessage.objects.filter(
                chat_type='private',
                recipient=request.user
            ).exclude(author__is_bot=True).exclude(author__username='Игрок4').order_by('created_at')

        # Форматируем сообщения
        message_list = []
        for msg in messages:
            author_name = msg.author.username
            if msg.is_from_admin and msg.author.is_manager:
                author_name += ' (менеджер)'

            message_list.append({
                'id': msg.id,
                'author': author_name,
                'message': msg.message,
                'created_at': msg.created_at.isoformat(),
                'is_from_admin': msg.is_from_admin
            })

        return JsonResponse({
            'success': True,
            'messages': message_list
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Ошибка при загрузке истории: {str(e)}'
        })
