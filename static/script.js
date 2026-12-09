// 1. ДОБАВЛЕНИЕ ПОЛЬЗОВАТЕЛЯ (ID генерируется на сервере)

const addUserForm = document.getElementById('add-user-form');
if (addUserForm) {
    addUserForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        document.querySelectorAll('.field-error').forEach(el => el.textContent = '');

        const formData = new FormData(addUserForm);
        const data = {
            name: formData.get('name').trim(),
            rating: parseFloat(formData.get('rating')),
            status: formData.get('status'),
            balance: parseInt(formData.get('balance'))
        };

        const errors = {};

        if (!data.name || data.name.length < 2 || data.name.length > 50) {
            errors.name = 'Имя: 2–50 символов';
        } else if (!/^[А-Яа-яЁёA-Za-z\s\-]+$/.test(data.name)) {
            errors.name = 'Имя: только буквы, пробел, дефис';
        }
        if (isNaN(data.rating) || data.rating < 0 || data.rating > 5) {
            errors.rating = 'Рейтинг: от 0.0 до 5.0';
        }
        if (!data.status) {
            errors.status = 'Выберите статус';
        }
        if (isNaN(data.balance) || data.balance < 0 || data.balance > 100000000) {
            errors.balance = 'Баланс: от 0 до 100 000 000 ₽';
        }

        if (Object.keys(errors).length > 0) {
            Object.keys(errors).forEach(field => {
                const errorEl = document.getElementById(`error-${field}`);
                if (errorEl) errorEl.textContent = errors[field];
            });
            return;
        }

        try {
            const response = await fetch('/add_user', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });
            const result = await response.json();

            if (result.status === 'error') {
                if (result.field) {
                    const errorEl = document.getElementById(`error-${result.field}`);
                    if (errorEl) errorEl.textContent = result.message;
                } else {
                    alert(result.message);
                }
                return;
            }

            alert(result.message);
            location.reload();
        } catch (error) {
            alert('Ошибка сети: ' + error.message);
        }
    });
}

// 2. УДАЛЕНИЕ ПОЛЬЗОВАТЕЛЯ

document.querySelectorAll('.btn-delete').forEach(btn => {
    btn.addEventListener('click', async (e) => {
        const userId = e.target.dataset.userId;
        if (!confirm(`Удалить пользователя #${userId}?`)) return;

        try {
            const response = await fetch(`/delete_user/${userId}`, {
                method: 'DELETE'
            });
            const result = await response.json();
            alert(result.message);
            location.reload();
        } catch (error) {
            alert('Ошибка: ' + error.message);
        }
    });
});

// 3. СОЗДАНИЕ БРОНИРОВАНИЯ (с валидацией)

