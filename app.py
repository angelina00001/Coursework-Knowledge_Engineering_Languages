from flask import Flask, render_template, request, jsonify
from pyswip import Prolog
import os
import re
import time
import json
import sys
from datetime import datetime
from ml_model import predict_demand 
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

app = Flask(__name__)

# Подключаемся к Prolog
prolog = Prolog()
prolog.consult('carsharing.pl')
prolog.consult('C:/Users/Ангелина/Downloads/carsharing_project/data.pl')


# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ


def prolog_query(query):
    """Выполнить запрос к Prolog с замером времени"""
    start = time.time()
    results = list(prolog.query(query))
    elapsed = time.time() - start
    return results, elapsed


# ОСНОВНЫЕ МАРШРУТЫ


@app.route('/')
def index():
    """Главная страница — дашборд"""
    cars_count = len(list(prolog.query("car(_, _, _, _, _, _, _, _, _)")))
    users_count = len(list(prolog.query("user(_, _, _, _, _)")))
    bookings_count = len(list(prolog.query("booking(_, _, _, _, _, _, _)")))
    zones_count = len(list(prolog.query("zone(_, _, _, _, _, _)")))

    return render_template('index.html',
                           cars_count=cars_count,
                           users_count=users_count,
                           bookings_count=bookings_count,
                           zones_count=zones_count)

@app.route('/cars')
def cars():
    """Страница со всеми автомобилями"""
    results = list(prolog.query(
        "car(ID, Brand, Model, Class, Level, Fuel, Zone, Status, Price)"
    ))
    cars_list = []
    for r in results:
        cars_list.append({
            'id': r['ID'],
            'brand': r['Brand'],
            'model': r['Model'],
            'class': r['Class'],
            'level': r['Level'],
            'fuel': r['Fuel'],
            'zone': r['Zone'],
            'status': r['Status'],
            'price': r['Price']
        })
    return render_template('cars.html', cars=cars_list)

@app.route('/users')
def users():
    """Страница со всеми пользователями"""
    results = list(prolog.query("user(ID, Name, Rating, Status, Balance)"))
    users_list = []
    for r in results:
        users_list.append({
            'id': r['ID'],
            'name': r['Name'],
            'rating': r['Rating'],
            'status': r['Status'],
            'balance': r['Balance']
        })
    return render_template('users.html', users=users_list)

@app.route('/add_user', methods=['POST'])
def add_user():
    """Добавить нового пользователя (ID генерируется автоматически)"""
    data = request.json

    name = data.get('name', '').strip()
    rating = data.get('rating')
    status = data.get('status')
    balance = data.get('balance')

    # Валидация имени
    if len(name) < 2 or len(name) > 50:
        return jsonify({
            'status': 'error',
            'field': 'name',
            'message': 'Имя должно быть от 2 до 50 символов'
        })
    if not re.match(r'^[А-Яа-яЁёA-Za-z\s\-]+$', name):
        return jsonify({
            'status': 'error',
            'field': 'name',
            'message': 'Имя может содержать только буквы, пробел и дефис'
        })

    # Валидация рейтинга
    if not isinstance(rating, (int, float)) or rating < 0 or rating > 5:
        return jsonify({
            'status': 'error',
            'field': 'rating',
            'message': 'Рейтинг должен быть от 0.0 до 5.0'
        })

    # Валидация статуса
    if status not in ['vip', 'premium', 'standard']:
        return jsonify({
            'status': 'error',
            'field': 'status',
            'message': 'Статус должен быть: vip, premium или standard'
        })

    # Валидация баланса
    if not isinstance(balance, int) or balance < 0 or balance > 100000000:
        return jsonify({
            'status': 'error',
            'field': 'balance',
            'message': 'Баланс должен быть от 0 до 100 000 000 ₽'
        })

    # АВТОИНКРЕМЕНТ: находим максимальный ID и добавляем +1
    existing_users = list(prolog.query("user(ID, _, _, _, _)"))
    if existing_users:
        max_id = max(u['ID'] for u in existing_users)
        new_id = max_id + 1
    else:
        new_id = 1

    prolog.assertz(
        f"user({new_id}, '{name}', {rating}, {status}, {balance})"
    )
    save_data_to_file()

    return jsonify({
        'status': 'ok',
        'message': f'Пользователь {name} добавлен с ID {new_id}',
        'id': new_id
    })


