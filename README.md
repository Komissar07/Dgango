# Интернет-магазин на Django/DRF

Полнофункциональный интернет-магазин на Django с REST API, построенный на Django REST Framework и PostgreSQL.

## Описание

Проект включает:
- **Веб-интерфейс** (Django, шаблоны, сессии) для пользователей
- **REST API** (DRF, JWT) для внешних клиентов
- **Админ-панель** с аналитикой
- **Docker Compose** для развертывания

## Технологии

- Python 3.12
- Django 5.2.9
- Django REST Framework 3.16.1
- PostgreSQL 17.5
- JWT аутентификация (djangorestframework-simplejwt)
- Swagger/OpenAPI документация (drf-spectacular)
- Docker & Docker Compose
- Nginx
- Gunicorn

## Структура проекта

```
myshop/
├── config/                  # Настройки проекта (settings, urls, wsgi)
│   ├── settings.py          # Основной файл настроек Django
│   ├── urls.py              # Главная конфигурация URL-путей
│   └── wsgi.py              # WSGI конфигурация для развертывания
├── products/                # Приложение товаров и категорий
│   ├── models.py            # Модели Product и Category
│   ├── views.py             # ViewSets для API и представления для веба
│   ├── serializers.py       # Сериализаторы для DRF
│   ├── urls.py              # URL-пути веб-интерфейса
│   └── api_urls.py          # URL-пути REST API
├── orders/                  # Приложение заказов
├── users/                   # Приложение пользователей и аутентификации
├── reviews/                 # Приложение отзывов о товарах
├── cart/                    # Приложение корзины покупок
├── templates/               # HTML шаблоны для веб-интерфейса
├── static/                  # Статические файлы (CSS, JS, изображения)
├── media/                   # Загруженные медиа файлы (изображения товаров)
├── staticfiles/             # Собранные статические файлы
├── tests/                   # Тесты для всех приложений
├── deploy/                  # Конфигурация Nginx и развертывания
├── fixtures/                # JSON фикстуры для тестовых данных
├── manage.py                # Утилита управления Django
├── load_fixtures.py         # Скрипт загрузки тестовых данных
├── entrypoint.sh            # Точка входа для Docker контейнера
├── docker-compose.yml       # Конфигурация Docker Compose
├── Dockerfile               # Конфигурация Docker образа
├── requirements.txt         # Зависимости Python
├── pytest.ini               # Конфигурация pytest
├── README.md                # Документация
└── Task.md                  # Техническое задание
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
docker compose up --build
```

4. Проект будет доступен по адресу: http://localhost:8000

**Примечание:** При первом запуске Docker Compose автоматически:
- Создаст базу данных PostgreSQL
- Применит миграции Django
- Загрузит фикстуры с тестовыми данными
- Соберет статические файлы
- Скопирует изображения товаров из static в media директорию

Фикстуры загружаются автоматически при первом запуске. Тестовые пользователи:
- `testuser` / `testpass123`
- `brewer` / `brewer123`
- `admin` / `admin123` (суперпользователь)

Если нужно перезагрузить фикстуры:
```bash
docker compose exec web python load_fixtures.py
```

Или создать нового суперпользователя:
```bash
docker compose exec web python manage.py createsuperuser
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

3. Настройте переменные окружения или отредактируйте `config/settings.py`. Для быстрой настройки можно создать файл `.env`:
```env
POSTGRES_DB=myshop
POSTGRES_USER=myshop
POSTGRES_PASSWORD=myshop
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

4. Примените миграции:
```bash
python manage.py migrate
```

5. Загрузите фикстуры (опционально):
```bash
python load_fixtures.py
```

6. Создайте суперпользователя:
```bash
python manage.py createsuperuser
```

7. Соберите статические файлы:
```bash
python manage.py collectstatic
```

8. Запустите сервер:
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
- `/guides-recipes/` - Страница с гайдами и рецептами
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

Проект использует pytest для тестирования. Все тесты находятся в директории `tests/`.

Запуск всех тестов:
```bash
python manage.py test
```

Или через Docker:
```bash
docker-compose exec web python manage.py test
```

Запуск тестов с помощью pytest напрямую:
```bash
pytest
```

Запуск тестов с отчетом о покрытии:
```bash
pytest --cov=. --cov-report=html
```

Запуск конкретного теста:
```bash
python manage.py test tests.test_api
```

## Линтеры и проверка кода

Проект использует современные инструменты для проверки качества кода:

### flake8
```bash
flake8 .
```

### mypy (типизация)
```bash
mypy .
```

### pytest с проверками
```bash
pytest --flake8 --mypy
```

## Переменные окружения

| Переменная             | Описание              | По умолчанию          |
|------------------------|-----------------------|-----------------------|
| `POSTGRES_DB`          | Имя базы данных       | `myshop`              |
| `POSTGRES_USER`        | Пользователь БД       | `myshop`              |
| `POSTGRES_PASSWORD`    | Пароль БД             | `myshop`              |
| `POSTGRES_HOST`        | Хост БД               | `db`                  |
| `POSTGRES_PORT`        | Порт БД               | `5432`                |
| `DJANGO_SECRET_KEY`    | Секретный ключ Django | (генерируется)        |
| `DJANGO_DEBUG`         | Режим отладки         | `true`                |
| `DJANGO_ALLOWED_HOSTS` | Разрешенные хосты     | `localhost,127.0.0.1` |
| `EMAIL_HOST`           | SMTP сервер           | `smtp.gmail.com`      |
| `EMAIL_PORT`           | SMTP порт             | `465`                 |
| `EMAIL_USE_SSL`        | Использовать TLS      | `true`                |
| `EMAIL_USE_TLS`        | Использовать TLS      | `false`               |
| `EMAIL_HOST_USER`      | Email пользователя    | -                     |
| `EMAIL_HOST_PASSWORD`  | Email пароль          | -                     |
| `DEFAULT_FROM_EMAIL`   | Email отправителя     | -                     |
| `ADMIN_EMAIL`          | Email администратора  | -                     |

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

## Проект создан в рамках учебного задания по Django/DRF.

### Чек-лист

- [x] Проект запускается через Docker Compose на чистой копии.
- [x] PostgreSQL используется.
- [x] Каталог: фильтры, поиск, пагинация.
- [x] Страница товара: детали, отзывы, добавление в корзину.
- [x] Корзина: управление, расчёт, проверка остатков.
- [x] Оформление заказа: создание, email, валидация.
- [x] Личный кабинет: регистрация, вход, история, редактирование.
- [x] REST API: JWT, документация, права.
- [x] Админка: аналитика, фильтры, управление.
- [x] Swagger/OpenAPI работает.
- [x] Типизация и докстринги.
- [x] Линтеры (flake8/mypy) без критичных ошибок.
- [x] Базовые тесты проходят.
- [x] README полон и понятен.
- [x] Коммиты осмысленные, ветки используются.
- [x] Чек-лист приложен.