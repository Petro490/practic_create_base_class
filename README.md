# Управление космическим флотом

Домашнее задание по теме «Объектно-ориентированное программирование (ООП) и Flask».

Учебный проект: сервер на **Flask**, который управляет космическим флотом — кораблями (`Spaceship`), миссиями (`Mission`) и экипажем (`CrewMember`) — через REST API в формате JSON.

---

## Содержание

| Файл         | Назначение                                                                 |
|--------------|----------------------------------------------------------------------------|
| `models.py`  | Классы `Spaceship`, `Mission`, `CrewMember` (Задача 1).                    |
| `app.py`     | REST API на Flask с эндпоинтами и обработкой ошибок (Задача 2).            |
| `README.md`  | Этот файл: описание, запуск и примеры запросов.                            |

---

## 1. Установка зависимостей

Нужен Python 3.8+ и пакет Flask.

```bash
pip install flask
```

## 2. Запуск

### Проверка моделей (Задача 1)

```bash
python models.py
```

Будет создано несколько объектов каждого класса, проверятся их методы
(смена статуса, добавление корабля в миссию и т.д.) и напечатан результат.

### Запуск сервера (Задача 2)

```bash
python app.py
```

Сервер запустится в режиме отладки по адресу `http://127.0.0.1:5000`.

