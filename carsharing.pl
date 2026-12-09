:- encoding(utf8).
:- set_prolog_flag(encoding, utf8).

:- dynamic car/9.
:- dynamic user/5.
:- dynamic zone/6.
:- dynamic booking/7.
:- dynamic gps/4.
:- dynamic history/5.
:- dynamic demand_prediction/3.
:- dynamic tariff/4.
:- consult('C:/Users/Ангелина/Downloads/carsharing_project/data.pl').


% ПРАВИЛА

% РЕКОМЕНДАЦИЯ АВТОМОБИЛЯ

recommend_car(Zone, Car) :-
    car(Car, _, _, _, Level, _, Zone, free, _),
    Level > 50.

recommend_hypercar(User, Car) :-
    user(User, _, Rating, vip, _),
    Rating >= 4.9,
    car(Car, _, _, hypercar, _, _, _, free, _).

recommend_premium(User, Car) :-
    user(User, _, Rating, premium, _),
    Rating > 4.7,
    car(Car, _, _, luxury, _, _, _, free, _).


% РАСЧЁТ СТОИМОСТИ


calculate_price(Tariff, Minutes, Price) :-
    tariff(Tariff, PricePerMin, _, _),
    Price is PricePerMin * Minutes.

calculate_price_hour(Tariff, Hours, Price) :-
    tariff(Tariff, _, PricePerHour, _),
    Price is PricePerHour * Hours.

calculate_price_class(Car, Hours, Price) :-
    car(Car, _, _, _, _, _, _, _, PricePerHour),
    Price is PricePerHour * Hours.


% ПРОГНОЗ СПРОСА


predict_demand(Zone, high) :- zone(Zone, _, high, _, _, _).
predict_demand(Zone, medium) :- zone(Zone, _, medium, _, _, _).
predict_demand(Zone, low) :- zone(Zone, _, low, _, _, _).

predict_demand_history(Hour, Zone, Demand) :-
    history(Hour, Zone, _, _, Demand).


% ДИНАМИЧЕСКОЕ ЦЕНООБРАЗОВАНИЕ


dynamic_price(Zone, BasePrice, FinalPrice) :-
    zone(Zone, _, high, _, _, _),
    FinalPrice is BasePrice * 1.5.
dynamic_price(Zone, BasePrice, FinalPrice) :-
    zone(Zone, _, medium, _, _, _),
    FinalPrice is BasePrice * 1.2.
dynamic_price(Zone, BasePrice, BasePrice) :-
    zone(Zone, _, low, _, _, _).


% ПЕРЕБАЛАНСИРОВКА


recommend_rebalance(Zone, Count) :-
    zone(Zone, _, high, _, _, _),
    findall(Car, car(Car, _, _, _, _, _, Zone, _, _), Cars),
    length(Cars, Count),
    Count < 3.

rebalance(FromZone, ToZone, Count) :-
    zone(FromZone, _, low, _, _, _),
    zone(ToZone, _, high, _, _, _),
    findall(Car, car(Car, _, _, _, _, _, FromZone, free, _), Cars),
    length(Cars, Count),
    Count > 0.

rebalance_elite(FromZone, ToZone, Car) :-
    zone(FromZone, _, _, business, _, _),
    zone(ToZone, _, _, elite, _, _),
    car(Car, _, _, luxury, _, _, FromZone, free, _).


% ПРОВЕРКА СОСТОЯНИЯ


is_free(Car) :-
    car(Car, _, _, _, _, _, _, free, _),
    \+ booking(_, _, Car, _, _, _, _).

need_refuel(Car) :-
    car(Car, _, _, _, Level, petrol, _, _, _),
    Level < 20.

need_charge(Car) :-
    car(Car, _, _, _, Level, electric, _, _, _),
    Level < 20.

need_service(Car) :-
    car(Car, _, _, _, Level, hybrid, _, _, _),
    Level < 20.

suitable_for_long_trip(Car) :-
    car(Car, _, _, _, Level, _, _, _, _),
    Level > 70.

