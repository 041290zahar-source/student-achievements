# Система учёта учебных и внеучебных достижений студентов

Django-приложение: роли студента, куратора и администратора, проверка заявок, рейтинг, экспорт в CSV.

## Запуск (Windows)

Нужен Python 3.10 или новее.

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py makemigrations core
    python manage.py migrate
    python manage.py demo
    python manage.py runserver

В Linux и macOS окружение включается так: `source .venv/bin/activate`.

Откройте http://127.0.0.1:8000. Демо-логины: `student`, `curator`, `admin`, пароль `demo12345`.
Только для локальной проверки.

## Тесты

    python manage.py test

## PostgreSQL

Установите `pip install "psycopg[binary]"` и задайте переменные `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`.
По умолчанию используется SQLite.

## Что написать или нажать

| Действие | Команда или кнопка |
| --- | --- |
| Установить библиотеки | `pip install -r requirements.txt` |
| Подготовить базу | `python manage.py makemigrations core`, затем `python manage.py migrate` |
| Создать демо-пользователей | `python manage.py demo` |
| Запустить сайт | `python manage.py runserver` |
| Остановить сайт | Ctrl+C |
| Запустить тесты | `python manage.py test` |
| Создать своего администратора | `python manage.py createsuperuser` |
| Добавить достижение | войти как `student`, «Добавить» |
| Подтвердить заявку | войти как `curator`, «Очередь проверки» |
| Скачать рейтинг | «Рейтинг», «Скачать CSV» |