const bookingForm = document.getElementById('booking-form');
if (bookingForm) {
    bookingForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        document.querySelectorAll('.field-error').forEach(el => el.textContent = '');

        const formData = new FormData(bookingForm);
        const data = {
            user_id: parseInt(formData.get('user_id')),
            car_id: parseInt(formData.get('car_id')),
            time_start: formData.get('time_start').trim(),
            time_end: formData.get('time_end').trim(),
            zone_from: formData.get('zone_from'),
            zone_to: formData.get('zone_to')
        };

        const errors = {};
        const timeRegex = /^([0-1][0-9]|2[0-3]):[0-5][0-9]$/;

        if (!data.user_id) errors.user_id = 'Выберите клиента';
        if (!data.car_id) errors.car_id = 'Выберите автомобиль';
        if (!timeRegex.test(data.time_start)) {
            errors.time_start = 'Формат: HH:MM (например, 10:00)';
        }
        if (!timeRegex.test(data.time_end)) {
            errors.time_end = 'Формат: HH:MM (например, 11:30)';
        }
        if (timeRegex.test(data.time_start) && timeRegex.test(data.time_end)) {
            const [h1, m1] = data.time_start.split(':').map(Number);
            const [h2, m2] = data.time_end.split(':').map(Number);
            const startMin = h1 * 60 + m1;
            let endMin = h2 * 60 + m2;

            // Если конец меньше начала — значит, поездка через полночь
            if (endMin <= startMin) {
                endMin += 24 * 60; // добавляем сутки
            }

            const duration = endMin - startMin;

            if (duration <= 0) {
                errors.time_end = 'Некорректное время';
            } else if (duration > 24 * 60) {
                errors.time_end = 'Поездка не может длиться больше 24 часов';
            } else if (duration < 15) {
                errors.time_end = 'Минимальная длительность поездки — 15 минут';
            }
        }
        if (data.zone_from === data.zone_to) {
            errors.zone_to = 'Зона конца должна отличаться от зоны начала';
        }

        if (Object.keys(errors).length > 0) {
            Object.keys(errors).forEach(field => {
                const errorEl = document.getElementById(`error-${field}`);
                if (errorEl) errorEl.textContent = errors[field];
            });
            return;
        }

        try {
            const response = await fetch('/booking', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });
            const result = await response.json();

            const resultBox = document.getElementById('booking-result');
            const messageEl = document.getElementById('booking-message');
            const gpsLink = document.getElementById('booking-gps-link');

            resultBox.style.display = 'block';
            messageEl.textContent = result.message;

            if (result.status === 'ok' && result.booking_id) {
                gpsLink.href = `/gps/${result.booking_id}`;
                gpsLink.style.display = 'inline-block';
            } else {
                gpsLink.style.display = 'none';
            }
            resultBox.className = result.status === 'ok'
                ? 'result-box result-ok'
                : 'result-box result-error';
        } catch (error) {
            alert('Ошибка сети: ' + error.message);
        }
    });
}

// Показать длительность
if (Object.keys(errors).length === 0) {
    const [h1, m1] = data.time_start.split(':').map(Number);
    const [h2, m2] = data.time_end.split(':').map(Number);
    let startMin = h1 * 60 + m1;
    let endMin = h2 * 60 + m2;
    if (endMin <= startMin) endMin += 24 * 60;
    const dur = endMin - startMin;
    const hours = Math.floor(dur / 60);
    const mins = dur % 60;
    console.log(`Длительность поездки: ${hours} ч ${mins} мин`);
}

// 4. ПРЯМОЙ ВЫВОД (forward inference)

async function runForwardInference() {
    try {
        const response = await fetch('/api/forward_inference');
        const result = await response.json();
        alert(`Прямой вывод выполнен за ${result.time} сек`);
    } catch (error) {
        alert('Ошибка: ' + error.message);
    }
}

// 5. ГИБРИДНЫЙ ВЫВОД (ML + Prolog)

async function runHybridRebalance() {
    try {
        const response = await fetch('/api/hybrid_rebalance');
        const results = await response.json();

        let message = 'Гибридные рекомендации (ML + Prolog):\n\n';
        results.forEach(r => {
            message += `Зона: ${r.zone}\n${r.explanation}\n\n`;
        });
        alert(message);
    } catch (error) {
        alert('Ошибка: ' + error.message);
    }
}

// Показать подходящих клиентов для авто
async function showSuitableUsers(carId) {
    const modal = document.getElementById(`modal-${carId}`);
    const body = document.getElementById(`modal-body-${carId}`);

    modal.style.display = 'block';
    body.innerHTML = 'Загрузка...';

    try {
        const response = await fetch(`/api/suitable_users/${carId}`);
        const users = await response.json();

        if (users.length === 0) {
            body.innerHTML = '<p>Нет клиентов, которые могут позволить это авто.</p>';
        } else {
            let html = '<ul class="modal-list">';
            users.forEach(u => {
                html += `<li><strong>${u.name}</strong> (ID: ${u.id}, ${u.status}) — баланс: ${u.balance} ₽</li>`;
            });
            html += '</ul>';
            body.innerHTML = html;
        }
    } catch (error) {
        body.innerHTML = 'Ошибка загрузки';
    }
}

function closeModal(carId) {
    document.getElementById(`modal-${carId}`).style.display = 'none';
}

// 7. МОДАЛЬНОЕ ОКНО — КОМУ ПОДХОДИТ АВТО

