// JavaScript для страницы входа Typeland

document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');
    const loginBtn = document.getElementById('loginBtn');
    const formErrors = document.getElementById('formErrors');

    // Элементы формы
    const usernameInput = document.querySelector('input[name="username"]');
    const passwordInput = document.querySelector('input[name="password"]');

    // Элементы ошибок (если есть)
    const usernameError = document.createElement('div');
    usernameError.className = 'invalid-feedback';
    usernameError.id = 'usernameError';
    usernameInput.parentNode.appendChild(usernameError);

    const passwordError = document.createElement('div');
    passwordError.className = 'invalid-feedback';
    passwordError.id = 'passwordError';
    passwordInput.parentNode.appendChild(passwordError);

    // Валидация в реальном времени
    usernameInput.addEventListener('input', () => validateUsername());
    passwordInput.addEventListener('input', () => validatePassword());

    // Обработка отправки формы
    loginForm.addEventListener('submit', function(e) {
        // Не предотвращаем отправку, но добавляем валидацию
        let isValid = true;
        isValid &= validateUsername();
        isValid &= validatePassword();

        if (isValid) {
            // Показываем загрузку
            loginBtn.disabled = true;
            loginBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" ' +
                'role="status" aria-hidden="true"></span>Вход...';

            // Форма отправится автоматически
        } else {
            e.preventDefault();
            // Показываем общую ошибку
            if (formErrors) {
                formErrors.classList.remove('d-none');
                formErrors.textContent = 'Пожалуйста, заполните все поля.';
            }
        }
    });

    // Функции валидации
    function validateUsername() {
        const username = usernameInput.value.trim();
        let isValid = true;
        let errorMessage = '';

        if (!username) {
            isValid = false;
            errorMessage = 'Имя пользователя обязательно для заполнения.';
        }

        setFieldValidity(usernameInput, usernameError, isValid, errorMessage);
        return isValid;
    }

    function validatePassword() {
        const password = passwordInput.value;
        let isValid = true;
        let errorMessage = '';

        if (!password) {
            isValid = false;
            errorMessage = 'Пароль обязателен для заполнения.';
        }

        setFieldValidity(passwordInput, passwordError, isValid, errorMessage);
        return isValid;
    }

    function setFieldValidity(input, errorElement, isValid, errorMessage) {
        if (isValid) {
            input.classList.remove('is-invalid');
            input.classList.add('is-valid');
            errorElement.textContent = '';
        } else {
            input.classList.remove('is-valid');
            input.classList.add('is-invalid');
            errorElement.textContent = errorMessage;
        }
    }

    // Обработка ошибок от сервера
    if (formErrors && formErrors.textContent.trim()) {
        // Если есть ошибки от сервера, показываем их
        formErrors.classList.remove('d-none');
    }

    // Автозаполнение для демо (опционально)
    const demoLink = document.querySelector('small:contains("Для демо")');
    if (demoLink) {
        demoLink.addEventListener('click', function() {
            usernameInput.value = 'admin';
            passwordInput.value = 'admin123';
            validateUsername();
            validatePassword();
        });
    }

    // Плавные переходы для кнопок
    const registerLink = document.querySelector('a[href*="register"]');
    if (registerLink) {
        registerLink.addEventListener('click', function(e) {
            // Можно добавить анимацию перехода
            this.style.transform = 'scale(0.95)';
            setTimeout(() => {
                this.style.transform = 'scale(1)';
            }, 150);
        });
    }

    // Анимация появления формы
    const card = document.querySelector('.minecraft-card');
    if (card) {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        setTimeout(() => {
            card.style.transition = 'all 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, 100);
    }
});