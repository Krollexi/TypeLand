// JavaScript для страницы отзывов

document.addEventListener('DOMContentLoaded', function() {
    const reviewForm = document.getElementById('reviewForm');

    if (reviewForm) {
        reviewForm.addEventListener('submit', function(e) {
            e.preventDefault(); // Предотвращаем обычную отправку формы

            // Валидация
            const title = document.getElementById('id_title').value.trim();
            const content = document.getElementById('id_content').value.trim();

            if (!title) {
                alert('Пожалуйста, введите заголовок отзыва.');
                return;
            }

            if (!content) {
                alert('Пожалуйста, введите текст отзыва.');
                return;
            }

            if (content.length < 10) {
                alert('Отзыв должен содержать минимум 10 символов.');
                return;
            }

            // Показываем индикатор загрузки
            const submitBtn = reviewForm.querySelector('button[type="submit"]');
            const originalBtnText = submitBtn.innerHTML;
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Отправка...';

            // Отправляем форму через AJAX
            const formData = new FormData(reviewForm);

            fetch(window.location.href, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
                }
            })
            .then(response => response.text())
            .then(html => {
                if (html.includes('Спасибо за отзыв!')) {
                    // Успешно отправлено - перезагружаем страницу чтобы показать новый отзыв
                    location.reload();
                } else {
                    // Ошибка - показываем сообщение
                    alert('Произошла ошибка при отправке отзыва. Попробуйте еще раз.');
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = originalBtnText;
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Произошла ошибка при отправке отзыва. Попробуйте еще раз.');
                submitBtn.disabled = false;
                submitBtn.innerHTML = originalBtnText;
            });
        });
    }

    // Анимация появления отзывов
    const reviewCards = document.querySelectorAll('.col-lg-6');
    reviewCards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';

        setTimeout(() => {
            card.style.transition = 'all 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });

    // Обработка рейтинга
    const ratingSelect = document.getElementById('id_rating');
    if (ratingSelect) {
        ratingSelect.addEventListener('change', function() {
            const stars = '★'.repeat(parseInt(this.value)) + '☆'.repeat(5 - parseInt(this.value));
            console.log('Выбран рейтинг:', this.value, stars);
        });
    }

    // Плавная прокрутка к форме
    const hash = window.location.hash;
    if (hash === '#review-form') {
        const formElement = document.getElementById('reviewForm');
        if (formElement) {
            setTimeout(() => {
                formElement.scrollIntoView({ behavior: 'smooth' });
                const titleInput = document.getElementById('id_title');
                if (titleInput) titleInput.focus();
            }, 500);
        }
    }
});