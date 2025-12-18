// JavaScript для страницы профиля игрока

document.addEventListener('DOMContentLoaded', function() {
    // Инициализация модального окна пополнения баланса
    const topUpModal = new bootstrap.Modal(document.getElementById('topUpModal'));

    // Функции для работы с балансом
    window.showTopUpModal = function() {
        topUpModal.show();
    };

    window.topUpBalance = function(amount) {
        if (confirm(`Вы действительно хотите пополнить баланс на ${amount} руб.?`)) {
            // AJAX запрос на пополнение баланса
            fetch('/top-up-balance/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify({ amount: amount })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    alert(data.message);
                    updateBalanceDisplay(data.new_balance);
                    topUpModal.hide();
                } else {
                    alert(data.message);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Произошла ошибка при пополнении баланса');
            });
        }
    };

    window.topUpCustomAmount = function() {
        const customAmount = document.getElementById('customAmount').value;
        const amount = parseFloat(customAmount);

        if (!amount || amount < 10) {
            alert('Минимальная сумма пополнения - 10 руб.');
            return;
        }

        if (amount > 10000) {
            alert('Максимальная сумма пополнения - 10000 руб.');
            return;
        }

        topUpBalance(amount);
    };

    // Функции для покупки проходки
    window.buyBasicPass = function() {
        buyPass('basic', 100);
    };

    window.buyPremiumPass = function() {
        buyPass('premium', 500);
    };

    window.buyVipPass = function() {
        buyPass('vip', 1000);
    };

    function buyPass(passType, price) {
        if (confirm(`Вы действительно хотите купить ${passType} проходку за ${price} руб.?`)) {
            // AJAX запрос на покупку проходки
            fetch('/buy-pass/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify({
                    pass_type: passType,
                    price: price
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    alert(data.message);
                    updateBalanceDisplay(data.new_balance);
                    // Обновляем список проходок
                    location.reload();
                } else {
                    alert(data.message);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Произошла ошибка при покупке проходки');
            });
        }
    }

    // Анимации появления карточек
    const cards = document.querySelectorAll('.minecraft-card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';

        setTimeout(() => {
            card.style.transition = 'all 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });

    // Hover эффекты для карточек
    const passCards = document.querySelectorAll('.pass-card');
    const donationCards = document.querySelectorAll('.donation-card');

    [...passCards, ...donationCards].forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px) scale(1.02)';
        });

        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) scale(1)';
        });
    });

    // Форматирование чисел
    function formatCurrency(amount) {
        return new Intl.NumberFormat('ru-RU', {
            style: 'currency',
            currency: 'RUB',
            minimumFractionDigits: 0
        }).format(amount);
    }

    // Обновление отображения баланса
    function updateBalanceDisplay(newBalance) {
        const balanceElement = document.querySelector('.balance-amount .fs-3');
        if (balanceElement) {
            balanceElement.textContent = newBalance.toFixed(2);
        }
    }

    // Проверка на пустые списки
    function checkEmptyStates() {
        // Эта функция больше не нужна, так как теперь есть кнопки покупки
        // Но оставим для совместимости
    }

    // Инициализация
    // checkEmptyStates(); // Больше не нужна

    // Функция для получения CSRF токена
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // Функция для обновления отображения баланса
    function updateBalanceDisplay(newBalance) {
        const balanceElement = document.querySelector('.balance-amount .fs-3');
        if (balanceElement) {
            balanceElement.textContent = newBalance.toFixed(2);
        }
    }

    // Обработка ошибок
    window.addEventListener('error', function(e) {
        console.error('Произошла ошибка:', e.error);
        // В реальном приложении здесь можно отправить отчет об ошибке
    });

    // Service Worker для оффлайн функциональности (опционально)
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('/sw.js')
            .then(function(registration) {
                console.log('Service Worker зарегистрирован:', registration);
            })
            .catch(function(error) {
                console.log('Ошибка регистрации Service Worker:', error);
            });
    }
});