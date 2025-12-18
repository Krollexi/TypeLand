// JavaScript для страницы регистрации Typeland

document.addEventListener('DOMContentLoaded', function() {
    const registerForm = document.getElementById('registerForm');
    const registerBtn = document.getElementById('registerBtn');
    const formErrors = document.getElementById('formErrors');

    // Элементы формы
    const usernameInput = document.getElementById('id_username');
    const emailInput = document.getElementById('id_email');
    const phoneInput = document.getElementById('id_phone');
    const password1Input = document.getElementById('id_password1');
    const password2Input = document.getElementById('id_password2');

    // Элементы ошибок
    const usernameError = document.getElementById('usernameError');
    const emailError = document.getElementById('emailError');
    const phoneError = document.getElementById('phoneError');
    const password1Error = document.getElementById('password1Error');
    const password2Error = document.getElementById('password2Error');

    // Валидация в реальном времени
    usernameInput.addEventListener('input', () => validateUsername());
    emailInput.addEventListener('input', () => validateEmail());
    phoneInput.addEventListener('input', () => validatePhone());
    password1Input.addEventListener('input', () => validatePassword1());
    password2Input.addEventListener('input', () => validatePassword2());

    // Форматирование телефона
    phoneInput.addEventListener('input', function(e) {
        let value = e.target.value.replace(/\D/g, '');
        if (value.startsWith('7')) {
            value = '+' + value;
        } else if (value.startsWith('8')) {
            value = '+7' + value.substring(1);
        } else if (!value.startsWith('7')) {
            value = '+7' + value;
        }
        e.target.value = value.substring(0, 12); // +7XXXXXXXXXX = 12 символов
    });

    // Обработка отправки формы
    registerForm.addEventListener('submit', function(e) {
        e.preventDefault();

        // Очистка предыдущих ошибок
        clearErrors();

        // Валидация всех полей
        let isValid = true;
        isValid &= validateUsername();
        isValid &= validateEmail();
        isValid &= validatePhone();
        isValid &= validatePassword1();
        isValid &= validatePassword2();

        if (isValid) {
            // Показываем загрузку
            registerBtn.disabled = true;
            registerBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Регистрация...';

            // Отправляем форму
            registerForm.submit();
        } else {
            // Показываем общую ошибку
            formErrors.classList.remove('d-none');
            formErrors.textContent = 'Пожалуйста, исправьте ошибки в форме.';
        }
    });

    // Функции валидации
    function validateUsername() {
        const username = usernameInput.value.trim();
        let isValid = true;
        let errorMessage = '';

        if (username.length < 3) {
            isValid = false;
            errorMessage = 'Имя пользователя должно содержать минимум 3 символа.';
        } else if (username.length > 30) {
            isValid = false;
            errorMessage = 'Имя пользователя не должно превышать 30 символов.';
        } else if (!/^[a-zA-Z0-9_]+$/.test(username)) {
            isValid = false;
            errorMessage = 'Имя пользователя может содержать только буквы, цифры и подчеркивание.';
        }

        setFieldValidity(usernameInput, usernameError, isValid, errorMessage);
        return isValid;
    }

    function validateEmail() {
        const email = emailInput.value.trim();
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        let isValid = true;
        let errorMessage = '';

        if (!email) {
            isValid = false;
            errorMessage = 'Email обязателен для заполнения.';
        } else if (!emailRegex.test(email)) {
            isValid = false;
            errorMessage = 'Введите корректный email адрес.';
        }

        setFieldValidity(emailInput, emailError, isValid, errorMessage);
        return isValid;
    }

    function validatePhone() {
        const phone = phoneInput.value.trim();
        const phoneRegex = /^\+7\d{10}$/;
        let isValid = true;
        let errorMessage = '';

        if (!phone) {
            isValid = false;
            errorMessage = 'Номер телефона обязателен для заполнения.';
        } else if (!phoneRegex.test(phone)) {
            isValid = false;
            errorMessage = 'Номер телефона должен быть в формате +79999999999.';
        }

        setFieldValidity(phoneInput, phoneError, isValid, errorMessage);
        return isValid;
    }

    function validatePassword1() {
        const password = password1Input.value;
        let isValid = true;
        let errorMessage = '';

        if (password.length < 8) {
            isValid = false;
            errorMessage = 'Пароль должен содержать минимум 8 символов.';
        } else if (!/(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/.test(password)) {
            isValid = false;
            errorMessage = 'Пароль должен содержать заглавные и строчные буквы, а также цифры.';
        }

        setFieldValidity(password1Input, password1Error, isValid, errorMessage);
        return isValid;
    }

    function validatePassword2() {
        const password1 = password1Input.value;
        const password2 = password2Input.value;
        let isValid = true;
        let errorMessage = '';

        if (!password2) {
            isValid = false;
            errorMessage = 'Подтверждение пароля обязательно.';
        } else if (password1 !== password2) {
            isValid = false;
            errorMessage = 'Пароли не совпадают.';
        }

        setFieldValidity(password2Input, password2Error, isValid, errorMessage);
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

    function clearErrors() {
        formErrors.classList.add('d-none');

        [usernameInput, emailInput, phoneInput, password1Input, password2Input].forEach(input => {
            input.classList.remove('is-invalid', 'is-valid');
        });

        [usernameError, emailError, phoneError, password1Error, password2Error].forEach(error => {
            error.textContent = '';
        });
    }

    // Проверка силы пароля в реальном времени
    password1Input.addEventListener('input', function() {
        const password = this.value;
        const strength = calculatePasswordStrength(password);

        // Можно добавить визуальную индикацию силы пароля
        this.style.borderColor = getStrengthColor(strength);
    });

    function calculatePasswordStrength(password) {
        let strength = 0;
        if (password.length >= 8) strength++;
        if (/[a-z]/.test(password)) strength++;
        if (/[A-Z]/.test(password)) strength++;
        if (/\d/.test(password)) strength++;
        if (/[^a-zA-Z\d]/.test(password)) strength++;
        return strength;
    }

    function getStrengthColor(strength) {
        switch(strength) {
            case 0:
            case 1: return '#dc3545'; // Красный
            case 2: return '#ffc107'; // Желтый
            case 3: return '#fd7e14'; // Оранжевый
            case 4: return '#20c997'; // Голубой
            case 5: return '#28a745'; // Зеленый
            default: return '#6c757d'; // Серый
        }
    }
});