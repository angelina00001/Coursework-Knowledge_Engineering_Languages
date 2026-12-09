% АВТОМОБИЛИ
car(2, 'Lamborghini', 'Aventador', supercar, 80, petrol, 'Центр', free, 35000).
car(3, 'Ferrari', 'SF90 Stradale', supercar, 90, hybrid, 'Север', free, 40000).
car(4, 'McLaren', '720S', supercar, 30, petrol, 'Юг', refueling, 38000).
car(5, 'Rolls-Royce', 'Phantom', luxury, 85, petrol, 'Центр', free, 45000).
car(6, 'Bentley', 'Continental GT', luxury, 75, petrol, 'Запад', free, 30000).
car(7, 'Porsche', '911 Turbo S', sport, 95, petrol, 'Север', free, 25000).
car(8, 'Aston Martin', 'DBS Superleggera', luxury, 20, petrol, 'Юг', refueling, 32000).
car(9, 'Mercedes', 'AMG GT Black Series', sport, 65, petrol, 'Центр', busy, 28000).
car(10, 'Pagani', 'Huayra', hypercar, 100, petrol, 'Запад', free, 55000).
car(11, 'Tesla', 'Model S Plaid', sport, 45, electric, 'Центр', charging, 20000).
car(12, 'Rimac', 'Nevera', hypercar, 70, electric, 'Север', free, 60000).
car(13, 'Porsche', 'Taycan Turbo S', sport, 60, electric, 'Запад', free, 22000).
car(14, 'McLaren', 'P1', hypercar, 85, hybrid, 'Центр', free, 48000).
car(1, 'Bugatti', 'Chiron', hypercar, 100, petrol, 'Центр', free, 50000).

% ПОЛЬЗОВАТЕЛИ
user(1, 'Иванов', 5.0, vip, 1000000).
user(2, 'Петрова', 4.9, premium, 500000).
user(3, 'Сидоров', 4.5, standard, 100000).
user(4, 'Козлов', 3.8, standard, 50000).
user(5, 'Морозов', 5.0, vip, 2000000).
user(6, 'Авдошина Ангелина Евгеньевна', 5, vip, 100000000).
user(7, 'Иван Золо', 3.2, premium, 10000).
user(8, 'Сафронова Марина', 5, vip, 100000000).

% ЗОНЫ
zone('Север', 'A', medium, elite, 0, 10).
zone('Запад', 'B', medium, business, -10, 0).
zone('Центр', 'A', high, elite, 0, 0).
zone('Юг', 'B', medium, business, 0, -10).
zone('Пригород', 'C', high, standard, 20, 20).

% ТАРИФЫ
tariff('VIP', 500, 25000, 200000).
tariff('Premium', 300, 15000, 120000).
tariff('Sport', 200, 10000, 80000).
tariff('Standard', 100, 5000, 40000).

% БРОНИРОВАНИЯ
booking(1, 1, 2, '10:00', '11:30', 'Центр', 'Север').
booking(2, 2, 3, '14:00', '16:00', 'Север', 'Центр').
booking(3, 3, 6, '09:00', '10:00', 'Запад', 'Юг').
booking(4, 5, 5, '18:00', '19:30', 'Центр', 'Запад').
booking(5, 1, 9, '20:00', '22:00', 'Центр', 'Север').
booking(6, 6, 1, '21:00', '03:20', 'Юг', 'Пригород').
booking(7, 1, 12, '10:00', '14:12', 'Пригород', 'Центр').
booking(8, 2, 1, '11:00', '13:12', 'Пригород', 'Север').
booking(9, 4, 7, '10:00', '03:20', 'Пригород', 'Центр').
booking(10, 4, 7, '19:00', '03:20', 'Пригород', 'Юг').
booking(11, 5, 14, '15:10', '17:40', 'Центр', 'Запад').
booking(12, 8, 1, '10:00', '03:20', 'Пригород', 'Центр').
booking(13, 5, 10, '10:00', '03:20', 'Юг', 'Пригород').

% GPS
gps(1, 0, 0, '10:00').
gps(1, 0, 5, '10:30').
gps(1, 0, 10, '11:30').
gps(2, 0, 10, '14:00').
gps(2, 0, 5, '15:00').
gps(2, 0, 0, '16:00').
gps(3, -10, 0, '09:00').
gps(3, -5, -5, '09:30').
gps(3, 0, -10, '10:00').
gps(4, 0, 0, '18:00').
gps(4, -5, 0, '18:45').
gps(4, -10, 0, '19:30').
gps(5, 0, 0, '20:00').
gps(5, 0, 5, '21:00').
gps(5, 0, 10, '22:00').
gps(6, 0, -10, '21:00').
gps(6, 10, 5, 'середина').
gps(6, 20, 20, '03:20').
gps(7, 20, 20, '10:00').
gps(7, 10, 10, 'середина').
gps(7, 0, 0, '14:12').
gps(8, 20, 20, '11:00').
gps(8, 10, 15, 'середина').
gps(8, 0, 10, '13:12').
gps(9, 20, 20, '10:00').
gps(9, 10, 10, 'середина').
gps(9, 0, 0, '03:20').
gps(10, 20, 20, '19:00').
gps(10, 10, 5, 'середина').
gps(10, 0, -10, '03:20').
gps(11, 0, 0, '15:10').
gps(11, -5, 0, 'середина').
gps(11, -10, 0, '17:40').
gps(12, 20, 20, '10:00').
gps(12, 10, 10, 'середина').
gps(12, 0, 0, '03:20').
gps(13, 0, -10, '10:00').
gps(13, 10, 5, 'середина').
gps(13, 20, 20, '03:20').

% ИСТОРИЯ
history(8, 'Центр', weekday, clear, high).
history(12, 'Центр', weekday, rain, high).
history(23, 'Центр', weekday, clear, low).
history(8, 'Север', weekday, clear, medium).
history(18, 'Север', weekday, rain, high).
history(14, 'Юг', weekend, clear, medium).
history(20, 'Запад', weekend, snow, low).
history(15, 'Центр', weekday, clear, high).
history(10, 'Пригород', weekday, clear, high).

history(10, 'Юг', weekday, clear, medium).
