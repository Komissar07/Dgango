# Фикстуры проекта

## Описание

Проект включает готовые фикстуры для быстрого старта и тестирования. Все фикстуры соответствуют тематике интернет-магазина пивоваренных ингредиентов "Hop & Barley".

## Структура фикстур

### Пользователи (`users/fixtures/users.json`)

- **testuser** / `testpass123` - обычный пользователь
- **brewer** / `brewer123` - пользователь-пивовар
- **admin** / `admin123` - суперпользователь (администратор)

### Категории (`products/fixtures/products.json`)

1. **Хмель** (Hops) - различные сорта хмеля
2. **Солод** (Malt) - различные виды солода
3. **Дрожжи** (Yeast) - дрожжевые культуры
4. **Наборы** (Kits) - готовые наборы для варки пива

### Товары (`products/fixtures/products.json`)

#### Хмель (5 товаров)
- Citra Hops - $12.99
- Cascade Hops - $11.99
- Centennial Hops - $11.50
- Mosaic Hops - $13.99
- Saaz Hops - $10.99

#### Солод (4 товара)
- Pilsner Malt - $8.99
- Maris Otter Malt - $9.50
- Caramel Malt - $7.99
- Unmalted Wheat - $6.99

#### Дрожжи (2 товара)
- Imperial Organic Yeast A07 - $8.99
- Safale US-05 Yeast - $4.99

#### Наборы (1 товар)
- West Coast IPA - All-Grain Kit - $60.00

### Заказы (`orders/fixtures/orders.json`)

- **Заказ #1** (testuser, статус: paid) - 2 товара (Citra Hops, Mosaic Hops)
- **Заказ #2** (brewer, статус: delivered) - 1 товар (West Coast IPA Kit)
- **Заказ #3** (testuser, статус: pending) - 2 товара (Pilsner Malt, Safale US-05 Yeast x2)

### Отзывы (`reviews/fixtures/reviews.json`)

- Отзыв на Citra Hops (testuser, 5 звезд)
- Отзыв на West Coast IPA Kit (brewer, 5 звезд)
- Отзыв на Mosaic Hops (testuser, 4 звезды)
- Отзыв на Safale US-05 Yeast (testuser, 5 звезд)

## Загрузка фикстур

### Автоматическая загрузка

Фикстуры загружаются автоматически при первом запуске через Docker Compose:

```bash
docker-compose up --build
```

Скрипт `load_fixtures.py` проверяет наличие данных и загружает фикстуры только если база данных пуста.

### Ручная загрузка

Для загрузки фикстур вручную:

```bash
docker-compose exec web python load_fixtures.py
```

Для принудительной перезагрузки (с очисткой существующих данных):

```bash
docker-compose exec web python load_fixtures.py --force
```

### Загрузка отдельных фикстур

```bash
# Пользователи
docker-compose exec web python manage.py loaddata users/fixtures/users.json

# Товары
docker-compose exec web python manage.py loaddata products/fixtures/products.json

# Заказы
docker-compose exec web python manage.py loaddata orders/fixtures/orders.json

# Отзывы
docker-compose exec web python manage.py loaddata reviews/fixtures/reviews.json
```

## Важные замечания

1. **Пароли**: Скрипт `load_fixtures.py` автоматически устанавливает правильные пароли для всех пользователей из фикстур.

2. **Порядок загрузки**: Фикстуры должны загружаться в правильном порядке:
   - Сначала пользователи
   - Затем товары (категории и продукты)
   - Потом заказы
   - И наконец отзывы

3. **Проверка данных**: Скрипт проверяет наличие данных перед загрузкой, чтобы избежать дублирования.

4. **Суперпользователь**: Пользователь `admin` создается как суперпользователь и может войти в админ-панель.

## Использование тестовых данных

После загрузки фикстур вы можете:

1. Войти как тестовый пользователь:
   - Веб: http://localhost:8000/users/login/
   - API: `POST /api/users/login/` с credentials

2. Просмотреть товары:
   - Веб: http://localhost:8000/
   - API: `GET /api/products/`

3. Создать заказ:
   - Добавить товары в корзину
   - Оформить заказ через `/orders/checkout/`

4. Оставить отзыв:
   - Только на товары, которые были куплены
   - API: `POST /api/products/<id>/reviews/`

5. Войти в админ-панель:
   - http://localhost:8000/admin/
   - Логин: `admin`, Пароль: `admin123`

