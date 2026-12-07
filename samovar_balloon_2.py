"""Самоварный аэростат «Пыхтун» (реализация по SPEC.md v1.1)."""

import math

_LIFT_KG_PER_M3 = 0.25
_MAX_STEAM = 100.0
_STEAM_PER_CUP = 5
_AIR_STEAM_PER_KM = 2.0
_GROUND_STEAM_PER_KM = 3.0
_GROUND_SPEED_FACTOR = 0.25
_TERRAINS = ("air", "ground", "water")
_OBSTACLES = ("wall", "river", "low_bridge")


class CrazyVehicleError(Exception):
    """Базовое исключение для всех безумных средств передвижения."""


class SamovarError(CrazyVehicleError):
    """Базовое доменное исключение самоварного аэростата."""


class SamovarCannotSwim(SamovarError):
    """Попытка войти в воду."""


class SamovarOutOfSteam(SamovarError):
    """Не хватает пара."""

    def __init__(self, required: float, available: float) -> None:
        # Без округления: иначе "required 0.2, have 0.2" (SPEC 3.0 п. 7).
        super().__init__(
            f"not enough steam: required {required}, have {available}"
        )
        self.required = float(required)
        self.available = float(available)


class SamovarTooHeavy(SamovarError):
    """Масса больше грузоподъёмности оболочки."""


class SamovarBalloonTorn(SamovarError):
    """Полёт с порванной оболочкой."""


