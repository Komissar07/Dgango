# Интернет-магазин на Django/DRF

Полнофункциональный интернет-магазин на Django с REST API, построенный на Django REST Framework и PostgreSQL.

## Описание

Проект включает:
- **Веб-интерфейс** (Django, шаблоны, сессии) для пользователей
- **REST API** (DRF, JWT) для внешних клиентов
- **Админ-панель** с аналитикой
- **Docker Compose** для развертывания

## Технологии

- Django 5.2.9
- Django REST Framework 3.16.1
- PostgreSQL 17.5
- JWT аутентификация (djangorestframework-simplejwt)
- Swagger/OpenAPI документация (drf-spectacular)
- Docker & Docker Compose
- Nginx

## Структура проекта

```
myshop/
├── config/          # Настройки проекта (settings, urls, wsgi)
├── products/        # Товары и категории
├── orders/          # Заказы и оформление
├── users/           # Пользователи и аутентификация
├── reviews/         # Отзывы о товарах
├── cart/            # Корзина покупок
├── templates/       # HTML шаблоны
├── static/          # Статические файлы (CSS, JS, изображения)
├── tests/           # Тесты
├── deploy/          # Конфигурация Nginx
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## Установка и запуск

### Через Docker Compose (рекомендуется)

1. Клонируйте репозиторий:
```bash
git clone <repository-url>
cd myshop
```

2. Создайте файл `.env` (опционально) для переменных окружения:
```env
POSTGRES_DB=myshop
POSTGRES_USER=myshop
POSTGRES_PASSWORD=myshop
POSTGRES_HOST=db
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

3. Запустите проект:
```bash
docker-compose up --build
```

4. Проект будет доступен по адресу: http://localhost:8000

**Примечание:** Фикстуры загружаются автоматически при первом запуске. Тестовые пользователи:
- `testuser` / `testpass123`
- `brewer` / `brewer123`
- `admin` / `admin123` (суперпользователь)

Если нужно перезагрузить фикстуры:
```bash
docker-compose exec web python load_fixtures.py
```

Или создать нового суперпользователя:
```bash
docker-compose exec web python manage.py createsuperuser
```

### Фикстуры

Проект включает готовые фикстуры для тестирования:
- **Пользователи**: 3 тестовых пользователя (testuser, brewer, admin)
- **Категории**: Хмель, Солод, Дрожжи, Наборы
- **Товары**: 12 продуктов (хмель, солод, дрожжи, наборы для пивоварения)
- **Заказы**: 3 тестовых заказа
- **Отзывы**: 4 отзыва на товары

Фикстуры загружаются автоматически при первом запуске через Docker Compose.

### Локальная установка

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Настройте PostgreSQL и создайте базу данных

3. Настройте переменные окружения или отредактируйте `config/settings.py`

4. Примените миграции:
```bash
python manage.py migrate
```

5. Создайте суперпользователя:
```bash
python manage.py createsuperuser
```

6. Соберите статические файлы:
```bash
python manage.py collectstatic
```

7. Запустите сервер:
```bash
python manage.py runserver
```

## Основные эндпоинты

### Веб-интерфейс
- `/` - Главная страница (каталог товаров)
- `/products/<slug>/` - Детальная страница товара
- `/cart/` - Корзина покупок
- `/orders/checkout/` - Оформление заказа
- `/users/login/` - Вход
- `/users/register/` - Регистрация
- `/users/account/` - Личный кабинет
- `/admin/` - Админ-панель

### REST API

#### Товары
- `GET /api/products/` - Список товаров (пагинация, фильтрация, поиск)
- `GET /api/products/<id>/` - Детальная информация о товаре
- `GET /api/products/<id>/reviews/` - Отзывы о товаре
- `POST /api/products/<id>/reviews/` - Создать отзыв (требует JWT)

#### Заказы
- `GET /api/orders/` - Список заказов пользователя (требует JWT)
- `POST /api/orders/` - Создать заказ (требует JWT)
- `GET /api/orders/<id>/` - Детальная информация о заказе (требует JWT)
- `PATCH /api/orders/<id>/` - Обновить статус заказа (требует JWT)
- `DELETE /api/orders/<id>/` - Отменить заказ (требует JWT)

#### Пользователи
- `POST /api/users/register/` - Регистрация нового пользователя
- `POST /api/users/login/` - Получить JWT токены
- `POST /api/users/token/refresh/` - Обновить access токен
- `GET /api/users/profile/` - Профиль текущего пользователя (требует JWT)