is_electric(Car) :- car(Car, _, _, _, _, electric, _, _, _).
is_petrol(Car) :- car(Car, _, _, _, _, petrol, _, _, _).
is_hybrid(Car) :- car(Car, _, _, _, _, hybrid, _, _, _).


% АНАЛИЗ ДАННЫХ (рекурсивные правила)


count_bookings(User, Count) :-
    findall(B, booking(B, User, _, _, _, _, _), Bookings),
    length(Bookings, Count).

avg_charge(Zone, Avg) :-
    findall(Level, car(_, _, _, _, Level, _, Zone, _, _), Levels),
    sum_list(Levels, Sum),
    length(Levels, Len),
    Len > 0,
    Avg is Sum / Len.

count_by_class(Class, Count) :-
    findall(Car, car(Car, _, _, Class, _, _, _, _, _), Cars),
    length(Cars, Count).

avg_speed(BookingID, Speed) :-
    findall((X, Y), gps(BookingID, X, Y, _), Points),
    length(Points, N),
    N > 1,
    Speed is N * 10.


% ОБСЛУЖИВАНИЕ VIP-КЛИЕНТОВ


recommend_tariff(User, Tariff) :-
    user(User, _, Rating, vip, _),
    Rating >= 4.9,
    Tariff = 'VIP'.
recommend_tariff(User, Tariff) :-
    user(User, _, Rating, premium, _),
    Rating > 4.7,
    Tariff = 'Premium'.
recommend_tariff(User, Tariff) :-
    user(User, _, Rating, standard, _),
    Rating =< 4.7,
    Tariff = 'Standard'.

nearest_free_car(Zone, Car) :-
    car(Car, _, _, _, _, _, Zone, free, _),
    is_free(Car).

can_afford(User, Car, Hours) :-
    user(User, _, _, _, Balance),
    car(Car, _, _, _, _, _, _, _, PricePerHour),
    Cost is PricePerHour * Hours,
    Balance >= Cost.

% Авто, которые клиент может позволить на 2 часа
available_cars(User, Car) :-
    user(User, _, _, _, Balance),
    car(Car, _, _, _, _, _, _, free, PricePerHour),
    Cost is PricePerHour * 2,
    Balance >= Cost.

% Клиенты, которые могут позволить конкретное авто на 2 часа
suitable_users_for_car(Car, User) :-
    car(Car, _, _, _, _, _, _, free, PricePerHour),
    user(User, _, _, _, Balance),
    Cost is PricePerHour * 2,
    Balance >= Cost.

% Рекомендуемые авто для клиента (с учётом его статуса)
recommended_for_user(User, Car) :-
    user(User, _, Rating, Status, _),
    car(Car, _, _, Class, Level, _, _, free, _),
    Level > 50,
    (Status = vip, Class = hypercar
    ; Status = vip, Class = supercar
    ; Status = premium, Class = luxury
    ; Status = premium, Class = supercar
    ; Status = standard, Class = sport).

% Все правила, которые не были задействованы
% Полная информация о клиенте
user_full_info(User, Name, Rating, Status, Balance, BookingsCount, AvailableCars) :-
    user(User, Name, Rating, Status, Balance),
    findall(B, booking(B, User, _, _, _, _, _), Bookings),
    length(Bookings, BookingsCount),
    findall(C, available_cars(User, C), Cars),
    length(Cars, AvailableCars).

% МЕХАНИЗМЫ ЛОГИЧЕСКОГО ВЫВОДА

% ПРЯМОЙ ВЫВОД (forward inference)
% Добавляет новые факты на основе существующих


forward_inference :-
    % Если авто нужно заправить → добавить факт
    forall(
        (car(Car, _, _, _, Level, petrol, _, _, _), Level < 20),
        assertz(needs_refuel_now(Car))
    ),
    % Если авто нужно зарядить → добавить факт
    forall(
        (car(Car, _, _, _, Level, electric, _, _, _), Level < 20),
        assertz(needs_charge_now(Car))
    ),
    % Если зона с высоким спросом → добавить факт
    forall(
        zone(Zone, _, high, _, _, _),
        assertz(high_demand_zone(Zone))
    ).

