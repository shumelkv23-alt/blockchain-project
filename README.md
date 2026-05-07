# Blockchain Food Tracker

Веб-приложение для отслеживания цепочки поставок продуктов питания на основе блокчейна.

## Суть проекта

Каждый продукт проходит путь: ферма → переработка → логистика → магазин. На каждом этапе участник добавляет запись в блокчейн с данными своего шага. Блокчейн гарантирует, что история не была подделана: каждый блок содержит хэш предыдущего, и любое изменение данных ломает всю цепочку.

## Стек

- **Backend**: Python, FastAPI, Uvicorn
- **Frontend**: Vanilla JS, HTML, CSS
- **Хранение**: JSON-файл (`data/chain.json`)

## Структура

```
backend/
  app/
    block.py          # Класс блока, хэширование
    blockchain.py     # Цепочка блоков, верификация
    food_tracker.py   # Бизнес-логика, валидация участников
    routes.py         # REST API endpoints
    main.py           # FastAPI приложение
  tests/              # pytest тесты
frontend/
  index.html
  js/                 # api.js, form.js, chain.js, verify.js
  css/
```

## Участники цепочки

| Участник     | Обязательные поля                              |
|--------------|------------------------------------------------|
| `farm`       | product, location, weight                      |
| `processor`  | product_out, location, temperature             |
| `logistics`  | location, destination, vehicle                 |
| `store`      | location, temperature, weight, price           |

## Запуск

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Приложение будет доступно на `http://localhost:8000`.

## API

| Метод  | Путь                        | Описание                        |
|--------|-----------------------------|---------------------------------|
| POST   | `/event`                    | Добавить событие в цепочку      |
| GET    | `/batch/{batch_id}`         | История конкретной партии       |
| GET    | `/chain`                    | Полная цепочка блоков           |
| GET    | `/verify`                   | Проверка целостности цепочки    |

## Тесты

```bash
cd backend
pytest
```
