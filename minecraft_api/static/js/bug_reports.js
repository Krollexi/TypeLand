// JavaScript для страницы багрепортов

document.addEventListener('DOMContentLoaded', function() {
    const bugReportForm = document.getElementById('bugReportForm');

    if (bugReportForm) {
        bugReportForm.addEventListener('submit', function(e) {
            // Валидация формы
            const title = document.getElementById('id_title').value.trim();
            const description = document.getElementById('id_description').value.trim();

            if (!title) {
                e.preventDefault();
                alert('Пожалуйста, введите заголовок проблемы.');
                return;
            }

            if (!description) {
                e.preventDefault();
                alert('Пожалуйста, опишите проблему подробно.');
                return;
            }

            if (description.length < 20) {
                e.preventDefault();
                alert('Описание проблемы должно содержать минимум 20 символов.');
                return;
            }

            // Показываем индикатор загрузки
            const submitBtn = bugReportForm.querySelector('button[type="submit"]');
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Отправка...';
        });
    }

    // Анимация появления багрепортов
    const bugCards = document.querySelectorAll('.minecraft-card');
    bugCards.forEach((card, index) => {
        if (index > 0) { // Пропускаем форму
            card.style.opacity = '0';
            card.style.transform = 'translateY(20px)';

            setTimeout(() => {
                card.style.transition = 'all 0.5s ease';
                card.style.opacity = '1';
                card.style.transform = 'translateY(0)';
            }, index * 100);
        }
    });

    // Обработка изменения серьезности
    const severitySelect = document.getElementById('id_severity');
    if (severitySelect) {
        severitySelect.addEventListener('change', function() {
            const severity = this.value;
            let color = '#6c757d'; // default

            switch(severity) {
                case 'low':
                    color = '#28a745';
                    break;
                case 'medium':
                    color = '#ffc107';
                    break;
                case 'high':
                    color = '#fd7e14';
                    break;
                case 'critical':
                    color = '#dc3545';
                    break;
            }

            this.style.borderColor = color;
            this.style.boxShadow = `0 0 0 0.2rem ${color}25`;
        });
    }

    // Подсказки для пользователей
    const descriptionTextarea = document.getElementById('id_description');
    if (descriptionTextarea) {
        descriptionTextarea.addEventListener('focus', function() {
            if (!this.dataset.hintShown) {
                setTimeout(() => {
                    alert('Пожалуйста, опишите:\n1. Что вы делали\n2. Что произошло\n3. Когда это случилось\n4. На каком устройстве/браузере');
                    this.dataset.hintShown = 'true';
                }, 500);
            }
        });
    }

    // Плавная прокрутка к форме
    const hash = window.location.hash;
    if (hash === '#report-form') {
        const formElement = document.getElementById('bugReportForm');
        if (formElement) {
            setTimeout(() => {
                formElement.scrollIntoView({ behavior: 'smooth' });
                const titleInput = document.getElementById('id_title');
                if (titleInput) titleInput.focus();
            }, 500);
        }
    }

    // Обработка статуса багрепортов
    const statusBadges = document.querySelectorAll('.badge');
    statusBadges.forEach(badge => {
        const status = badge.textContent.toLowerCase();
        let bgClass = 'bg-secondary';

        switch(status) {
            case 'открыта':
                bgClass = 'bg-secondary';
                break;
            case 'в работе':
                bgClass = 'bg-primary';
                break;
            case 'решена':
                bgClass = 'bg-success';
                break;
            case 'закрыта':
                bgClass = 'bg-dark';
                break;
        }

        // Добавляем класс, сохраняя существующие
        badge.classList.add(bgClass);
    });
});