# Company Structure API

REST API для управления организационной структурой компании.

Проект реализован на FastAPI с использованием PostgreSQL, SQLAlchemy ORM, Alembic и Docker Compose.

API поддерживает:

* создание подразделений;
* древовидную структуру подразделений;
* создание сотрудников;
* получение дерева подразделений;
* перемещение подразделений;
* каскадное удаление;
* reassign сотрудников и дочерних подразделений;
* защиту от циклов в дереве;
* автоматизированные API тесты на pytest.

---

# Стек технологий

* Python 3.12
* FastAPI
* PostgreSQL
* SQLAlchemy ORM
* Alembic
* Pydantic v2
* Docker
* Docker Compose
* Pytest

---

# Архитектура проекта

Проект построен по многослойной архитектуре:

* `api/` — routes и dependencies
* `services/` — бизнес-логика
* `repositories/` — работа с БД
* `models/` — SQLAlchemy модели
* `schemas/` — Pydantic схемы
* `core/` — настройки и подключение к БД
* `tests/` — API тесты

Бизнес-логика отделена от слоя работы с базой данных.

---

# Структура проекта

```text
app/
├── api/
├── core/
├── models/
├── repositories/
├── schemas/
├── services/
└── main.py

alembic/
tests/
docker-compose.yml
Dockerfile
.env.example
requirements.txt
```

---

# API Endpoints

## Создать подразделение

```http
POST /departments/
```

Пример:

```json
{
  "name": "IT",
  "parent_id": null
}
```

---

## Создать сотрудника

```http
POST /departments/{id}/employees/
```

Пример:

```json
{
  "full_name": "John",
  "position": "Backend Developer",
  "hired_at": "2025-01-10"
}
```

---

## Получить дерево подразделений

```http
GET /departments/{id}
```

Query параметры:

* `depth` — глубина дерева (0-5)
* `include_employees` — включать сотрудников (`true/false`)

Пример:

```http
GET /departments/{id}?depth=3&include_employees=true
```

---

## Обновить подразделение

```http
PATCH /departments/{id}
```

---

## Удалить подразделение

```http
DELETE /departments/{id}
```

Query параметры:

* `mode` — `cascade` или `reassign`
* `reassign_to_department_id` — обязателен для `reassign`

Примеры:

```http
DELETE /departments/{id}?mode=cascade
```

```http
DELETE /departments/{id}?mode=reassign&reassign_to_department_id=2
```

---

# Бизнес-логика и ограничения

* Название подразделения должно быть уникальным внутри одного parent
* Пробелы автоматически обрезаются по краям
* Нельзя сделать подразделение родителем самого себя
* Нельзя переместить подразделение внутрь собственного поддерева
* Нельзя создать сотрудника в несуществующем подразделении
* Поддерживается глубина дерева до 5 уровней
* Каскадное удаление реализовано на уровне БД и ORM

---

# Запуск проекта

## 1. Клонировать репозиторий

```bash
git clone https://github.com/FistHKa/company-structure-api
cd company_structure_api
```

## 2. Создать `.env`

Можно скопировать `.env.example`:

```bash
cp .env.example .env
```

Пример содержимого:

```env
DEBUG=true

DB_HOST=db
DB_PORT=5432
DB_NAME=comp_structure_db
DB_USER=postgres
DB_PASSWORD=postgres
```

## 3. Запустить проект

```bash
docker compose up --build
```

После запуска автоматически:

* поднимаются контейнеры;
* применяются миграции;
* запускается API;
* выполняются pytest тесты.

---

# Swagger / OpenAPI

Swagger UI:

```text
http://localhost:8000/docs
```

OpenAPI schema:

```text
http://localhost:8000/openapi.json
```

---

# Тесты

Тесты запускаются автоматически при:

```bash
docker compose up --build
```

Также можно запустить отдельно:

```bash
docker compose run --rm tests
```

Покрыты:

* создание подразделений и сотрудников;
* валидация дубликатов;
* глубина дерева;
* каскадное удаление;
* reassign удаление;
* self-parent валидация;
* защита от циклов;
* trim валидация.