async function showSuitableUsers(carId) {
    const modal = document.getElementById(`modal-${carId}`);
    const body = document.getElementById(`modal-body-${carId}`);

    if (!modal || !body) return;

    modal.style.display = 'flex';
    body.innerHTML = 'Загрузка...';

    try {
        const response = await fetch(`/api/suitable_users/${carId}`);
        const users = await response.json();

        if (users.length === 0) {
            body.innerHTML = '<p>Нет клиентов, которые могут позволить это авто.</p>';
        } else {
            let html = '<ul class="modal-list">';
            users.forEach(u => {
                html += `<li><strong>${u.name}</strong> (ID: ${u.id}, ${u.status}) — баланс: ${u.balance} ₽</li>`;
            });
            html += '</ul>';
            body.innerHTML = html;
        }
    } catch (error) {
        body.innerHTML = 'Ошибка загрузки';
    }
}

function closeModal(carId) {
    const modal = document.getElementById(`modal-${carId}`);
    if (modal) modal.style.display = 'none';
}

// Закрытие модального окна по клику вне его
window.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal')) {
        e.target.style.display = 'none';
    }
});

// 8. ДЕМОНСТРАЦИЯ ВСЕХ ПРАВИЛ

async function showAllRules() {
    try {
        const response = await fetch('/api/all_rules');
        const data = await response.json();

        let message = '=== ДЕМОНСТРАЦИЯ ВСЕХ ПРАВИЛ ===\n\n';

        message += '1. Рекомендация авто по зоне:\n';
        data.recommend_car.forEach(r => {
            message += `   ${r.zone}: авто #${r.cars.join(', #')}\n`;
        });

        message += '\n2. Гиперкары для VIP:\n';
        data.recommend_hypercar.forEach(r => {
            message += `   Пользователь #${r.user}: авто #${r.cars.join(', #')}\n`;
        });

        message += '\n3. Премиум для Premium-клиентов:\n';
        data.recommend_premium.forEach(r => {
            message += `   Пользователь #${r.user}: авто #${r.cars.join(', #')}\n`;
        });

        message += '\n4. Ближайшее свободное авто:\n';
        data.nearest_free_car.forEach(r => {
            message += `   ${r.zone}: авто #${r.car.join(', #')}\n`;
        });

        message += '\n5. Перебалансировка элит:\n';
        data.rebalance_elite.forEach(r => {
            message += `   ${r.from} → ${r.to}: авто #${r.cars.join(', #')}\n`;
        });

        message += '\n6. Доступные авто по балансу:\n';
        data.available_cars.forEach(r => {
            message += `   Пользователь #${r.user}: авто #${r.cars.join(', #')}\n`;
        });

        message += '\n7. Подходящие клиенты для авто:\n';
        data.suitable_users_for_car.forEach(r => {
            message += `   Авто #${r.car}: клиенты #${r.users.join(', #')}\n`;
        });

        alert(message);
    } catch (error) {
        alert('Ошибка: ' + error.message);
    }
}

// 6. ПЛАВНОЕ ПОЯВЛЕНИЕ КАРТОЧЕК

document.addEventListener('DOMContentLoaded', () => {
    const cards = document.querySelectorAll(
        '.car-card, .user-card, .demand-card, .metric-card, .pricing-card'
    );
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        setTimeout(() => {
            card.style.transition = 'all 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 50);
    });
});

// 9. ОБСЛУЖИВАНИЕ АВТОПАРКА

async function sendToService(carId) {
    if (!confirm(`Отправить автомобиль #${carId} на обслуживание?`)) return;
    try {
        const response = await fetch(`/api/send_to_service/${carId}`, { method: 'POST' });
        const result = await response.json();
        alert(result.message);
        location.reload();
    } catch (error) {
        alert('Ошибка: ' + error.message);
    }
}

async function returnFromService(carId) {
    if (!confirm(`Вернуть автомобиль #${carId} в строй?`)) return;
    try {
        const response = await fetch(`/api/return_from_service/${carId}`, { method: 'POST' });
        const result = await response.json();
        alert(result.message);
        location.reload();
    } catch (error) {
        alert('Ошибка: ' + error.message);
    }
}