Проверьте, что сервер работает, открыв в браузере:
[http://127.0.0.1:5000/api/v1](http://127.0.0.1:5000/api/v1)

Должно вернуться:

```json
{"message": "Сервер работает!"}
```

> **Важно:** данные хранятся в памяти процесса (списки Python).
> После перезапуска сервера весь флот «обнуляется».

---

## 3. Эндпоинты API

Все эндпоинты находятся под префиксом `/api/v1`.

### Корабли (`Spaceship`)

| Метод | URL                                     | Описание                                   |
|-------|-----------------------------------------|--------------------------------------------|
| GET   | `/api/v1/spaceships`                    | Список всех кораблей                       |
| POST  | `/api/v1/spaceships`                    | Добавить новый корабль                     |
| GET   | `/api/v1/spaceships/<id>`               | Получить корабль по id                     |
| PATCH | `/api/v1/spaceships/<id>`               | Обновить корабль (name/type/status)        |
| PATCH | `/api/v1/spaceships/<id>/status`        | Обновить только статус корабля             |
| DELETE| `/api/v1/spaceships/<id>`               | Удалить корабль                            |

Допустимые значения:
- `type`: `research` (исследовательский), `combat` (боевой);
- `status`: `available` (доступен), `on_mission` (в миссии), `repair` (на ремонте).

### Миссии (`Mission`)

| Метод | URL                                     | Описание                                   |
|-------|-----------------------------------------|--------------------------------------------|
| GET   | `/api/v1/missions`                      | Список всех миссий                         |
| POST  | `/api/v1/missions`                      | Создать новую миссию                       |
| GET   | `/api/v1/missions/<id>`                 | Получить миссию по id                      |
| PATCH | `/api/v1/missions/<id>`                 | Обновить миссию (name/goal/status)         |
| POST  | `/api/v1/missions/<id>/spaceships`      | Добавить корабль в миссию                  |
| DELETE| `/api/v1/missions/<id>/spaceships/<ship_id>` | Убрать корабль из миссии           |
| DELETE| `/api/v1/missions/<id>`                 | Удалить миссию                             |

Допустимые значения:
- `goal`: `research` (исследование), `defense` (защита);
- `status`: `planned` (запланирована), `in_progress` (в процессе), `completed` (завершена).

### Экипаж (`CrewMember`, дополнительно)

| Метод | URL                            | Описание                    |
|-------|--------------------------------|-----------------------------|
| GET   | `/api/v1/crew`                 | Список всего экипажа        |
| POST  | `/api/v1/crew`                 | Добавить члена экипажа      |
| GET   | `/api/v1/crew/<id>`            | Получить члена экипажа по id|

Допустимые роли `role`: `captain` (капитан), `engineer` (инженер), `pilot` (пилот).

---

## 4. Обработка ошибок

Приложение возвращает ответы в едином формате `{"error": "<сообщение>"}`:

| Код | Значение                                        |
|-----|-------------------------------------------------|
| 400 | Некорректные данные (неверный JSON, отсутствуют обязательные поля, недопустимое значение) |
| 404 | Объект или маршрут не найден                    |
| 405 | HTTP-метод не поддерживается для маршрута       |
| 415 | Сервер ожидал JSON, а пришёл другой тип контента |

---

## 5. Примеры запросов

### Windows (PowerShell)

Работает из любого каталога проекта:

```powershell
# Список кораблей
Invoke-RestMethod -Uri http://127.0.0.1:5000/api/v1/spaceships -Method Get

# Создать корабль
$body = @{ name = "Explorer One"; type = "research" } | ConvertTo-Json
Invoke-RestMethod -Uri http://127.0.0.1:5000/api/v1/spaceships -Method Post -ContentType "application/json" -Body $body

# Создать второй корабль
$body = @{ name = "Defender Prime"; type = "combat" } | ConvertTo-Json
Invoke-RestMethod -Uri http://127.0.0.1:5000/api/v1/spaceships -Method Post -ContentType "application/json" -Body $body

# Изменить статус корабля с id=1
$body = @{ status = "on_mission" } | ConvertTo-Json
Invoke-RestMethod -Uri http://127.0.0.1:5000/api/v1/spaceships/1/status -Method Patch -ContentType "application/json" -Body $body

# Создать миссию
$body = @{ name = "Облёт Титана"; goal = "research" } | ConvertTo-Json
Invoke-RestMethod -Uri http://127.0.0.1:5000/api/v1/missions -Method Post -ContentType "application/json" -Body $body

# Добавить корабль с id=1 в миссию с id=1
$body = @{ spaceship_id = 1 } | ConvertTo-Json
Invoke-RestMethod -Uri http://127.0.0.1:5000/api/v1/missions/1/spaceships -Method Post -ContentType "application/json" -Body $body

# Удалить корабль с id=2
Invoke-RestMethod -Uri http://127.0.0.1:5000/api/v1/spaceships/2 -Method Delete
```

### Linux / macOS (curl)

```bash
# Список кораблей
curl -X GET http://127.0.0.1:5000/api/v1/spaceships

# Создать корабль
curl -X POST http://127.0.0.1:5000/api/v1/spaceships \
     -H "Content-Type: application/json" \
     -d '{"name": "Explorer One", "type": "research"}'

# Изменить статус корабля с id=1
curl -X PATCH http://127.0.0.1:5000/api/v1/spaceships/1/status \
     -H "Content-Type: application/json" \
     -d '{"status": "on_mission"}'

# Создать миссию
curl -X POST http://127.0.0.1:5000/api/v1/missions \
     -H "Content-Type: application/json" \
     -d '{"name": "Облёт Титана", "goal": "research"}'

# Добавить корабль с id=1 в миссию с id=1
curl -X POST http://127.0.0.1:5000/api/v1/missions/1/spaceships \
     -H "Content-Type: application/json" \
     -d '{"spaceship_id": 1}'

# Удалить корабль с id=2
curl -X DELETE http://127.0.0.1:5000/api/v1/spaceships/2

# Попытка получить несуществующий корабль (ожидаем 404)
curl -X GET http://127.0.0.1:5000/api/v1/spaceships/999
```

### Postman

1. Создайте запрос с методом **POST**.
2. Укажите URL: `http://127.0.0.1:5000/api/v1/spaceships`.
3. Во вкладке **Body** выберите `raw` и формат **JSON**, вставьте:

```json
{
    "name": "Explorer One",
    "type": "research"
}
```

4. Нажмите **Send** — в ответ вернётся созданный корабль с кодом `201 Created`.

---

## 6. Структура решения по задачам

**Задача 1 (ООП):**
- Класс `Spaceship` с атрибутами `spaceship_id`, `name`, `type_`, `status`
  и методом `update_status()`.
- Класс `Mission` с атрибутами `mission_id`, `name`, `goal`, `status`,
  списком `spaceships` и методом `add_spaceship()`.
- Класс `CrewMember` с атрибутами `member_id`, `name`, `role`.
- Проверка работы классов в блоке `if __name__ == "__main__":`.

**Задача 2 (REST API на Flask):**
- Сервер Flask с корневым эндпоинтом `/api/v1`.
- Эндпоинты для кораблей (список, создание, обновление статуса, удаление).
- Эндпоинты для миссий (список, создание, добавление корабля).
- Обработчики ошибок `400` и `404`.