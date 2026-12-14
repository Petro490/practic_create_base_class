"""
REST API для управления космическим флотом на Flask (Задача 2).

Приложение использует модели из models.py (Spaceship, Mission, CrewMember)
и предоставляет HTTP-эндпоинты для работы с кораблями, миссиями и экипажем.
Данные хранятся в памяти процесса (списки Python), поэтому после перезапуска
сервера состояние сбрасывается — для учебной задачи этого достаточно.

Запуск: python app.py
Базовый адрес: http://127.0.0.1:5000/api/v1
"""

from flask import Flask, abort, jsonify, request

# Импортируем модели и наборы допустимых значений из отдельного модуля.
from models import (
    CREW_ROLES,
    MISSION_GOALS,
    MISSION_STATUSES,
    SPACESHIP_STATUSES,
    SPACESHIP_TYPES,
    CrewMember,
    Mission,
    Spaceship,
)

app = Flask(__name__)
# Отключаем экранирование Unicode (\\uXXXX), чтобы в JSON-ответах
# кириллица выводилась читаемыми символами, например «Сервер работает!».
app.json.ensure_ascii = False

# ---------------------------------------------------------------------------
# Хранилище данных "в памяти".
# Для хранения нескольких объектов одного типа используются списки (list).
# ---------------------------------------------------------------------------
spaceships = []      # все корабли флота
missions = []        # все миссии
crew_members = []    # весь экипаж

# Счётчики для генерации уникальных идентификаторов новых объектов.
_next_spaceship_id = 1
_next_mission_id = 1
_next_member_id = 1


# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------
def get_json_body():
    """
    Читает тело запроса как JSON и проверяет, что это объект.

    :raises BadRequest (400): если тело отсутствует, не является JSON
                              или JSON не является объектом.
    """
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, description="Тело запроса должно быть корректным JSON-объектом.")
    return data


def find_spaceship(spaceship_id):
    """
    Ищет корабль по идентификатору.

    :raises NotFound (404): если корабль не найден.
    """
    for ship in spaceships:
        if ship.spaceship_id == spaceship_id:
            return ship
    abort(404, description=f"Корабль с id={spaceship_id} не найден.")


def find_mission(mission_id):
    """
    Ищет миссию по идентификатору.

    :raises NotFound (404): если миссия не найдена.
    """
    for mission in missions:
        if mission.mission_id == mission_id:
            return mission
    abort(404, description=f"Миссия с id={mission_id} не найдена.")


def find_crew_member(member_id):
    """
    Ищет члена экипажа по идентификатору.

    :raises NotFound (404): если член экипажа не найден.
    """
    for member in crew_members:
        if member.member_id == member_id:
            return member
    abort(404, description=f"Член экипажа с id={member_id} не найден.")


# ---------------------------------------------------------------------------
# Обработчики ошибок (Задача 2, шаг 4).
# Все ошибки возвращаются в едином формате JSON: {"error": "..."}.
# ---------------------------------------------------------------------------
@app.errorhandler(400)
def bad_request_error(error):
    """Некорректный запрос: невалидный JSON, отсутствующие или неверные поля."""
    return jsonify({"error": getattr(error, "description", "Некорректный запрос")}), 400


@app.errorhandler(404)
def not_found_error(error):
    """Ресурс не найден: неизвестный маршрут или объект с таким id отсутствует."""
    return jsonify({"error": getattr(error, "description", "Ресурс не найден")}), 404


@app.errorhandler(405)
def method_not_allowed_error(error):
    """HTTP-метод не поддерживается для запрошенного маршрута."""
    return jsonify({"error": "Метод не поддерживается для этого маршрута."}), 405


@app.errorhandler(415)
def unsupported_media_type_error(error):
    """Сервер ожидал JSON, но получил другой тип содержимого."""
    return jsonify({"error": "Ожидается Content-Type: application/json."}), 415


# ---------------------------------------------------------------------------
# Проверка доступности сервера
# ---------------------------------------------------------------------------
@app.route("/api/v1", methods=["GET"])
def home():
    """Корневой эндпоинт: проверка, что сервер работает."""
    return jsonify({"message": "Сервер работает!"}), 200


# ---------------------------------------------------------------------------
# Эндпоинты для кораблей (Задача 2, шаг 2)
# ---------------------------------------------------------------------------
@app.route("/api/v1/spaceships", methods=["GET"])
def get_spaceships():
    """GET /api/v1/spaceships — получить список всех кораблей."""
    return jsonify([ship.to_dict() for ship in spaceships]), 200


