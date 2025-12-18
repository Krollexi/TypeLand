from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
import re
from .models import User, Review, BugReport

class CustomUserCreationForm(UserCreationForm):
    """Форма регистрации нового пользователя"""
    phone = forms.CharField(
        max_length=15,
        required=True,
        label="Номер телефона",
        help_text="Введите номер телефона без +7 (например: 9999999999)"
    )

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
            "password1",
            "password2"
        )

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        # Удаляем +7 если присутствует
        if phone.startswith('+7'):
            phone = phone[2:]
        # Проверка формата телефона: только цифры, 10 символов
        if not re.match(r'^\d{10}$', phone):
            raise ValidationError('Номер телефона должен содержать 10 цифр')
        return phone

    def save(self, commit=True):
        user = super().save(commit=False)
        user.phone = self.cleaned_data['phone']
        if commit:
            user.save()  # Роль "Игрок" будет установлена автоматически в модели User
        return user

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['title', 'content', 'rating']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Краткий заголовок отзыва'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Поделитесь своими впечатлениями о сервере...'
            }),
            'rating': forms.Select(attrs={
                'class': 'form-select'
            })
        }

class BugReportForm(forms.ModelForm):
    class Meta:
        model = BugReport
        fields = ['title', 'description', 'severity']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Краткое описание проблемы'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Подробно опишите проблему, шаги для воспроизведения...'
            }),
            'severity': forms.Select(attrs={
                'class': 'form-select'
            })
        }

class UserProfileForm(forms.ModelForm):
    """Форма редактирования профиля пользователя"""
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control minecraft-input',
                'placeholder': 'Имя пользователя'
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control minecraft-input',
                'placeholder': 'Имя'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control minecraft-input',
                'placeholder': 'Фамилия'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control minecraft-input',
                'placeholder': 'Email'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control minecraft-input',
                'placeholder': '+79999999999'
            })
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            # Удаляем +7 если присутствует
            if phone.startswith('+7'):
                phone = phone[2:]
            # Проверка формата телефона: только цифры, 10 символов
            if not re.match(r'^\d{10}$', phone):
                raise ValidationError('Номер телефона должен содержать 10 цифр')
        return phone