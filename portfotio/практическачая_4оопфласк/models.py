"""
Модели предметной области для управления космическим флотом (Задача 1).

В этом модуле описаны три ключевые сущности:
    - Spaceship  (космический корабль)
    - Mission    (миссия)
    - CrewMember (член экипажа)

Каждый класс хранит свои данные в атрибутах экземпляра (self.<атрибут>),
а для изменения состояния предусмотрены методы внутри класса.
Классы являются "чистыми" моделями: они не зависят от Flask и могут
использоваться как в тестах, так и во всех последующих слоях приложения.
"""

# Наборы допустимых значений. Они вынесены в константы, чтобы не затрагивать
# модели и API при возможном расширении флота новыми типами кораблей и ролями.
SPACESHIP_TYPES = ("research", "combat")          # исследовательский / боевой
SPACESHIP_STATUSES = ("available", "on_mission", "repair")  # доступен / в миссии / на ремонте

MISSION_GOALS = ("research", "defense")           # исследование / защита
MISSION_STATUSES = ("planned", "in_progress", "completed")  # запланирована / в процессе / завершена

CREW_ROLES = ("captain", "engineer", "pilot")     # капитан / инженер / пилот


class Spaceship:
    """
    Космический корабль.

    Атрибуты:
        spaceship_id: уникальный идентификатор корабля.
        name:         название корабля.
        type_:        тип корабля (research — исследовательский, combat — боевой).
        status:       текущий статус (available / on_mission / repair).
    """

    def __init__(self, spaceship_id, name, type_, status="available"):
        """
        Инициализация корабля.

        :param spaceship_id: уникальный идентификатор корабля.
        :param name: название корабля (должно быть непустой строкой).
        :param type_: тип корабля — одно из значений SPACESHIP_TYPES.
        :param status: статус корабля — одно из значений SPACESHIP_STATUSES.
        """
        self.spaceship_id = spaceship_id
        self.name = name
        self.type_ = type_
        self.status = status
        # Валидируем переданные значения здесь же, чтобы невалидный корабль
        # просто не мог существовать в системе.
        self._validate()

    def _validate(self):
        """Проверяем корректность значений атрибутов, иначе бросаем ValueError."""
        if not self.name or not isinstance(self.name, str):
            raise ValueError("Название корабля должно быть непустой строкой.")
        if self.type_ not in SPACESHIP_TYPES:
            raise ValueError(f"Недопустимый тип корабля: {self.type_!r}. "
                             f"Допустимые значения: {SPACESHIP_TYPES}")
        if self.status not in SPACESHIP_STATUSES:
            raise ValueError(f"Недопустимый статус корабля: {self.status!r}. "
                             f"Допустимые значения: {SPACESHIP_STATUSES}")

    def update_status(self, new_status):
        """
        Изменяет статус корабля.

        :param new_status: новое значение статуса (см. SPACESHIP_STATUSES).
        :raises ValueError: если переданное значение статуса некорректно.
        """
        if new_status not in SPACESHIP_STATUSES:
            raise ValueError(f"Недопустимый статус корабля: {new_status!r}. "
                             f"Допустимые значения: {SPACESHIP_STATUSES}")
        self.status = new_status

    def to_dict(self, brief=False):
        """
        Преобразует корабль в словарь для сериализации в JSON.

        :param brief: если True, возвращается краткое описание (без статуса),
                      которое удобно вкладывать в ответы о миссии.
        """
        if brief:
            return {
                "spaceship_id": self.spaceship_id,
                "name": self.name,
                "type": self.type_,
            }
        return {
            "spaceship_id": self.spaceship_id,
            "name": self.name,
            "type": self.type_,
            "status": self.status,
        }

    def __repr__(self):
        """Удобное отображение объекта в консоли при отладке."""
        return (f"Spaceship(id={self.spaceship_id!r}, name={self.name!r}, "
                f"type={self.type_!r}, status={self.status!r})")


