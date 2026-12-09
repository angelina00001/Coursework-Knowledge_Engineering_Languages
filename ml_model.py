import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, classification_report, confusion_matrix
)
import joblib
import os
import json
import time


# ГЕНЕРАЦИЯ СИНТЕТИЧЕСКИХ ДАННЫХ


def generate_data(n_samples=2000):
    """Генерация синтетических данных о спросе"""
    np.random.seed(42)

    zones = ['Центр', 'Север', 'Юг', 'Запад', 'Пригород']
    weathers = ['clear', 'rain', 'snow']
    days = ['weekday', 'weekend']

    data = {
        'hour': np.random.randint(0, 24, n_samples),
        'zone': np.random.choice(zones, n_samples),
        'day_type': np.random.choice(days, n_samples),
        'weather': np.random.choice(weathers, n_samples),
    }

    demand = []
    for i in range(n_samples):
        h = data['hour'][i]
        z = data['zone'][i]
        d = data['day_type'][i]
        w = data['weather'][i]

        score = 0
        if 7 <= h <= 10 or 17 <= h <= 20:
            score += 2
        if z in ['Центр', 'Север']:
            score += 2
        if d == 'weekend':
            score += 1
        if w in ['rain', 'snow']:
            score += 1

        if score >= 5:
            demand.append('high')
        elif score >= 3:
            demand.append('medium')
        else:
            demand.append('low')

    data['demand'] = demand
    return pd.DataFrame(data)


# ОБУЧЕНИЕ МОДЕЛИ С МЕТРИКАМИ


def train_model():
    """Обучение модели RandomForest с полными метриками"""
    print("=" * 60)
    print("ОБУЧЕНИЕ МОДЕЛИ ПРОГНОЗА СПРОСА")
    print("=" * 60)

    print("\n[1] Генерация данных...")
    df = generate_data(2000)
    df.to_csv('demand_data.csv', index=False)
    print(f"    Данные сохранены: {len(df)} строк")
    print(f"    Распределение классов:")
    print(df['demand'].value_counts().to_string())

    print("\n[2] Кодирование признаков...")
    df_encoded = pd.get_dummies(df, columns=['zone', 'day_type', 'weather'])
    X = df_encoded.drop('demand', axis=1)
    y = df_encoded['demand']
    print(f"    Признаков: {X.shape[1]}")

    print("\n[3] Разделение на обучающую и тестовую выборки...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"    Обучающая: {len(X_train)}")
    print(f"    Тестовая: {len(X_test)}")

    print("\n[4] Обучение RandomForest...")
    start = time.time()
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    train_time = time.time() - start
    print(f"    Время обучения: {train_time:.4f} сек")

    print("\n[5] Оценка модели...")
    y_pred = model.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average='weighted')
    recall = recall_score(y_test, y_pred, average='weighted')
    f1 = f1_score(y_test, y_pred, average='weighted')

    print(f"    Accuracy:  {accuracy:.4f}")
    print(f"    Precision: {precision:.4f}")
    print(f"    Recall:    {recall:.4f}")
    print(f"    F1-score:  {f1:.4f}")

    print("\n[6] Отчёт по классификации:")
    print(classification_report(y_test, y_pred))

    print("[7] Матрица ошибок:")
    print(confusion_matrix(y_test, y_pred))

    # Сохранение модели
    joblib.dump(model, 'demand_model.pkl')
    print("\n[8] Модель сохранена: demand_model.pkl")

    # Сохранение метрик в JSON (для сайта)
    metrics = {
        'accuracy': round(accuracy, 4),
        'precision': round(precision, 4),
        'recall': round(recall, 4),
        'f1_score': round(f1, 4),
        'train_time': round(train_time, 4),
        'n_samples': len(df),
        'n_features': X.shape[1],
        'n_train': len(X_train),
        'n_test': len(X_test)
    }
    with open('ml_metrics.json', 'w', encoding='utf-8') as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)
    print("[9] Метрики сохранены: ml_metrics.json")

    return model, metrics


# ПРОГНОЗ (для вызова с сайта)


def predict_demand(hour, zone, day_type, weather):
    """Прогноз спроса для заданных параметров (вызывается из Flask)"""
    if not os.path.exists('demand_model.pkl'):
        train_model()

    model = joblib.load('demand_model.pkl')

    # Создаём DataFrame с одним примером
    input_data = pd.DataFrame({
        'hour': [int(hour)],
        'zone': [zone],
        'day_type': [day_type],
        'weather': [weather]
    })

    # One-hot encoding
    input_encoded = pd.get_dummies(input_data)

    # Выравниваем колонки с обучающими (чтобы не было ошибки)
    # Загружаем колонки из сохраненного файла или генерируем заново
    df_train = generate_data(100) # Берем 100 строк только для получения списка колонок
    df_encoded = pd.get_dummies(df_train, columns=['zone', 'day_type', 'weather'])
    train_cols = df_encoded.drop('demand', axis=1).columns

    for col in train_cols:
        if col not in input_encoded.columns:
            input_encoded[col] = 0

    input_encoded = input_encoded[train_cols]

    prediction = model.predict(input_encoded)[0]
    return prediction


# ЗАПУСК


if __name__ == '__main__':
    model, metrics = train_model()

    print("\n" + "=" * 60)
    print("ПРИМЕРЫ ПРОГНОЗОВ")
    print("=" * 60)

    test_cases = [
        (8, 'Центр', 'weekday', 'clear'),
        (12, 'Центр', 'weekday', 'rain'),
        (23, 'Центр', 'weekday', 'clear'),
        (18, 'Север', 'weekday', 'rain'),
        (14, 'Юг', 'weekend', 'clear'),
    ]

    for hour, zone, day, weather in test_cases:
        result = predict_demand(hour, zone, day, weather)
        print(f"Час: {hour:2d} | Зона: {zone:8s} | "
              f"День: {day:8s} | Погода: {weather:5s} → Спрос: {result}")