@app.route('/delete_user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Удалить пользователя (retract)"""
    prolog.retract(f"user({user_id}, _, _, _, _)")
    save_data_to_file()
    return jsonify({'status': 'ok', 'message': f'Пользователь #{user_id} удалён'})

@app.route('/booking', methods=['GET', 'POST'])
def booking():
    """Создание бронирования с валидацией"""
    if request.method == 'POST':
        data = request.json

        user_id = data.get('user_id')
        car_id = data.get('car_id')
        time_start = data.get('time_start', '').strip()
        time_end = data.get('time_end', '').strip()
        zone_from = data.get('zone_from')
        zone_to = data.get('zone_to')

        # Валидация
        time_regex = re.compile(r'^([0-1][0-9]|2[0-3]):[0-5][0-9]$')

        if not user_id:
            return jsonify({'status': 'error', 'message': 'Выберите клиента'})
        if not car_id:
            return jsonify({'status': 'error', 'message': 'Выберите автомобиль'})
        if not time_regex.match(time_start):
            return jsonify({'status': 'error',
                            'message': 'Формат времени начала: HH:MM'})
        if not time_regex.match(time_end):
            return jsonify({'status': 'error',
                            'message': 'Формат времени конца: HH:MM'})
        # Перевод времени в минуты
        h1, m1 = map(int, time_start.split(':'))
        h2, m2 = map(int, time_end.split(':'))
        start_min = h1 * 60 + m1
        end_min = h2 * 60 + m2

        # Если конец меньше начала — поездка через полночь
        if end_min <= start_min:
            end_min += 24 * 60

        duration = end_min - start_min

        if duration <= 0:
            return jsonify({'status': 'error',
                    'message': 'Некорректное время'})
        if duration > 24 * 60:
            return jsonify({'status': 'error',
                    'message': 'Поездка не может длиться больше 24 часов'})
        if duration < 15:
            return jsonify({'status': 'error',
                            'message': 'Минимальная длительность поездки — 15 минут'})

        if zone_from == zone_to:
            return jsonify({'status': 'error',
                            'message': 'Зона конца должна отличаться от зоны начала'})

        # Проверка, что авто свободно
        car_status = list(prolog.query(
            f"car({car_id}, _, _, _, _, _, _, free, _)"
        ))
        if not car_status:
            return jsonify({'status': 'error',
                            'message': f'Автомобиль занят, недоступен или находится в другой зоне (не в {zone_from})'})


        # Создаём бронирование (автоинкремент ID)
        bookings = list(prolog.query("booking(ID, _, _, _, _, _, _)"))
        new_id = max([b['ID'] for b in bookings], default=0) + 1

        prolog.assertz(
            f"booking({new_id}, {user_id}, {car_id}, "
            f"'{time_start}', '{time_end}', '{zone_from}', '{zone_to}')"
        )

        # GPS
        zone_coords = {
            'Центр': (0, 0), 'Север': (0, 10), 'Юг': (0, -10),
            'Запад': (-10, 0), 'Пригород': (20, 20)
        }
        x1, y1 = zone_coords[zone_from]
        x2, y2 = zone_coords[zone_to]

        points = [
            (x1, y1, time_start),
            ((x1 + x2) // 2, (y1 + y2) // 2, 'середина'),
            (x2, y2, time_end)
        ]
        for x, y, t in points:
            prolog.assertz(f"gps({new_id}, {x}, {y}, '{t}')")

        # Обновляем спрос в зоне старта и финиша
        # Принудительно вызываем правило через Prolog (игнорируя результат)
        list(prolog.query(f"update_zone_demand('{zone_from}')", maxresult=1))
        list(prolog.query(f"update_zone_demand('{zone_to}')", maxresult=1))
        save_data_to_file() 
        
        # ЭМУЛЯЦИЯ ИСТОРИИ (ПОГОДА, ДЕНЬ НЕДЕЛИ, СПРОС)
        
        now = datetime.now()
        day_type = 'weekend' if now.weekday() >= 5 else 'weekday'

        # Достаем спрос из базы знаний для зоны старта
        demand_res = list(prolog.query(f"zone('{zone_from}', _, Demand, _, _, _)"))
        demand = demand_res[0]['Demand'] if demand_res else 'low'

        # Определяем час
        hour = int(time_start.split(':')[0])

        # Логика эмуляции погоды
        weather = 'clear'
        if zone_from in ['Юг', 'Пригород'] and day_type == 'weekend':
            weather = 'snow'
        elif zone_from == 'Север' and 12 <= hour <= 18:
            weather = 'rain'

        # Добавляем запись в историю (в память Prolog)
        history_fact = f"history({hour}, '{zone_from}', {day_type}, {weather}, {demand})"
        prolog.assertz(history_fact)

        # Сохраняем новую историю в файл data.pl, чтобы не пропала
        with open('data.pl', 'a', encoding='utf-8') as f:
            f.write(f"\n{history_fact}.\n")

        return jsonify({
            'status': 'ok',
            'message': f'Бронирование #{new_id} создано, GPS-точки сгенерированы',
            'booking_id': new_id  # <-- ВОТ ЭТУ СТРОКУ ДОБАВИТЬ!
        })

    # GET
    users_list = list(prolog.query("user(ID, Name, _, _, _)"))
    cars_list = list(prolog.query("car(ID, Brand, Model, _, _, _, _, free, _)"))
    zones_list = list(prolog.query("zone(Name, _, _, _, _, _)"))
    return render_template('booking.html',
                           users=users_list,
                           cars=cars_list,
                           zones=zones_list)


# ТАРИФЫ


@app.route('/tariffs')
def tariffs():
    """Страница тарифов"""
    results = list(prolog.query(
        "tariff(Name, PerMin, PerHour, PerDay)"
    ))
    tariffs_list = []
    for r in results:
        tariffs_list.append({
            'name': r['Name'],
            'per_min': r['PerMin'],
            'per_hour': r['PerHour'],
            'per_day': r['PerDay']
        })

    # Какие классы авто к какому тарифу
    class_map = {}
    for cls in ['hypercar', 'supercar', 'luxury', 'sport']:
        res = list(prolog.query(f"tariff_for_class({cls}, Tariff)"))
        if res:
            class_map[cls] = res[0]['Tariff']

    return render_template('tariffs.html',
                           tariffs=tariffs_list,
                           class_map=class_map)


# ИСТОРИЯ (с погодой и днём недели)


@app.route('/history')
def history():
    """Страница исторических данных"""
    results = list(prolog.query(
        "history_full(Hour, Zone, DayType, Weather, Demand)"
    ))
    history_list = []
    for r in results:
        history_list.append({
            'hour': r['Hour'],
            'zone': r['Zone'],
            'day_type': r['DayType'],
            'weather': r['Weather'],
            'demand': r['Demand']
        })

    # Статистика по погоде
    weather_stats = []
    for w in ['clear', 'rain', 'snow']:
        res = list(prolog.query(f"weather_stats({w}, Count)"))
        if res:
            weather_stats.append({
                'weather': w,
                'count': res[0]['Count']
            })

    # Статистика по дням
    day_stats = []
    for d in ['weekday', 'weekend']:
        res = list(prolog.query(f"day_stats({d}, Count)"))
        if res:
            day_stats.append({
                'day_type': d,
                'count': res[0]['Count']
            })

    return render_template('history.html',
                           history=history_list,
                           weather_stats=weather_stats,
                           day_stats=day_stats)


# GPS И АНАЛИЗ ПЕРЕМЕЩЕНИЙ


@app.route('/gps')
def gps_list():
    """Список всех бронирований с GPS"""
    bookings_list = []
    # Запрашиваем уникальные ID бронирований
    ids = [r['ID'] for r in prolog.query("booking(ID, _, _, _, _, _, _)")]
    # Убираем дубликаты на всякий случай
    unique_ids = list(set(ids))
    unique_ids.sort()

    for bid in unique_ids:
        r = list(prolog.query(f"booking({bid}, User, Car, T1, T2, Z1, Z2)"))[0]
        
        # Считаем GPS-точки
        gps_res = list(prolog.query(f"gps({bid}, _, _, _)"))
        gps_count = len(gps_res)
        
        # Средняя скорость
        speed = 0
        speed_res = list(prolog.query(f"avg_speed({bid}, S)"))
        if speed_res and speed_res[0]['S']:
            speed = round(speed_res[0]['S'], 1)

        bookings_list.append({
            'id': bid,
            'user': r['User'],
            'car': r['Car'],
            'time_start': r['T1'],
            'time_end': r['T2'],
            'zone_from': r['Z1'],
            'zone_to': r['Z2'],
            'gps_count': gps_count,
            'avg_speed': speed
        })
        
    return render_template('gps_list.html', bookings=bookings_list)

@app.route('/gps/<int:booking_id>')
def gps_detail(booking_id):
    """Детальная страница GPS для бронирования"""
    # Информация о бронировании
    booking_info = list(prolog.query(
        f"booking({booking_id}, User, Car, T1, T2, Z1, Z2)"
    ))
    if not booking_info:
        return "Бронирование не найдено", 404
    b = booking_info[0]

    # GPS-точки
    points = []
    for r in prolog.query(f"gps({booking_id}, X, Y, T)"):
        points.append({
            'x': r['X'],
            'y': r['Y'],
            'time': r['T']
        })

    # Расстояние и скорость
    distance_res = list(prolog.query(
        f"route_distance({booking_id}, D)"
    ))
    distance = distance_res[0]['D'] if distance_res else 0

    speed_res = list(prolog.query(
        f"avg_speed({booking_id}, S)"
    ))
    speed = round(speed_res[0]['S'], 1) if speed_res else 0

    booking_data = {
        'id': booking_id,
        'user': b['User'],
        'car': b['Car'],
        'time_start': b['T1'],
        'time_end': b['T2'],
        'zone_from': b['Z1'],
        'zone_to': b['Z2'],
        'distance': distance,
        'speed': speed
    }

    return render_template('gps_detail.html',
                           booking=booking_data,
                           points=points)

@app.route('/api/gps_data/<int:booking_id>')
def api_gps_data(booking_id):
    """API: GPS-данные для графика"""
    points = []
    for r in prolog.query(f"gps({booking_id}, X, Y, T)"):
        points.append({
            'x': r['X'],
            'y': r['Y'],
            'time': r['T']
        })
    return jsonify(points)


# СТРАНИЦА КЛИЕНТА С РЕКОМЕНДОВАННЫМИ АВТО


@app.route('/user/<int:user_id>')
def user_detail(user_id):
    """Страница клиента с рекомендованными авто"""
    user_info_raw = list(prolog.query(
        f"user({user_id}, Name, Rating, Status, Balance)"
    ))
    if not user_info_raw:
        return "Клиент не найден", 404

    u = user_info_raw[0]
    user_info = {
        'id': user_id,
        'name': u['Name'],
        'rating': u['Rating'],
        'status': u['Status'],
        'balance': u['Balance']
    }

    # Рекомендованные авто (по статусу)
    recommended_raw = list(prolog.query(
        f"recommended_for_user({user_id}, Car)"
    ))
    recommended = []
    for r in recommended_raw:
        car_id = r['Car']
        car_info = list(prolog.query(
            f"car({car_id}, Brand, Model, Class, Level, Fuel, Zone, Status, Price)"
        ))
        if car_info:
            c = car_info[0]
            recommended.append({
                'id': car_id,
                'brand': c['Brand'],
                'model': c['Model'],
                'class': c['Class'],
                'level': c['Level'],
                'fuel': c['Fuel'],
                'zone': c['Zone'],
                'price': c['Price']
            })

    # Все доступные авто (по балансу)
    available_raw = list(prolog.query(
        f"available_cars({user_id}, Car)"
    ))
    available = []
    for r in available_raw:
        car_id = r['Car']
        car_info = list(prolog.query(
            f"car({car_id}, Brand, Model, Class, Level, Fuel, Zone, Status, Price)"
        ))
        if car_info:
            c = car_info[0]
            available.append({
                'id': car_id,
                'brand': c['Brand'],
                'model': c['Model'],
                'class': c['Class'],
                'level': c['Level'],
                'fuel': c['Fuel'],
                'zone': c['Zone'],
                'price': c['Price']
            })

    # Количество бронирований
    bookings_count = len(list(prolog.query(
        f"booking(_, {user_id}, _, _, _, _, _)"
    )))

    # Рекомендованный тариф
    tariff_raw = list(prolog.query(f"recommend_tariff({user_id}, Tariff)"))
    tariff = tariff_raw[0]['Tariff'] if tariff_raw else 'Standard'

    return render_template('user_detail.html',
                           user=user_info,
                           recommended=recommended,
                           available=available,
                           bookings_count=bookings_count,
                           tariff=tariff)


# API: ФИЛЬТРАЦИЯ


@app.route('/api/available_cars/<int:user_id>')
def api_available_cars(user_id):
    """API: авто, доступные для клиента"""
    results = list(prolog.query(f"available_cars({user_id}, Car)"))
    cars = []
    for r in results:
        car_info = list(prolog.query(
            f"car({r['Car']}, Brand, Model, Class, Level, Fuel, Zone, Status, Price)"
        ))
        if car_info:
            c = car_info[0]
            cars.append({
                'id': r['Car'],
                'brand': c['Brand'],
                'model': c['Model'],
                'class': c['Class'],
                'price': c['Price']
            })
    return jsonify(cars)

@app.route('/api/suitable_users/<int:car_id>')
def api_suitable_users(car_id):
    """API: клиенты, которые могут позволить авто"""
    results = list(prolog.query(f"suitable_users_for_car({car_id}, User)"))
    users = []
    for r in results:
        user_info = list(prolog.query(
            f"user({r['User']}, Name, Rating, Status, Balance)"
        ))
        if user_info:
            u = user_info[0]
            users.append({
                'id': r['User'],
                'name': u['Name'],
                'status': u['Status'],
                'balance': u['Balance']
            })
    return jsonify(users)

@app.route('/api/user_full_info/<int:user_id>')
def api_user_full_info(user_id):
    """API: полная информация о клиенте"""
    results = list(prolog.query(
        f"user_full_info({user_id}, Name, Rating, Status, Balance, Bookings, Available)"
    ))
    if not results:
        return jsonify({'error': 'not found'}), 404
    r = results[0]
    return jsonify({
        'name': r['Name'],
        'rating': r['Rating'],
        'status': r['Status'],
        'balance': r['Balance'],
        'bookings': r['Bookings'],
        'available_cars': r['Available']
    })

@app.route('/api/all_rules')
def api_all_rules():
    """API: демонстрация всех правил"""
    rules_demo = {}

    # Рекомендация авто по зоне
    rules_demo['recommend_car'] = [
        {'zone': 'Центр', 'cars': [r['Car'] for r in prolog.query("recommend_car('Центр', Car)")]},
        {'zone': 'Север', 'cars': [r['Car'] for r in prolog.query("recommend_car('Север', Car)")]}
    ]

    # Гиперкары для VIP
    rules_demo['recommend_hypercar'] = [
        {'user': 1, 'cars': [r['Car'] for r in prolog.query("recommend_hypercar(1, Car)")]},
        {'user': 5, 'cars': [r['Car'] for r in prolog.query("recommend_hypercar(5, Car)")]}
    ]

    # Премиум для премиум
    rules_demo['recommend_premium'] = [
        {'user': 2, 'cars': [r['Car'] for r in prolog.query("recommend_premium(2, Car)")]}
    ]

    # Ближайшее свободное авто
    rules_demo['nearest_free_car'] = [
        {'zone': 'Центр', 'car': [r['Car'] for r in prolog.query("nearest_free_car('Центр', Car)")]}
    ]

    # Перебалансировка элит
    rules_demo['rebalance_elite'] = [
        {'from': 'Запад', 'to': 'Центр', 'cars': [r['Car'] for r in prolog.query("rebalance_elite('Запад', 'Центр', Car)")]}
    ]

    # Доступные авто для клиента
    rules_demo['available_cars'] = [
        {'user': 1, 'cars': [r['Car'] for r in prolog.query("available_cars(1, Car)")]},
        {'user': 4, 'cars': [r['Car'] for r in prolog.query("available_cars(4, Car)")]}
    ]

    # Подходящие клиенты для авто
    rules_demo['suitable_users_for_car'] = [
        {'car': 1, 'users': [r['User'] for r in prolog.query("suitable_users_for_car(1, User)")]},
        {'car': 11, 'users': [r['User'] for r in prolog.query("suitable_users_for_car(11, User)")]}
    ]

    return jsonify(rules_demo)


# ПРОГНОЗ СПРОСА + МЕТРИКИ ML


@app.route('/demand')
def demand():
    """Прогноз спроса для всех зон + метрики ML"""
    
    # ПРИНУДИТЕЛЬНО ПЕРЕСЧИТЫВАЕМ СПРОС ДЛЯ ВСЕХ ЗОН
    # На основе количества поездок
    zones_list = []
    for zone_name in ['Центр', 'Север', 'Юг', 'Запад', 'Пригород']:
        # Считаем поездки
        bookings = list(prolog.query(f"booking(_, _, _, _, _, '{zone_name}', _)"))
        count = len(bookings)
        
        if count >= 3:
            demand = 'high'
        elif count >= 1:
            demand = 'medium'
        else:
            demand = 'low'
            
        zones_list.append({
            'name': zone_name,
            'demand': demand
        })

    # Загружаем метрики ML
    metrics = {}
    if os.path.exists('ml_metrics.json'):
        with open('ml_metrics.json', 'r', encoding='utf-8') as f:
            metrics = json.load(f)

    return render_template('demand.html', zones=zones_list, metrics=metrics)

@app.route('/api/predict', methods=['POST'])
def api_predict():
    """API для живого прогноза нейросети"""
    data = request.json
    
    try:
        hour = int(data.get('hour', 12))
        zone = data.get('zone', 'Центр')
        day_type = data.get('day_type', 'weekday')
        weather = data.get('weather', 'clear')

        # Вызываем функцию из ml_model.py
        prediction = predict_demand(hour, zone, day_type, weather)
        
        # Переводим ответ на русский для красоты
        demand_ru = {
            'high': 'ВЫСОКИЙ',
            'medium': 'СРЕДНИЙ',
            'low': 'НИЗКИЙ'
        }.get(prediction, prediction)

        return jsonify({
            'status': 'ok',
            'prediction': prediction,
            'prediction_ru': demand_ru
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})


# ДИНАМИЧЕСКОЕ ЦЕНООБРАЗОВАНИЕ


@app.route('/pricing')
def pricing():
    """Страница динамического ценообразования"""
    results = list(prolog.query("zone(Name, _, Demand, _, _, _)"))
    pricing_list = []
    for r in results:
        zone_name = r['Name']
        demand = r['Demand']
        base_price = 1000  # базовая цена

        # Получаем итоговую цену через Prolog
        price_results = list(prolog.query(
            f"dynamic_price('{zone_name}', {base_price}, FinalPrice)"
        ))
        final_price = price_results[0]['FinalPrice'] if price_results else base_price

        # Получаем объяснение
        explain_results = list(prolog.query(
            f"explain_price('{zone_name}', {base_price}, _, Explanation)"
        ))
        explanation = explain_results[0]['Explanation'] if explain_results else ''

        pricing_list.append({
            'zone': zone_name,
            'demand': demand,
            'base_price': base_price,
            'final_price': final_price,
            'explanation': explanation
        })

    return render_template('pricing.html', pricing=pricing_list)


# ПЕРЕБАЛАНСИРОВКА + ГИБРИДНЫЙ ВЫВОД


@app.route('/rebalance')
def rebalance():
    """Рекомендации по перебалансировке (с объяснениями)"""
    try:
        # 1. Получаем список зон, требующих перебаланса
        results = list(prolog.query("recommend_rebalance(Zone, Count)"))
        print("Найдено зон для перебаланса:", results) # Для отладки
    except Exception as e:
        print("Ошибка в recommend_rebalance:", e)
        results = []

    rebalance_list = []
    for r in results:
        zone_name = r['Zone']
        count = r['Count']

        # 2. Получаем объяснение (безопасно)
        explanation = ''
        try:
            # ИСПОЛЬЗУЕМ ПЕРЕМЕННУЮ 'Text' ВМЕСТО 'Exp' или 'Explanation'
            exp_res = list(prolog.query(f"explain_rebalance('{zone_name}', {count}, Text)"))
            if exp_res:
                explanation = exp_res[0]['Text']
        except Exception as e:
            print("Ошибка в explain_rebalance:", e)
            explanation = f"Зона {zone_name} требует перебалансировки."

        rebalance_list.append({
            'zone': zone_name,
            'count': count,
            'explanation': explanation
        })

    print("Итоговый список для сайта:", rebalance_list) # Для отладки

    return render_template('rebalance.html', rebalance=rebalance_list)

# МОДУЛЬ ОБЪЯСНЕНИЙ


@app.route('/explain/<int:car_id>')
def explain(car_id):
    """Модуль объяснений — почему рекомендовано это авто"""
    results = list(prolog.query(
        f"explain_recommend_car(_, {car_id}, Explanation)"
    ))
    if results:
        explanation = results[0]['Explanation']
    else:
        explanation = "Объяснение не найдено"
    return render_template('explain.html', explanation=explanation, car_id=car_id)


# СЕМАНТИЧЕСКАЯ СЕТЬ


@app.route('/semantic')
def semantic():
    """Страница визуализации семантической сети"""
    return render_template('semantic.html')

@app.route('/api/graph_data')
def api_graph_data():
    """API: данные для графа семантической сети"""
    nodes = []
    edges = []

    # Узлы: пользователи
    users = list(prolog.query("user(ID, Name, _, _, _)"))
    for u in users:
        nodes.append({
            'id': f"user_{u['ID']}",
            'label': u['Name'],
            'group': 'user',
            'title': f"Клиент: {u['Name']}"
        })

    # Узлы: автомобили
    cars = list(prolog.query("car(ID, Brand, Model, _, _, _, _, _, _)"))
    for c in cars:
        nodes.append({
            'id': f"car_{c['ID']}",
            'label': f"{c['Brand']} {c['Model']}",
            'group': 'car',
            'title': f"Авто: {c['Brand']} {c['Model']}"
        })

    # Узлы: зоны
    zones = list(prolog.query("zone(Name, _, _, _, _, _)"))
    for z in zones:
        nodes.append({
            'id': f"zone_{z['Name']}",
            'label': z['Name'],
            'group': 'zone',
            'title': f"Зона: {z['Name']}"
        })

    # Рёбра: пользователь → бронирование → авто
    bookings = list(prolog.query(
        "booking(ID, User, Car, _, _, ZoneFrom, ZoneTo)"
    ))
    for b in bookings:
        edges.append({
            'from': f"user_{b['User']}",
            'to': f"car_{b['Car']}",
            'label': 'бронирует'
        })
        edges.append({
            'from': f"car_{b['Car']}",
            'to': f"zone_{b['ZoneFrom']}",
            'label': 'в зоне'
        })

    return jsonify({'nodes': nodes, 'edges': edges})


# API ДЛЯ AJAX


@app.route('/api/recommend/<zone>')
def api_recommend(zone):
    results = list(prolog.query(f"recommend_car('{zone}', Car)"))
    return jsonify([{'car': r['Car']} for r in results])

@app.route('/api/need_charge')
def api_need_charge():
    results = list(prolog.query("need_charge(Car)"))
    return jsonify([{'car': r['Car']} for r in results])

@app.route('/api/stats')
def api_stats():
    cars = len(list(prolog.query("car(_, _, _, _, _, _, _, _, _)")))
    users = len(list(prolog.query("user(_, _, _, _, _)")))
    bookings = len(list(prolog.query("booking(_, _, _, _, _, _, _)")))
    return jsonify({'cars': cars, 'users': users, 'bookings': bookings})

@app.route('/api/forward_inference')
def api_forward_inference():
    """API: запуск прямого вывода"""
    start = time.time()
    prolog.query("forward_inference")
    elapsed = time.time() - start
    return jsonify({
        'status': 'ok',
        'time': round(elapsed, 4),
        'message': 'Прямой вывод выполнен'
    })

@app.route('/api/hybrid_rebalance')
def api_hybrid_rebalance():
    """API: гибридный вывод (ML + Prolog)"""
    results = list(prolog.query(
        "hybrid_recommend_rebalance(Zone, Count, Explanation)"
    ))
    return jsonify([{
        'zone': r['Zone'],
        'count': r['Count'],
        'explanation': r['Explanation']
    } for r in results])

def save_data_to_file():
    """Сохраняет все факты из Prolog в файл data.pl"""
    lines = [
        "% ============================================================",
        "% ФАЙЛ ДАННЫХ (обновляется автоматически)",
        "% ============================================================",
        ""
    ]

    # Автомобили
    lines.append("% АВТОМОБИЛИ")
    for r in prolog.query("car(ID, Brand, Model, Class, Level, Fuel, Zone, Status, Price)"):
        lines.append(f"car({r['ID']}, '{r['Brand']}', '{r['Model']}', "
                     f"{r['Class']}, {r['Level']}, {r['Fuel']}, "
                     f"'{r['Zone']}', {r['Status']}, {r['Price']}).")
    lines.append("")

    # Пользователи
    lines.append("% ПОЛЬЗОВАТЕЛИ")
    for r in prolog.query("user(ID, Name, Rating, Status, Balance)"):
        lines.append(f"user({r['ID']}, '{r['Name']}', {r['Rating']}, "
                     f"{r['Status']}, {r['Balance']}).")
    lines.append("")

    # Зоны (ВАЖНО: здесь сохраняется новый спрос!)
    lines.append("% ЗОНЫ")
    for r in prolog.query("zone(Name, TariffZone, Demand, Prestige, X, Y)"):
        lines.append(f"zone('{r['Name']}', '{r['TariffZone']}', "
                     f"{r['Demand']}, {r['Prestige']}, {r['X']}, {r['Y']}).")
    lines.append("")

    # Тарифы (ДОБАВИЛИ)
    lines.append("% ТАРИФЫ")
    for r in prolog.query("tariff(Name, PerMin, PerHour, PerDay)"):
        lines.append(f"tariff('{r['Name']}', {r['PerMin']}, {r['PerHour']}, {r['PerDay']}).")
    lines.append("")

    # Бронирования
    lines.append("% БРОНИРОВАНИЯ")
    for r in prolog.query("booking(ID, User, Car, T1, T2, Z1, Z2)"):
        lines.append(f"booking({r['ID']}, {r['User']}, {r['Car']}, "
                     f"'{r['T1']}', '{r['T2']}', '{r['Z1']}', '{r['Z2']}').")
    lines.append("")

    # GPS
    lines.append("% GPS")
    for r in prolog.query("gps(BookingID, X, Y, T)"):
        lines.append(f"gps({r['BookingID']}, {r['X']}, {r['Y']}, '{r['T']}').")
    lines.append("")

    # История (ДОБАВИЛИ)
    lines.append("% ИСТОРИЯ")
    for r in prolog.query("history(Hour, Zone, DayType, Weather, Demand)"):
        lines.append(f"history({r['Hour']}, '{r['Zone']}', {r['DayType']}, {r['Weather']}, {r['Demand']}).")
    lines.append("")

    # Записываем в файл
    with open('data.pl', 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    print("✅ Данные сохранены в data.pl")

@app.route('/api/send_to_service/<int:car_id>', methods=['POST'])
def api_send_to_service(car_id):
    """Отправить авто на заправку/зарядку"""
    try:
        # 1. СНАЧАЛА ПОЛУЧАЕМ ДАННЫЕ МАШИНЫ
        car_info = list(prolog.query(f"car({car_id}, Brand, Model, Class, Level, Fuel, Zone, _, Price)"))
        if not car_info:
            return jsonify({'status': 'error', 'message': 'Машина не найдена'})
        
        c = car_info[0]
        
        # 2. ОПРЕДЕЛЯЕМ НОВЫЙ СТАТУС
        new_status = 'charging' if c['Fuel'] == 'electric' else 'refueling'
        
        # 3. УДАЛЯЕМ СТАРУЮ ЗАПИСЬ И ДОБАВЛЯЕМ НОВУЮ
        prolog.retract(f"car({car_id}, _, _, _, _, _, _, _, _)")
        prolog.assertz(f"car({car_id}, '{c['Brand']}', '{c['Model']}', {c['Class']}, {c['Level']}, {c['Fuel']}, '{c['Zone']}', {new_status}, {c['Price']})")
        
        return jsonify({'status': 'ok', 'message': 'Автомобиль отправлен на обслуживание'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/return_from_service/<int:car_id>', methods=['POST'])
def api_return_from_service(car_id):
    """Вернуть авто в строй"""
    try:
        # 1. СНАЧАЛА ПОЛУЧАЕМ ДАННЫЕ МАШИНЫ
        car_info = list(prolog.query(f"car({car_id}, Brand, Model, Class, Level, Fuel, Zone, _, Price)"))
        if not car_info:
            return jsonify({'status': 'error', 'message': 'Машина не найдена'})
            
        c = car_info[0]
        
        # 2. УДАЛЯЕМ СТАРУЮ ЗАПИСЬ И ДОБАВЛЯЕМ НОВУЮ (уровень 100, статус free)
        prolog.retract(f"car({car_id}, _, _, _, _, _, _, _, _)")
        prolog.assertz(f"car({car_id}, '{c['Brand']}', '{c['Model']}', {c['Class']}, 100, {c['Fuel']}, '{c['Zone']}', free, {c['Price']})")
        
        return jsonify({'status': 'ok', 'message': 'Автомобиль вернулся в строй'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})


if __name__ == '__main__':
    app.run(debug=True, port=5000)
    app.config['JSON_AS_ASCII'] = False