class Mission:
    """
    Миссия флота.

    Атрибуты:
        mission_id:  уникальный идентификатор миссии.
        name:        название миссии.
        goal:        цель миссии (research — исследование, defense — защита).
        status:      текущий статус (planned / in_progress / completed).
        spaceships:  список кораблей, участвующих в миссии.
    """

    def __init__(self, mission_id, name, goal, status="planned"):
        """
        Инициализация миссии.

        :param mission_id: уникальный идентификатор миссии.
        :param name: название миссии (должно быть непустой строкой).
        :param goal: цель миссии — одно из значений MISSION_GOALS.
        :param status: статус миссии — одно из значений MISSION_STATUSES.
        """
        self.mission_id = mission_id
        self.name = name
        self.goal = goal
        self.status = status
        self.spaceships = []          # список кораблей, участвующих в миссии
        self._validate()

    def _validate(self):
        """Проверяем корректность значений атрибутов, иначе бросаем ValueError."""
        if not self.name or not isinstance(self.name, str):
            raise ValueError("Название миссии должно быть непустой строкой.")
        if self.goal not in MISSION_GOALS:
            raise ValueError(f"Недопустимая цель миссии: {self.goal!r}. "
                             f"Допустимые значения: {MISSION_GOALS}")
        if self.status not in MISSION_STATUSES:
            raise ValueError(f"Недопустимый статус миссии: {self.status!r}. "
                             f"Допустимые значения: {MISSION_STATUSES}")

    def update_status(self, new_status):
        """
        Изменяет статус миссии.

        :param new_status: новое значение статуса (см. MISSION_STATUSES).
        :raises ValueError: если переданное значение статуса некорректно.
        """
        if new_status not in MISSION_STATUSES:
            raise ValueError(f"Недопустимый статус миссии: {new_status!r}. "
                             f"Допустимые значения: {MISSION_STATUSES}")
        self.status = new_status

    def add_spaceship(self, spaceship):
        """
        Добавляет корабль в миссию.

        :param spaceship: экземпляр класса Spaceship.
        :raises ValueError: если корабль уже участвует в миссии
                            или передан некорабль.
        """
        if not isinstance(spaceship, Spaceship):
            raise ValueError("В миссию можно добавлять только объекты Spaceship.")
        # Не допускаем дубликатов: один корабль не может числиться в миссии дважды.
        if spaceship.spaceship_id in {s.spaceship_id for s in self.spaceships}:
            raise ValueError(f"Корабль с id={spaceship.spaceship_id} уже участвует в миссии.")
        self.spaceships.append(spaceship)

    def remove_spaceship(self, spaceship_id):
        """
        Убирает корабль из миссии по его идентификатору.

        :param spaceship_id: уникальный идентификатор корабля.
        :raises ValueError: если корабль не найден в миссии.
        """
        for spaceship in self.spaceships:
            if spaceship.spaceship_id == spaceship_id:
                self.spaceships.remove(spaceship)
                return
        raise ValueError(f"Корабль с id={spaceship_id} не участвует в миссии.")

    def to_dict(self):
        """
        Преобразует миссию в словарь для сериализации в JSON.

        Корабли вкладываются в ответ в краткой форме (без полного статуса),
        чтобы ответ оставался компактным и читаемым.
        """
        return {
            "mission_id": self.mission_id,
            "name": self.name,
            "goal": self.goal,
            "status": self.status,
            "spaceships": [ship.to_dict(brief=True) for ship in self.spaceships],
        }

    def __repr__(self):
        """Удобное отображение объекта в консоли при отладке."""
        return (f"Mission(id={self.mission_id!r}, name={self.name!r}, "
                f"goal={self.goal!r}, status={self.status!r}, "
                f"ships={len(self.spaceships)})")


class CrewMember:
    """
    Член экипажа.

    Атрибуты:
        member_id: уникальный идентификатор члена экипажа.
        name:      имя члена экипажа.
        role:      роль в экипаже (captain / engineer / pilot).
    """

    def __init__(self, member_id, name, role):
        """
        Инициализация члена экипажа.

        :param member_id: уникальный идентификатор члена экипажа.
        :param name: имя члена экипажа (должно быть непустой строкой).
        :param role: роль — одно из значений CREW_ROLES.
        """
        self.member_id = member_id
        self.name = name
        self.role = role
        self._validate()

    def _validate(self):
        """Проверяем корректность значений атрибутов, иначе бросаем ValueError."""
        if not self.name or not isinstance(self.name, str):
            raise ValueError("Имя члена экипажа должно быть непустой строкой.")
        if self.role not in CREW_ROLES:
            raise ValueError(f"Недопустимая роль: {self.role!r}. "
                             f"Допустимые значения: {CREW_ROLES}")

    def update_role(self, new_role):
        """
        Меняет роль члена экипажа.

        :param new_role: новое значение роли (см. CREW_ROLES).
        :raises ValueError: если переданное значение роли некорректно.
        """
        if new_role not in CREW_ROLES:
            raise ValueError(f"Недопустимая роль: {new_role!r}. "
                             f"Допустимые значения: {CREW_ROLES}")
        self.role = new_role

    def to_dict(self):
        """Преобразует члена экипажа в словарь для сериализации в JSON."""
        return {
            "member_id": self.member_id,
            "name": self.name,
            "role": self.role,
        }

    def __repr__(self):
        """Удобное отображение объекта в консоли при отладке."""
        return f"CrewMember(id={self.member_id!r}, name={self.name!r}, role={self.role!r})"


# ---------------------------------------------------------------------------
# Демонстрация работы классов (Задача 1, шаг 4 — проверка корректности).
# Запуск: python models.py
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=== Проверка класса Spaceship ===")
    # Создаём несколько кораблей разных типов.
    ship1 = Spaceship(1, "Explorer One", "research")
    ship2 = Spaceship(2, "Defender Prime", "combat", status="repair")
    print(ship1)
    print(ship2)
    # Меняем статус корабля через специальный метод.
    ship1.update_status("on_mission")
    print("После обновления статуса:", ship1)

    print("\n=== Проверка класса Mission ===")
    # Создаём миссию и добавляем в неё корабли.
    mission1 = Mission(101, "Облёт Титана", "research")
    mission1.add_spaceship(ship1)
    mission1.add_spaceship(ship2)
    print(mission1)
    # Меняем статус миссии.
    mission1.update_status("in_progress")
    print("После обновления статуса:", mission1)
    # Сериализация в словарь (для последующей отдачи через API).
    print("JSON-представление миссии:", mission1.to_dict())

    print("\n=== Проверка класса CrewMember ===")
    # Создаём несколько членов экипажа с разными ролями.
    captain = CrewMember(1001, "Елена Соколова", "captain")
    engineer = CrewMember(1002, "Игорь Волков", "engineer")
    pilot = CrewMember(1003, "Мария Лебедева", "pilot")
    print(captain)
    print(engineer)
    print(pilot)
    # Меняем роль члена экипажа.
    pilot.update_role("engineer")
    print("После смены роли:", pilot)
    print("\nВсе классы работают корректно.")