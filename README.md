# Dating Platform API

Веб‑платформа для знакомств и общения между пользователями с возможностью поиска партнёров по различным критериям.  
Это учебный проект, созданный в рамках образовательной программы.

## Быстрый старт

### Предварительные требования

- Docker
- Docker Compose

### Запуск проекта

1. **Клонируйте репозиторий:**

   ```bash
   git clone <repository-url>
   cd dating_app
   ```

2. **Настройте переменные окружения:**
```bash
# Убедитесь, что файл .env существует в корне проекта:
cat .env
```

3. **Запустите контейнеры:**
```bash
docker-compose up --build -d
```

4. **Проверьте статус контейнеров:**
```bash
docker-compose ps
```

5. **Приложение доступно по адресам:**

- Основное приложение: http://localhost:8002
- Админка Django: http://localhost:8002/admin
- Документация API: http://localhost:8002/swagger/

### Создайте суперпользователя

Если суперользователь не создан автоматически:
```bash
docker-compose exec web python manage.py createsuperuser --email admin@admin.com
```

## Документация API

### Аутентификация

1. **Получение JWT‑токена:**

```bash
curl -X POST http://localhost:8002/api/users/token/ \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@admin.com", "password": "admin123"}'
```

2. **Использование токена:**

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8002/api/users/users/
```

### Основные эндпоинты

- Пользователи


GET /api/users/users/ — список пользователей.

GET /api/users/users/random_profile/ — случайный профиль.

POST /api/users/token/ — получение JWT‑токена.

POST /api/users/token/refresh/ — обновление токена.


- Взаимодействия

POST /api/interactions/interactions/like/ — лайкнуть пользователя.

POST /api/interactions/interactions/dislike/ — дизлайкнуть пользователя.

GET /api/interactions/interactions/my_likes/ — мои лайки.

GET /api/interactions/interactions/liked_me/ — кто лайкнул меня.

GET /api/interactions/interactions/matches/ — мои мэтчи (совпадения).

POST /api/interactions/interactions/view_profile/ — записать просмотр.

GET /api/interactions/interactions/view_history/ — история просмотров.

POST /api/interactions/interactions/invite_date/ — приглашение на свидание.


### Фильтры поиска

Доступны фильтры для поиска пользователей:

gender (M/F);

age_min / age_max;

city;

status (looking/busy/complicated).


Пример запроса с фильтрами:
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  "http://localhost:8002/api/users/users/?gender=F&age_min=20&age_max=30&city=Москва"
```

## Структура базы данных

### Основные модели:

User — профиль пользователя;

UserPhoto — фотографии пользователей;

UserInteraction — лайки, дизлайки, просмотры;

Match — взаимные лайки (мэтчи);

DateInvitation — приглашения на свидания.


## Тестирование
### Запуск тестов:

```bash
# Все тесты:
docker-compose exec web python manage.py test

# Тесты конкретного приложения:
docker-compose exec web python manage.py test users
docker-compose exec web python manage.py test interactions

# Конкретный тестовый класс:
bashdocker-compose exec web python manage.py test interactions.tests.LikeSystemTests
```

## Разработка

### Локальная разработка
1. **Войдите в контейнер:**

```bash
docker-compose exec web bash
```

2. **Создайте миграции:**

```bash
python manage.py makemigrations
```
3. **Примените миграции:**

```bash
python manage.py migrate
```

4. **Создайте суперпользователя:**

```bash
python manage.py createsuperuser
```

## Логи
```bash
# Просмотр логов:
docker-compose logs web
docker-compose logs db

#Логи в реальном времени:
docker-compose logs -f web
```

## Остановка проекта

```bash
# Остановка контейнеров:
docker-compose down

# Остановка с удалением volumes:
docker-compose down -v
```

## Требования и зависимости
Python 3.9;

Django 4.2.7;

Django REST Framework 3.14.0;

PostgreSQL 13;

JWT‑аутентификация.