@app.route("/api/v1/spaceships", methods=["POST"])
def create_spaceship():
    """
    POST /api/v1/spaceships — добавить новый корабль.

    Тело запроса:
        {"name": "Explorer One", "type": "research", "status": "available"}
    Поле status необязательно (по умолчанию "available").
    """
    data = get_json_body()

    # Проверяем обязательные поля до создания объекта, чтобы вернуть 400,
    # а не поймать исключение модели.
    name = data.get("name")
    type_ = data.get("type")
    status = data.get("status", "available")

    if not isinstance(name, str) or not name.strip():
        abort(400, description="Поле 'name' обязательно и должно быть непустой строкой.")
    if type_ not in SPACESHIP_TYPES:
        abort(400, description=f"Поле 'type' должно быть одним из: {list(SPACESHIP_TYPES)}.")
    if status not in SPACESHIP_STATUSES:
        abort(400, description=f"Поле 'status' должно быть одним из: {list(SPACESHIP_STATUSES)}.")

    # Генерируем новый уникальный идентификатор.
    global _next_spaceship_id
    ship = Spaceship(_next_spaceship_id, name.strip(), type_, status)
    spaceships.append(ship)
    _next_spaceship_id += 1

    return jsonify(ship.to_dict()), 201


@app.route("/api/v1/spaceships/<int:spaceship_id>", methods=["GET"])
def get_spaceship(spaceship_id):
    """GET /api/v1/spaceships/<id> — получить один корабль по id."""
    return jsonify(find_spaceship(spaceship_id).to_dict()), 200


@app.route("/api/v1/spaceships/<int:spaceship_id>", methods=["PATCH", "PUT"])
def update_spaceship(spaceship_id):
    """
    PATCH/PUT /api/v1/spaceships/<id> — обновить данные корабля.

    Поддерживается изменение полей name, type и status.
    """
    ship = find_spaceship(spaceship_id)
    data = get_json_body()

    # Обновляем только те поля, которые действительно переданы в запросе.
    if "name" in data:
        if not isinstance(data["name"], str) or not data["name"].strip():
            abort(400, description="Поле 'name' должно быть непустой строкой.")
        ship.name = data["name"].strip()
    if "type" in data:
        if data["type"] not in SPACESHIP_TYPES:
            abort(400, description=f"Поле 'type' должно быть одним из: {list(SPACESHIP_TYPES)}.")
        ship.type_ = data["type"]
    if "status" in data:
        if data["status"] not in SPACESHIP_STATUSES:
            abort(400, description=f"Поле 'status' должно быть одним из: {list(SPACESHIP_STATUSES)}.")
        ship.update_status(data["status"])

    # Если в теле не было ни одного известного поля — это некорректный запрос.
    if not {"name", "type", "status"} & set(data):
        abort(400, description="Нужно передать хотя бы одно из полей: name, type, status.")

    return jsonify(ship.to_dict()), 200


@app.route("/api/v1/spaceships/<int:spaceship_id>/status", methods=["PATCH", "PUT"])
def update_spaceship_status(spaceship_id):
    """
    PATCH/PUT /api/v1/spaceships/<id>/status — обновить только статус корабля.

    Тело запроса: {"status": "on_mission"}
    """
    ship = find_spaceship(spaceship_id)
    data = get_json_body()

    new_status = data.get("status")
    if new_status not in SPACESHIP_STATUSES:
        abort(400, description=f"Поле 'status' должно быть одним из: {list(SPACESHIP_STATUSES)}.")

    # Используем метод модели, а не прямое присваивание атрибута.
    ship.update_status(new_status)
    return jsonify(ship.to_dict()), 200


@app.route("/api/v1/spaceships/<int:spaceship_id>", methods=["DELETE"])
def delete_spaceship(spaceship_id):
    """
    DELETE /api/v1/spaceships/<id> — удалить корабль.

    Дополнительно убираем корабль из всех миссий, где он числился.
    """
    ship = find_spaceship(spaceship_id)
    spaceships.remove(ship)
    for mission in missions:
        mission.spaceships = [s for s in mission.spaceships
                              if s.spaceship_id != spaceship_id]
    return jsonify({"message": f"Корабль с id={spaceship_id} удалён."}), 200


# ---------------------------------------------------------------------------
# Эндпоинты для миссий (Задача 2, шаг 3)
# ---------------------------------------------------------------------------
@app.route("/api/v1/missions", methods=["GET"])
def get_missions():
    """GET /api/v1/missions — получить список всех миссий."""
    return jsonify([mission.to_dict() for mission in missions]), 200


@app.route("/api/v1/missions", methods=["POST"])
def create_mission():
    """
    POST /api/v1/missions — создать новую миссию.

    Тело запроса:
        {"name": "Облёт Титана", "goal": "research", "status": "planned"}
    Поле status необязательно (по умолчанию "planned").
    """
    data = get_json_body()

    name = data.get("name")
    goal = data.get("goal")
    status = data.get("status", "planned")

    if not isinstance(name, str) or not name.strip():
        abort(400, description="Поле 'name' обязательно и должно быть непустой строкой.")
    if goal not in MISSION_GOALS:
        abort(400, description=f"Поле 'goal' должно быть одним из: {list(MISSION_GOALS)}.")
    if status not in MISSION_STATUSES:
        abort(400, description=f"Поле 'status' должно быть одним из: {list(MISSION_STATUSES)}.")

    global _next_mission_id
    mission = Mission(_next_mission_id, name.strip(), goal, status)
    missions.append(mission)
    _next_mission_id += 1

    return jsonify(mission.to_dict()), 201


