# Биполярный экспресс

Сайт и сообщество для людей с биполярным расстройством: книги серии «Биполярный экспресс», блог автора и личный кабинет с комментариями и отзывами.

## О проекте

«Биполярный экспресс» — авторский проект Попутчика. Здесь выходят книги о жизни с биполярным расстройством, ведётся блог, а зарегистрированные пользователи могут общаться, оставлять комментарии и делиться опытом.

## Возможности

- **Книги**
  - список опубликованных книг с обложками, рейтингом и количеством одобренных отзывов;
  - карточка книги: аннотация, отрывок, ссылки на покупку, отзывы с оценкой;
  - добавление отзыва только авторизованными пользователями — отзыв публикуется после модерации.
- **Блог**
  - посты с черновиками и отложенной публикацией;
  - фильтрация по категориям, тегам и авторам без перезагрузки страницы (AJAX);
  - комментарии с премодерацией;
  - подсчёт уникальных просмотров по IP и сессии.
- **Пользователи**
  - регистрация, вход и выход;
  - личный профиль с аватаром и биографией, редактирование профиля.
- **Статические страницы**
  - «Об авторе», «Контакты», «Политика конфиденциальности» и любые другие страницы через админку;
  - управляемое меню (`show_in_menu`, `menu_order`).
- **Админка Django**
  - управление книгами, ссылками, постами, категориями, тегами, комментариями, отзывами и страницами;
  - массовые действия модерации для комментариев и отзывов.

## Стек

| Компонент | Технология |
|-----------|------------|
| Язык | Python 3.11 |
| Backend | Django 3.2 |
| База данных | PostgreSQL 15 (в Docker), SQLite (локальная разработка по умолчанию) |
| Фронтенд | Django Templates, HTML5, CSS3, JavaScript (без фреймворков) |
| Изображения | Pillow |
| Контейнеризация | Docker, Docker Compose |
| Веб-сервер | Nginx + Gunicorn |
| Конфигурация | python-dotenv (переменные окружения) |

## Структура проекта

```
bipolarniy_express/
├── config/              # настройки Django, маршруты, WSGI/ASGI
├── blog/                # посты, категории, теги, комментарии, просмотры
├── books/               # книги, ссылки на покупку, отзывы
├── users/               # кастомная модель пользователя, профиль
├── pages/               # статические страницы
├── core/                # главная страница, меню, общие шаблоны
├── templates/           # HTML-шаблоны
├── static/              # CSS, JavaScript, изображения
├── Dockerfile
├── docker-compose.yml
├── docker-entrypoint.sh
├── nginx.conf
├── nginx.https.conf.example
├── .env.example
├── .dockerignore
├── requirements.txt
└── manage.py
```

### Модели данных

- `users.MyUser` — пользователь с email, аватаром и биографией.
- `blog.Post`, `blog.Category`, `blog.Tag`, `blog.PostComment`, `blog.PostView` — блог, фильтры, модерация комментариев, статистика просмотров.
- `books.Book`, `books.BookLink`, `books.Review` — книги, площадки покупки, отзывы и оценки.
- `pages.Page` — статические страницы с настройками меню и SEO.

## Быстрый старт локально

Требования: Python 3.11+.

```bash
git clone https://github.com/Kentiy2717/bipolarniy_express.git
cd bipolarniy_express

python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
# source venv/bin/activate

pip install -r requirements.txt
```

Создайте в корне проекта файл `.env` (он в `.gitignore`):

```env
SECRET_KEY=change-me-to-a-long-random-string
DEBUG=True
ALLOWED_HOSTS=localhost 127.0.0.1
```

Сгенерировать `SECRET_KEY` можно так:

```bash
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
```

По умолчанию проект использует SQLite (`db.sqlite3`). Для PostgreSQL задайте переменные `DB_ENGINE=django.db.backends.postgresql`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`.

Примените миграции, создайте администратора и запустите сервер:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- Сайт: http://127.0.0.1:8000/
- Админка: http://127.0.0.1:8000/admin/

Для отображения блока автора на главной странице создайте пользователя с `username=Poputchik` (так же он ищется на странице «Об авторе»).

## Запуск через Docker Compose

Compose поднимает PostgreSQL 15, Django (Gunicorn) и Nginx. Локально Nginx работает по HTTP на порту 80; HTTPS-шаблон для сервера лежит в `nginx.https.conf.example`.

1. Создайте `.env` в корне проекта (можно взять за основу `.env.example`):

```env
POSTGRES_DB=bipolar
POSTGRES_USER=bipolar
POSTGRES_PASSWORD=change-me
SECRET_KEY=change-me-to-a-long-random-string
DEBUG=True
ALLOWED_HOSTS=localhost 127.0.0.1
```

2. Запустите контейнеры:

```bash
docker compose up -d --build
```

3. Откройте сайт: http://localhost/ (админка: http://localhost/admin/).

При старте `django`-контейнера `docker-entrypoint.sh` применяет миграции, собирает статику и запускает Gunicorn (`GUNICORN_WORKERS`, по умолчанию 3 воркера). Nginx проксирует запросы в Django и раздаёт `/static/` и `/media/`. У сервиса `django` настроен healthcheck (проверка подключения к БД и порта Gunicorn), `nginx` стартует только после его готовности.

### Деплой на сервер с HTTPS

Для продакшена используйте `nginx.https.conf.example`: замените в нём домен и пути к сертификатам Let's Encrypt, выпустите сертификаты на сервере (первичное получение Certbot не автоматизировано), смонтируйте конфиг вместо `./nginx.conf` и добавьте в compose монтирование каталогов сертификатов и сервис Certbot. В `.env` укажите `DEBUG=False`, боевые `ALLOWED_HOSTS` и `CSRF_TRUSTED_ORIGINS`. Сертификаты, приватные ключи и каталоги `certbot_conf`/`certbot_www` в репозиторий не коммитятся.

## Переменные окружения

| Переменная | Назначение |
|---|---|
| `SECRET_KEY` | Секретный ключ Django (обязателен при `DEBUG=False`; при `DEBUG=True` используется небезопасный dev-ключ) |
| `DEBUG` | Режим отладки (`True`/`False`, `1`/`0`); по умолчанию `False` |
| `ALLOWED_HOSTS` | Разрешённые хосты через пробел или запятую |
| `CSRF_TRUSTED_ORIGINS` | Доверенные origins для CSRF через запятую (например, `https://bipolar-express.ru`) |
| `DB_ENGINE` | Движок БД; по умолчанию SQLite |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Параметры подключения к PostgreSQL |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Параметры контейнера PostgreSQL в Docker Compose |
| `LOG_LEVEL` | Уровень логирования (по умолчанию `INFO`) |
| `GUNICORN_WORKERS` | Количество воркеров Gunicorn в Docker Compose (по умолчанию `3`) |

## Планы по развитию

- обновление Django 3.2 до 4.2 LTS;
- автоматические тесты (pytest + pytest-django) и CI на GitHub Actions;
- оптимизация ORM-запросов (устранение N+1, индексы, кэширование);
- страницы категорий и тегов, поиск по блогу и книгам;
- автоматизация выпуска сертификатов и деплоя на сервер.