% Очистка прямого вывода
clear_forward :-
    retractall(needs_refuel_now(_)),
    retractall(needs_charge_now(_)),
    retractall(high_demand_zone(_)).


% ОБРАТНЫЙ ВЫВОД (backward) — это стандартный режим Prolog
% Prolog сам ищет доказательство от цели к фактам
% (все правила выше работают в обратном режиме)

% РЕКУРСИВНЫЕ ПРАВИЛА


sum_list([], 0).
sum_list([H|T], Sum) :-
    sum_list(T, Rest),
    Sum is H + Rest.

% Поиск всех достижимых зон (рекурсивно)
reachable_zone(Zone1, Zone2) :-
    zone(Zone1, _, _, _, X1, Y1),
    zone(Zone2, _, _, _, X2, Y2),
    Distance is abs(X2 - X1) + abs(Y2 - Y1),
    Distance > 0,
    Distance =< 20.

% ГИБРИДНЫЙ МЕХАНИЗМ ВЫВОДА

% Гибрид: ML-прогноз спроса + Prolog-правила
% ML-прогноз сохраняется в факты demand_prediction/3
% Prolog использует их для принятия решений

hybrid_recommend_rebalance(Zone, Count, Explanation) :-
    demand_prediction(Zone, high, _),
    findall(Car, car(Car, _, _, _, _, _, Zone, _, _), Cars),
    length(Cars, Count),
    Count < 3,
    atomic_list_concat(['ML-прогноз: высокий спрос в зоне ', Zone,
                        '. Машин: ', Count,
                        '. Рекомендуется перебалансировка.'], Explanation).

hybrid_dynamic_price(Zone, BasePrice, FinalPrice, Explanation) :-
    demand_prediction(Zone, Demand, _),
    (Demand = high -> Multiplier = 1.5
    ; Demand = medium -> Multiplier = 1.2
    ; Multiplier = 1.0),
    FinalPrice is BasePrice * Multiplier,
    atomic_list_concat(['ML-прогноз спроса: ', Demand,
                        '. Коэффициент: ', Multiplier], Explanation).

% МОДУЛЬ ОБЪЯСНЕНИЙ

% Объяснение: почему рекомендовано авто
explain_recommend_car(_, Car, Explanation) :-
    car(Car, Brand, Model, Class, Level, Fuel, Zone, Status, Price),
    status_text(Status, StatusText),
    recommendation_text(Status, Level, Recommendation),
    atomic_list_concat(['Авто ', Brand, ' ', Model,
                        ' (класс: ', Class,
                        ', топливо: ', Fuel,
                        ') находится в зоне ', Zone,
                        ', уровень: ', Level,
                        '%, цена/час: ', Price,
                        ' руб. Статус: ', StatusText,
                        '. ', Recommendation], Explanation).

% Перевод статуса на русский
status_text(free, 'свободен').
status_text(busy, 'занят').
status_text(charging, 'на зарядке').
status_text(refueling, 'на заправке').

% Рекомендация в зависимости от статуса и уровня
recommendation_text(free, Level, 'Автомобиль доступен для бронирования.') :-
    Level > 50, !.
recommendation_text(free, Level, 'Автомобиль доступен, но уровень ниже 50% — рекомендуется короткая поездка.') :-
    Level =< 50, !.
recommendation_text(busy, _, 'Автомобиль занят, скоро освободится.').
recommendation_text(charging, _, 'Автомобиль на зарядке, будет доступен после зарядки.').
recommendation_text(refueling, _, 'Автомобиль на заправке, будет доступен после заправки.').

% Объяснение: почему нужна перебалансировка
explain_rebalance(Zone, Count, Explanation) :-
    zone(Zone, _, high, _, _, _),
    findall(Car, car(Car, _, _, _, _, _, Zone, _, _), Cars),
    length(Cars, Count),
    atomic_list_concat(['Зона ', Zone,
                        ' имеет ВЫСОКИЙ спрос, но только ', Count,
                        ' машин. Требуется перебалансировка.'], Explanation).