@app.route("/api/v1/missions/<int:mission_id>", methods=["GET"])
def get_mission(mission_id):
    """GET /api/v1/missions/<id> — получить одну миссию по id."""
    return jsonify(find_mission(mission_id).to_dict()), 200


@app.route("/api/v1/missions/<int:mission_id>", methods=["PATCH", "PUT"])
def update_mission(mission_id):
    """
    PATCH/PUT /api/v1/missions/<id> — обновить название, цель или статус миссии.
    """
    mission = find_mission(mission_id)
    data = get_json_body()

    if "name" in data:
        if not isinstance(data["name"], str) or not data["name"].strip():
            abort(400, description="Поле 'name' должно быть непустой строкой.")
        mission.name = data["name"].strip()
    if "goal" in data:
        if data["goal"] not in MISSION_GOALS:
            abort(400, description=f"Поле 'goal' должно быть одним из: {list(MISSION_GOALS)}.")
        mission.goal = data["goal"]
    if "status" in data:
        if data["status"] not in MISSION_STATUSES:
            abort(400, description=f"Поле 'status' должно быть одним из: {list(MISSION_STATUSES)}.")
        mission.update_status(data["status"])

    if not {"name", "goal", "status"} & set(data):
        abort(400, description="Нужно передать хотя бы одно из полей: name, goal, status.")

    return jsonify(mission.to_dict()), 200


@app.route("/api/v1/missions/<int:mission_id>/spaceships", methods=["POST"])
def add_spaceship_to_mission(mission_id):
    """
    POST /api/v1/missions/<id>/spaceships — добавить корабль в миссию.

    Тело запроса: {"spaceship_id": 1}
    """
    mission = find_mission(mission_id)
    data = get_json_body()

    spaceship_id = data.get("spaceship_id")
    # Идентификатор должен быть целым числом (bool в Python — подкласс int,
    # поэтому отдельно отсекаем True/False).
    if not isinstance(spaceship_id, int) or isinstance(spaceship_id, bool):
        abort(400, description="Поле 'spaceship_id' должно быть целым числом.")

    ship = find_spaceship(spaceship_id)

    try:
        mission.add_spaceship(ship)
    except ValueError as exc:
        # Повторное добавление корабля — ошибка в данных запроса.
        abort(400, description=str(exc))

    # Помечаем корабль как участвующий в миссии (если он ещё доступен).
    if ship.status == "available":
        ship.update_status("on_mission")

    return jsonify(mission.to_dict()), 200


@app.route("/api/v1/missions/<int:mission_id>/spaceships/<int:spaceship_id>",
           methods=["DELETE"])
def remove_spaceship_from_mission(mission_id, spaceship_id):
    """
    DELETE /api/v1/missions/<id>/spaceships/<spaceship_id> — убрать корабль из миссии.
    """
    mission = find_mission(mission_id)
    try:
        mission.remove_spaceship(spaceship_id)
    except ValueError as exc:
        abort(404, description=str(exc))
    return jsonify(mission.to_dict()), 200


@app.route("/api/v1/missions/<int:mission_id>", methods=["DELETE"])
def delete_mission(mission_id):
    """
    DELETE /api/v1/missions/<id> — удалить миссию.

    Корабли, участвовавшие в ней, возвращаются в статус "available".
    """
    mission = find_mission(mission_id)
    missions.remove(mission)
    for ship in mission.spaceships:
        if ship.status == "on_mission":
            ship.update_status("available")
    return jsonify({"message": f"Миссия с id={mission_id} удалена."}), 200


# ---------------------------------------------------------------------------
# Эндпоинты для экипажа (дополнительно, по мотивам класса CrewMember)
# ---------------------------------------------------------------------------
@app.route("/api/v1/crew", methods=["GET"])
def get_crew():
    """GET /api/v1/crew — получить список всех членов экипажа."""
    return jsonify([member.to_dict() for member in crew_members]), 200


@app.route("/api/v1/crew", methods=["POST"])
def create_crew_member():
    """
    POST /api/v1/crew — добавить члена экипажа.

    Тело запроса: {"name": "Елена Соколова", "role": "captain"}
    """
    data = get_json_body()

    name = data.get("name")
    role = data.get("role")

    if not isinstance(name, str) or not name.strip():
        abort(400, description="Поле 'name' обязательно и должно быть непустой строкой.")
    if role not in CREW_ROLES:
        abort(400, description=f"Поле 'role' должно быть одним из: {list(CREW_ROLES)}.")

    global _next_member_id
    member = CrewMember(_next_member_id, name.strip(), role)
    crew_members.append(member)
    _next_member_id += 1

    return jsonify(member.to_dict()), 201


@app.route("/api/v1/crew/<int:member_id>", methods=["GET"])
def get_crew_member(member_id):
    """GET /api/v1/crew/<id> — получить одного члена экипажа по id."""
    return jsonify(find_crew_member(member_id).to_dict()), 200


# ---------------------------------------------------------------------------
# Точка входа: запуск встроенного сервера разработки.
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