def _check_number_type(value: object, param: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{param} must be a number")


def _check_string_type(value: object, param: str) -> None:
    if not isinstance(value, str):
        raise TypeError(f"{param} must be a string")


def _to_finite(value: float, param: str) -> float:
    """Приводит проверенное по типу число к конечному float."""
    try:
        result = float(value)
    except OverflowError:
        raise ValueError(f"{param} must be finite") from None
    if not math.isfinite(result):
        raise ValueError(f"{param} must be finite")
    return result


def _to_positive(value: float, param: str) -> float:
    result = _to_finite(value, param)
    if result <= 0:
        raise ValueError(f"{param} must be positive")
    return result


class SamovarBalloon:
    """Тепловой аэростат с самоваром вместо гондолы."""

    def __init__(
        self,
        name: str,
        mass_kg: float,
        balloon_volume_m3: float,
        max_speed_kmh: float,
        steam: float = 100.0,
    ) -> None:
        # Сначала все типы, потом все значения (SPEC 3.0 п. 3).
        _check_string_type(name, "name")
        _check_number_type(mass_kg, "mass_kg")
        _check_number_type(balloon_volume_m3, "balloon_volume_m3")
        _check_number_type(max_speed_kmh, "max_speed_kmh")
        _check_number_type(steam, "steam")

        if not name.strip():
            raise ValueError("name must not be empty")
        mass = _to_positive(mass_kg, "mass_kg")
        volume = _to_positive(balloon_volume_m3, "balloon_volume_m3")
        speed = _to_positive(max_speed_kmh, "max_speed_kmh")
        start_steam = _to_finite(steam, "steam")
        if not 0 <= start_steam <= _MAX_STEAM:
            raise ValueError("steam must be between 0 and 100")

        self._name = name
        self._mass_kg = mass
        self._balloon_volume_m3 = volume
        self._max_speed_kmh = speed
        self._steam = start_steam
        self._position_km = 0.0
        self._is_flying = False
        self._balloon_intact = True

    # ------------------------------------------------------------------
    # Атрибуты только для чтения (SPEC 3.3)
    # ------------------------------------------------------------------

    @property
    def name(self) -> str:
        return self._name

    @property
    def mass_kg(self) -> float:
        return self._mass_kg

    @property
    def balloon_volume_m3(self) -> float:
        return self._balloon_volume_m3

    @property
    def max_speed_kmh(self) -> float:
        return self._max_speed_kmh

    @property
    def steam(self) -> float:
        return self._steam

    @property
    def position_km(self) -> float:
        return self._position_km

    @property
    def is_flying(self) -> bool:
        return self._is_flying

    @property
    def balloon_intact(self) -> bool:
        return self._balloon_intact

    @property
    def lift_capacity_kg(self) -> float:
        return self._balloon_volume_m3 * _LIFT_KG_PER_M3

    @property
    def can_fly(self) -> bool:
        return (
            self._balloon_intact
            and not self._is_too_heavy()
            and self._steam > 0
        )

    # ------------------------------------------------------------------
    # Методы (SPEC 3.4)
    # ------------------------------------------------------------------

    def move(self, distance_km: float, terrain: str) -> float:
        """Перемещает аппарат и возвращает время в часах."""
        distance, required = self._plan_move(distance_km, terrain)
        flying = terrain == "air"

        if flying:
            if not self._balloon_intact:
                raise SamovarBalloonTorn("balloon is torn")
            if self._is_too_heavy():
                raise SamovarTooHeavy(
                    f"too heavy to fly: mass {self._mass_kg:g} kg, "
                    f"lift {self.lift_capacity_kg:g} kg"
                )
        self._ensure_steam(required)

        # Время считается до изменения состояния: метод остаётся атомарным.
        if flying:
            hours = distance / self._max_speed_kmh
        else:
            # Два деления: произведение скорости на 0.25 может стать нулём.
            hours = distance / self._max_speed_kmh / _GROUND_SPEED_FACTOR

        self._steam -= required
        self._position_km += distance
        self._is_flying = flying
        return hours

    def can_overcome(self, obstacle: str) -> bool:
        """Проверяет, преодолимо ли препятствие в текущем состоянии."""
        _check_string_type(obstacle, "obstacle")
        if obstacle not in _OBSTACLES:
            raise ValueError(f"unknown obstacle: {obstacle}")
        if obstacle == "wall":
            return self._is_flying
        if obstacle == "river":
            return self.can_fly
        return not self._is_flying

    def calculate_steam(self, distance_km: float, terrain: str) -> float:
        """Считает расход пара без изменения состояния."""
        return self._plan_move(distance_km, terrain)[1]

    def add_coal(self, amount: float) -> None:
        """Пополняет запас пара, но не выше максимума."""
        _check_number_type(amount, "amount")
        value = _to_positive(amount, "amount")
        self._steam = min(_MAX_STEAM, self._steam + value)

    def brew_tea(self, cups: int) -> None:
        """Тратит пар на чай: 5 единиц за чашку."""
        if isinstance(cups, bool) or not isinstance(cups, int):
            raise TypeError("cups must be an int")
        if cups < 1:
            raise ValueError("cups must be at least 1")
        required = cups * _STEAM_PER_CUP
        # int сравнивается с float точно, даже если не помещается во float.
        if required > self._steam:
            try:
                required_float = float(required)
            except OverflowError:
                required_float = math.inf
            raise SamovarOutOfSteam(required_float, self._steam)
        self._steam -= required

    def tear_balloon(self) -> None:
        """Рвёт оболочку; аппарат совершает аварийную посадку."""
        self._balloon_intact = False
        self._is_flying = False

    def patch_balloon(self) -> None:
        """Латает оболочку, не меняя остальное состояние."""
        self._balloon_intact = True

    def get_status(self) -> dict:
        """Возвращает новый словарь со снимком состояния."""
        return {
            "name": self.name,
            "steam": self.steam,
            "position_km": self.position_km,
            "is_flying": self.is_flying,
            "balloon_intact": self.balloon_intact,
            "can_fly": self.can_fly,
        }

    # ------------------------------------------------------------------
    # Внутренние методы
    # ------------------------------------------------------------------

    def _is_too_heavy(self) -> bool:
        return self._mass_kg > self.lift_capacity_kg

    def _plan_move(self, distance_km: float, terrain: str) -> tuple:
        """Общие проверки move и calculate_steam: (дистанция, расход)."""
        _check_number_type(distance_km, "distance_km")
        _check_string_type(terrain, "terrain")
        distance = _to_positive(distance_km, "distance_km")
        if terrain not in _TERRAINS:
            raise ValueError(f"unknown terrain: {terrain}")
        if terrain == "water":
            raise SamovarCannotSwim(
                "samovar cannot swim: water puts out the fire"
            )
        rate = _AIR_STEAM_PER_KM if terrain == "air" else _GROUND_STEAM_PER_KM
        return distance, distance * rate

    def _ensure_steam(self, required: float) -> None:
        # Точное сравнение без допуска (SPEC 3.0 п. 7).
        if required > self._steam:
            raise SamovarOutOfSteam(required, self._steam)