% Объяснение: почему такой прогноз спроса
explain_demand(Zone, Demand, Explanation) :-
    zone(Zone, _, Demand, _, _, _),
    (Demand = high -> Reason = 'высокий спрос (много бронирований)'
    ; Demand = medium -> Reason = 'средний спрос (умеренная активность)'
    ; Reason = 'низкий спрос (мало бронирований)'),
    atomic_list_concat(['Зона ', Zone, ': ', Reason], Explanation).

% Объяснение: почему такая цена
explain_price(Zone, BasePrice, FinalPrice, Explanation) :-
    zone(Zone, _, Demand, _, _, _),
    (Demand = high -> Multiplier = 1.5
    ; Demand = medium -> Multiplier = 1.2
    ; Multiplier = 1.0),
    FinalPrice is BasePrice * Multiplier,
    atomic_list_concat(['Базовая цена: ', BasePrice,
                        ' руб. Спрос: ', Demand,
                        '. Коэффициент: ', Multiplier,
                        '. Итоговая цена: ', FinalPrice, ' руб.'], Explanation).

% Объяснение: почему авто нужно зарядить/заправить
explain_need_service(Car, Explanation) :-
    car(Car, Brand, Model, _, Level, Fuel, _, _, _),
    Level < 20,
    atomic_list_concat(['Авто ', Brand, ' ', Model,
                        ' (топливо: ', Fuel,
                        ') имеет уровень ', Level,
                        '%, что ниже 20%. Требуется обслуживание.'], Explanation).


% РАСШИРЕННЫЕ ПРАВИЛА ДЛЯ ОТОБРАЖЕНИЯ

% ТАРИФЫ

% Полная информация о тарифе
tariff_info(Name, PricePerMin, PricePerHour, PricePerDay) :-
    tariff(Name, PricePerMin, PricePerHour, PricePerDay).

% Рекомендация тарифа по классу авто
tariff_for_class(hypercar, 'VIP').
tariff_for_class(supercar, 'Premium').
tariff_for_class(luxury, 'Premium').
tariff_for_class(sport, 'Sport').


% ИСТОРИЧЕСКИЕ ДАННЫЕ

% Полная информация об истории
history_info(Hour, Zone, DayType, Weather, Demand) :-
    history(Hour, Zone, DayType, Weather, Demand).

% Перевод дня недели
day_type_text(weekday, 'Будний').
day_type_text(weekend, 'Выходной').

% Перевод погоды
weather_text(clear, 'Ясно').
weather_text(rain, 'Дождь').
weather_text(snow, 'Снег').

% Перевод спроса
demand_text(high, 'Высокий').
demand_text(medium, 'Средний').
demand_text(low, 'Низкий').

% История с переводом на русский
history_full(Hour, Zone, DayTypeText, WeatherText, DemandText) :-
    history(Hour, Zone, DayType, Weather, Demand),
    day_type_text(DayType, DayTypeText),
    weather_text(Weather, WeatherText),
    demand_text(Demand, DemandText).


% GPS-ДАННЫЕ И АНАЛИЗ ПЕРЕМЕЩЕНИЙ


% Все GPS-точки для бронирования
gps_points(BookingID, Points) :-
    findall((X, Y, T), gps(BookingID, X, Y, T), Points).

% Количество GPS-точек
gps_count(BookingID, Count) :-
    findall(_, gps(BookingID, _, _, _), Points),
    length(Points, Count).

% Расстояние между двумя точками (манхэттенское)
distance(X1, Y1, X2, Y2, Dist) :-
    Dist is abs(X2 - X1) + abs(Y2 - Y1).

% Общее расстояние маршрута
route_distance(BookingID, TotalDist) :-
    gps_points(BookingID, Points),
    Points = [First|Rest],
    route_distance_helper(Rest, First, 0, TotalDist).