#### Корзина
- `GET /api/cart/` - Содержимое корзины
- `POST /api/cart/` - Добавить товар в корзину
- `PATCH /api/cart/<product_id>/` - Изменить количество товара
- `DELETE /api/cart/<product_id>/` - Удалить товар из корзины

#### Отзывы
- `GET /api/reviews/` - Список отзывов
- `GET /api/reviews/?product=<id>` - Отзывы по товару
- `POST /api/reviews/` - Создать отзыв (требует JWT)

#### Документация
- `GET /api/docs/` - Swagger UI документация
- `GET /api/schema/` - OpenAPI схема

## JWT Аутентификация

### Получение токенов

1. Зарегистрируйте пользователя:
```bash
curl -X POST http://localhost:8000/api/users/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123"
  }'
```

2. Получите токены:
```bash
curl -X POST http://localhost:8000/api/users/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpass123"
  }'
```

Ответ:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Использование токенов

Добавьте заголовок `Authorization: Bearer <access_token>` к запросам:

```bash
curl -X GET http://localhost:8000/api/orders/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..."
```

### Обновление токена

```bash
curl -X POST http://localhost:8000/api/users/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }'
```

## Примеры API запросов

### Создание заказа

```bash
curl -X POST http://localhost:8000/api/orders/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "shipping_address": "Москва, ул. Примерная, д. 1",
    "items": [
      {
        "product": 1,
        "quantity": 2,
        "price": "100.00"
      }
    ]
  }'
```

### Добавление товара в корзину

```bash
curl -X POST http://localhost:8000/api/cart/ \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1,
    "quantity": 2
  }'
```

### Создание отзыва

```bash
curl -X POST http://localhost:8000/api/products/1/reviews/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "rating": 5,
    "comment": "Отличный товар!"
  }'
```

## Тестирование

Запуск всех тестов:
```bash
python manage.py test
```

Или через Docker:
```bash
docker-compose exec web python manage.py test
```

Запуск конкретного теста:
```bash
python manage.py test tests.test_api
```

## Линтеры и проверка кода

### flake8
```bash
flake8 .
```

### mypy (типизация)
```bash
mypy .
```

## Переменные окружения

| Переменная | Описание | По умолчанию |
|-----------|----------|--------------|
| `POSTGRES_DB` | Имя базы данных | `myshop` |
| `POSTGRES_USER` | Пользователь БД | `myshop` |
| `POSTGRES_PASSWORD` | Пароль БД | `myshop` |
| `POSTGRES_HOST` | Хост БД | `db` |
| `POSTGRES_PORT` | Порт БД | `5432` |
| `DJANGO_SECRET_KEY` | Секретный ключ Django | (генерируется) |
| `DJANGO_DEBUG` | Режим отладки | `true` |
| `DJANGO_ALLOWED_HOSTS` | Разрешенные хосты | `localhost,127.0.0.1` |
| `EMAIL_HOST` | SMTP сервер | `smtp.gmail.com` |
| `EMAIL_PORT` | SMTP порт | `587` |
| `EMAIL_USE_TLS` | Использовать TLS | `true` |
| `EMAIL_HOST_USER` | Email пользователь | - |
| `EMAIL_HOST_PASSWORD` | Email пароль | - |
| `DEFAULT_FROM_EMAIL` | Email отправителя | `noreply@myshop.com` |
| `ADMIN_EMAIL` | Email администратора | - |

## Функциональность

### ✅ Реализовано

- Каталог товаров с фильтрацией, поиском и сортировкой
- Детальная страница товара с отзывами
- Корзина покупок (сессионная)
- Оформление заказа с email уведомлениями
- Личный кабинет (история заказов, редактирование профиля, смена пароля)
- Админ-панель с аналитикой
- REST API с JWT аутентификацией
- Swagger документация
- Проверка покупки перед оставлением отзыва
- Валидация рейтинга (1-5)
- Транзакции при создании заказа
- Email уведомления

### Особенности

- **Безопасность**: JWT токены, проверка прав доступа, валидация данных
- **Производительность**: Оптимизация запросов (select_related, prefetch_related)
- **Аналитика**: Агрегаты и аннотации в админке
- **Документация**: Автоматическая Swagger документация

## Лицензия

MIT

## Автор

Проект создан в рамках учебного задания по Django/DRF.
