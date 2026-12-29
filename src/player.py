from dataclasses import dataclass, field


@dataclass
class Player:
    name: str
    poz: int = 0         
    money: int = 1500
    in_jail: bool = False
    jail_turns: int = 0
    jail_cards: int = 0
    bankrupt: bool = False
    properties: list[object] = field(default_factory=list)

    def move(self, steps: int, board_size: int = 40, pass_go_reward: int = 200) -> bool:
        old_poz = self.poz
        new_poz = (self.poz + steps) % board_size
        passed_go = steps > 0 and (old_poz + steps) >= board_size
        self.poz = new_poz
        if passed_go:
            self.money += pass_go_reward
        return passed_go

    def move_to(self, target_poz: int, board_size: int = 40, pass_go_reward: int = 200, collect_go: bool = False) -> None:
        if collect_go and target_poz < self.poz:
            self.money += pass_go_reward
        self.poz = target_poz % board_size

    def can_afford(self, amount: int) -> bool:
        return self.money >= amount

    def pay(self, amount: int, creditor: "Player | None" = None) -> bool:
        if amount <= 0:
            return True
        if self.money < amount:
            return False
        self.money -= amount
        if creditor is not None:
            creditor.money += amount
        return True

    def add_property(self, tile) -> None:
        tile.owner = self.name
        if tile not in self.properties:
            self.properties.append(tile)

    def owns_color_set(self, colour: str, board: list) -> bool:
        group = [t for t in board if getattr(t, "colour", None) == colour]
        return bool(group) and all(t.owner == self.name for t in group)

    def railway_count(self, board: list) -> int:
        return sum(1 for t in board if type(t).__name__ == "Railway" and t.owner == self.name)

    def utility_count(self, board: list) -> int:
        return sum(1 for t in board if type(t).__name__ == "Utility" and t.owner == self.name)