route_distance_helper([], _, Acc, Acc).
route_distance_helper([(X2, Y2, _)|T], (X1, Y1, _), Acc, Total) :-
    distance(X1, Y1, X2, Y2, D),
    NewAcc is Acc + D,
    route_distance_helper(T, (X2, Y2, _), NewAcc, Total).

% Средняя скорость (условная)
avg_speed(BookingID, Speed) :-
    gps_count(BookingID, N),
    N > 1,
    route_distance(BookingID, Dist),
    Speed is Dist / (N - 1).

% Маршрут с полной информацией
route_info(BookingID, Start, Finish, Distance, Speed) :-
    gps_points(BookingID, Points),
    Points = [(X1, Y1, T1)|_],
    last(Points, (X2, Y2, T2)),
    Start = (X1, Y1, T1),
    Finish = (X2, Y2, T2),
    route_distance(BookingID, Distance),
    avg_speed(BookingID, Speed).

% Последний элемент списка
last([X], X).
last([_|T], X) :- last(T, X).


% МЕТЕОДАННЫЕ


% Статистика по погоде
weather_stats(Weather, Count) :-
    findall(H, history(H, _, _, Weather, _), Hours),
    length(Hours, Count).

% Все типы погоды
all_weathers([clear, rain, snow]).


% КАЛЕНДАРЬ СОБЫТИЙ


% Статистика по дням
day_stats(DayType, Count) :-
    findall(H, history(H, _, DayType, _, _), Hours),
    length(Hours, Count).

% Все типы дней
all_day_types([weekday, weekend]).


% ПОЛНАЯ ИНФОРМАЦИЯ О БРОНИРОВАНИИ


% Полная информация о бронировании с GPS и историей
booking_full(BookingID, User, Car, T1, T2, Z1, Z2, GPSPoints, AvgSpeed) :-
    booking(BookingID, User, Car, T1, T2, Z1, Z2),
    gps_count(BookingID, GPSPoints),
    avg_speed(BookingID, AvgSpeed).


% ДИНАМИЧЕСКАЯ ЛОГИКА (УМНОЕ ПЕРЕМЕЩЕНИЕ)


% Машина доступна клиенту, только если она в той же зоне
free_cars_in_zone(Zone, Car) :-
    car(Car, _, _, _, Level, _, Zone, free, _),
    Level > 20. 

% Перемещение машины в новую зону после завершения поездки
update_car_location(CarID, NewZone) :-
    retract(car(CarID, Brand, Model, Class, Level, Fuel, _, Status, Price)),
    assertz(car(CarID, Brand, Model, Class, Level, Fuel, NewZone, Status, Price)).

% Пересчет спроса в зоне на основе количества поездок
update_zone_demand(Zone) :-
    findall(B, booking(B, _, _, _, _, Zone, _), Bookings),
    length(Bookings, Count),
    zone(Zone, Tariff, _, Prestige, X, Y), % Получаем остальные данные зоны
    (   Count >= 3 -> NewDemand = high
    ;   Count >= 1 -> NewDemand = medium
    ;   NewDemand = low
    ),
    retract(zone(Zone, Tariff, _, Prestige, X, Y)),
    assertz(zone(Zone, Tariff, NewDemand, Prestige, X, Y)).


% ОБСЛУЖИВАНИЕ АВТОПАРКА


% Отправить машину на заправку/зарядку
send_to_service(CarID) :-
    retract(car(CarID, Brand, Model, Class, Level, Fuel, Zone, _, Price)),
    (   Fuel == electric -> NewStatus = charging
    ;   NewStatus = refueling
    ),
    assertz(car(CarID, Brand, Model, Class, Level, Fuel, Zone, NewStatus, Price)).

% Вернуть машину в строй (полный бак/заряд)
return_from_service(CarID) :-
    retract(car(CarID, Brand, Model, Class, Level, Fuel, Zone, _, Price)),
    assertz(car(CarID, Brand, Model, Class, 100, Fuel, Zone, free, Price)).