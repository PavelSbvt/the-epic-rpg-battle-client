from __future__ import annotations

from enum import Enum


class Actions(Enum):
    """Доступные действия персонажа в бою."""

    BUFF = 1
    NORMAL_ATTACK = 2
    SPECIAL_ATTACK = 3


class Character:
    """Базовый класс персонажа.

    Хранит имя, здоровье, силу и состояние активных эффектов.
    """

    name: str
    max_hp: int
    hp: int
    power: int
    iron_skin_active: bool = False
    arcane_shield_active: bool = False
    assassin_charges: int = 0

    def __init__(self, name: str, hp: int, power: int):
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.power = power

    def is_alive(self) -> bool:
        """Возвращает True, если персонаж ещё жив."""
        return self.hp > 0

    def take_damage(self, damage: int) -> None:
        """Наносит персонажу урон с учётом активных защитных эффектов."""
        if self.arcane_shield_active:
            self.arcane_shield_active = False
            return
        if self.iron_skin_active:
            damage = damage // 2
            self.iron_skin_active = False
        self.hp = max(0, self.hp - damage)

    def get_effective_power(self) -> int:
        """Возвращает текущую силу атаки с учётом баффов."""
        if self.assassin_charges > 0:
            return self.power + 40
        return self.power

    def use_buff(self) -> None:
        """Применяет бафф персонажа. Переопределяется в наследниках."""
        pass

    def normal_attack(self, target: Character) -> None:
        """Выполняет обычную атаку по цели."""
        dmg = self.get_effective_power()
        if self.assassin_charges > 0:
            self.assassin_charges -= 1
        target.take_damage(dmg)

    def special_attack(self, target: Character) -> None:
        """Выполняет специальную атаку. Переопределяется в наследниках."""
        pass


class Warrior(Character):
    """Воин: высокое здоровье, лечится и получает броню при баффе."""

    def __init__(self):
        super().__init__("Warrior", 260, 40)

    def use_buff(self) -> None:
        """Включает железную кожу и восстанавливает 40 HP."""
        self.iron_skin_active = True
        self.hp = min(self.max_hp, self.hp + 40)

    def special_attack(self, target: Character) -> None:
        """Наносит 75 единиц урона."""
        target.take_damage(75)


class Mage(Character):
    """Маг: среднее здоровье, высокий урон, щит от магии."""

    def __init__(self):
        super().__init__("Mage", 200, 50)

    def use_buff(self) -> None:
        """Активирует арканный щит, поглощающий следующий удар."""
        self.arcane_shield_active = True

    def special_attack(self, target: Character) -> None:
        """Наносит 90 единиц урона."""
        target.take_damage(90)


class Assassin(Character):
    """Ассасин: низкое здоровье, но усиленные атаки за заряды."""

    def __init__(self) -> None:
        super().__init__("Assassin", 235, 30)

    def use_buff(self) -> None:
        """Даёт 3 заряда усиленных атак."""
        self.assassin_charges = 3

    def special_attack(self, target: Character) -> None:
        """Наносит двойной урон с учётом зарядов."""
        dmg = self.get_effective_power() * 2
        if self.assassin_charges > 0:
            self.assassin_charges -= 1
        target.take_damage(dmg)


class Battle:
    """Управляет пошаговым боем между двумя персонажами."""

    char1: Character
    char2: Character
    is_over: bool = False

    def __init__(self, char1: Character, char2: Character):
        self.char1 = char1
        self.char2 = char2

    @staticmethod
    def _execute_action(
        actor: Character,
        target: Character,
        action: Actions,
    ) -> None:
        """Выполняет действие actor против target."""
        if action == Actions.BUFF:
            actor.use_buff()
        elif action == Actions.NORMAL_ATTACK:
            actor.normal_attack(target)
        elif action == Actions.SPECIAL_ATTACK:
            actor.special_attack(target)

    @staticmethod
    def _class_name(char: Character) -> str:
        """Возвращает имя класса персонажа."""
        return type(char).__name__

    def play_turn(self, act_1: Actions, act_2: Actions) -> str:
        """Проводит один ход: сначала char1, затем char2, если жив."""
        if self.is_over:
            return "This battle is over!"

        self._execute_action(self.char1, self.char2, act_1)
        if not self.char2.is_alive():
            self.is_over = True
            return (
                f"The {self._class_name(self.char1)} won! "
                f"Remaining HP = {self.char1.hp}"
            )

        self._execute_action(self.char2, self.char1, act_2)
        if not self.char1.is_alive():
            self.is_over = True
            return (
                f"The {self._class_name(self.char2)} won! "
                f"Remaining HP = {self.char2.hp}"
            )

        return (
            f"{self._class_name(self.char1)} HP = {self.char1.hp}, "
            f"{self._class_name(self.char2)} HP = {self.char2.hp}"
        )
