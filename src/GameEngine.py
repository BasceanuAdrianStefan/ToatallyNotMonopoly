import random
from dataclasses import *

from cards import *

card: object = None
card_kind: str = ""
@dataclass
class GameState:
    board: list
    players: list
    current_idx: int = 0
    phase: str = "ROLL"  # "ROLL", "BUY_DECISION", "END_TURN", "GAME_OVER" ,"AUCTION", "DEBT"
    last_dice: tuple[int, int] = (0, 0)
    log: list[str] = field(default_factory=list)
    auction_bid: int = 0                  # oferta cea mai mare
    auction_leader: int | None = None     # indexul celui care conduce
    auction_turn: int = 0                 # al cui e rândul să liciteze
    auction_players: list[int] = field(default_factory=list)
    debt: int = 0
    creditor: int | None = None
    doubles: int = 0
    
    def roll_dice(self) -> tuple[int, int]:
        d1, d2 = random.randint(1, 6), random.randint(1, 6)
        self.last_dice = (d1, d2)
        return d1, d2

    @property
    def current_player(self):
        return self.players[self.current_idx]

    def add_log(self, msg: str) -> None:
        self.log.append(msg)
        self.log = self.log[-12:]

    
    def step_turn_roll(self) -> None:
        if self.phase != "ROLL":
            return
        p = self.current_player
        d1, d2 = self.roll_dice()
        total = d1 + d2
        
            
        if not self.handle_doubles(p, d1 == d2):     # linia care lipsea
            return
        passed_go = p.move(total, board_size=len(self.board))
        tile = self.board[p.poz]
        self.add_log(f"{p.name} a dat {d1}+{d2}={total} -> {tile.name}")
        if passed_go:
            self.add_log(f"{p.name} a trecut pe la Start (+200)")
        self.resolve_tile(total)
        

    def resolve_tile(self, total: int) -> None:
        p = self.current_player
        tile = self.board[p.poz]
        owner = getattr(tile, "owner", None)
        price = getattr(tile, "price", None)
        kind = getattr(tile, "event_type", None)
        
        if price is not None and owner is None:
            self.phase = "BUY_DECISION"
            return
        self.phase = "END_TURN"
            
        if price is not None and owner != p.name:
            self.pay_rent(tile, total)
        elif kind == "pay":
            self.charge(-tile.money, None)
        elif kind in ("chance", "chest"):
            self.draw_card(kind)
        elif getattr(tile,"event_type",None)=="go_to_prison":
            self.send_to_jail()

    def handle_doubles(self, p, double: bool) -> bool:
        """Întoarce True dacă pionul trebuie să se miște."""
        if p.in_jail:
            self.doubles = 0                  # din pușcărie nu mai dai o dată
            if double:
                p.in_jail = False
                p.jail_turns = 0
                self.add_log(f"{p.name} iese cu dublă")
                return True
            p.jail_turns += 1
            if p.jail_turns < 3:
                self.add_log(f"{p.name} rămâne în pușcărie")
                self.phase = "END_TURN"
                return False
            p.in_jail = False
            p.jail_turns = 0
            self.charge(50, None)
            return self.phase == "ROLL"       # False dacă nu are bani (DEBT)

        self.doubles = self.doubles + 1 if double else 0
        if self.doubles == 3:
            self.add_log(f"{p.name}: a 3-a dublă!")
            self.send_to_jail()
            return False
        return True

    def send_to_jail(self) -> None:
        p = self.current_player
        p.poz = 10
        p.in_jail = True
        p.jail_turns = 0
        self.doubles = 0
        self.phase = "END_TURN"
        self.add_log(f"{p.name} merge la pușcărie")

    def draw_card(self, kind: str) -> None:
        self.card = random.choice(CHANCE_DECK if kind == "chance" else CHEST_DECK)
        self.card_kind = kind
        self.phase = "CARD"

    def apply_card(self) -> None:
        if self.phase != "CARD":
            return
        p, card = self.current_player, self.card
        self.card = None
        self.phase = "END_TURN"
        self.add_log(f"{p.name}: {card.description}")

        if card.jail_card:
            p.jail_cards += 1
        if card.money and card.money > 0:
            p.money += card.money
        elif card.money:
            self.charge(-card.money, None)
        if card.per_house or card.per_hotel:
            houses = [getattr(t, "houses", 0) for t in p.properties]
            cost = (sum(h for h in houses if h < 5) * (card.per_house or 0)
                    + houses.count(5) * (card.per_hotel or 0))
            self.charge(cost, None)
        if card.move_to == 10:                  # cartea trimite la pușcărie
            self.send_to_jail()
        elif card.move_to is not None:
            p.move_to(card.move_to, collect_go=card.collect_go)
            self.resolve_tile(sum(self.last_dice))

    def buy_current(self) -> bool:
        if self.phase != "BUY_DECISION":
            return False
        p = self.current_player
        tile = self.board[p.poz]
        price = getattr(tile, "price", 0)
        if getattr(tile, "owner", None) is not None or not p.can_afford(price):
            return False
        p.pay(price)
        p.add_property(tile)
        self.add_log(f"{p.name} a cumpărat {tile.name} ({price})")
        self.phase = "END_TURN"
        return True

    def pass_buy(self) -> None:
        self.add_log(f"{self.current_player.name} a refuzat cumpărarea.")
        self.phase = "END_TURN"

    def end_turn(self) -> None:
        alive = [pl for pl in self.players if not pl.bankrupt]
        if len(alive) <= 1:
            self.phase = "GAME_OVER"
            return
        p = self.current_player
        if self.doubles and not p.bankrupt and not p.in_jail:
            self.phase = "ROLL"               # același jucător dă din nou
            return
        self.doubles = 0
        for _ in range(len(self.players)):
            self.current_idx = (self.current_idx + 1) % len(self.players)
            if not self.current_player.bankrupt:
                break
        self.phase = "ROLL"

    def start_auction(self) -> None:
        if self.phase != "BUY_DECISION":
            return
        self.auction_bid = 0
        self.auction_leader = None
        self.auction_players = [i for i, p in enumerate(self.players) if not p.bankrupt]
        self.auction_turn = self.current_idx       # începe cel care a dat cu zarul
        self.phase = "AUCTION"
        self.add_log(f"Licitație pentru {self.board[self.current_player.poz].name}")

    def place_bid(self, step: int) -> bool:
        if self.phase != "AUCTION":
            return False
        player = self.players[self.auction_turn]
        total = self.auction_bid + step
        if step <= 0 or not player.can_afford(total):
            return False
        self.auction_bid = total
        self.auction_leader = self.auction_turn
        self.add_log(f"{player.name} oferă {total}")
        self.auction_turn = self._next_bidder()
        self._check_auction_end()
        return True

    def auction_pass(self) -> None:
        if self.phase != "AUCTION":
            return
        quitter = self.auction_turn
        self.add_log(f"{self.players[quitter].name} se retrage")
        self.auction_turn = self._next_bidder()    # întâi aflăm cine urmează
        self.auction_players.remove(quitter)       # apoi îl scoatem
        self._check_auction_end()

    def _next_bidder(self) -> int:
        idx = self.auction_turn
        for _ in range(len(self.players)):
            idx = (idx + 1) % len(self.players)
            if idx in self.auction_players:
                break
        return idx

    def _check_auction_end(self) -> None:
        nobody = not self.auction_players
        only_leader = self.auction_players == [self.auction_leader]
        if not (nobody or only_leader):
            return
        tile = self.board[self.current_player.poz]
        if self.auction_leader is None:
            self.add_log(f"Nimeni nu a cumpărat {tile.name}")
        else:
            winner = self.players[self.auction_leader]
            winner.pay(self.auction_bid)
            winner.add_property(tile)
            self.add_log(f"{winner.name} câștigă {tile.name} cu {self.auction_bid}")
        self.phase = "END_TURN"


    def execute_trade(self, a: int, b: int, give: list, take: list,money_a: int, money_b: int) -> bool:
        first, second = self.players[a], self.players[b]

        if self.phase not in ("ROLL", "END_TURN") or a == b:
            return False
        if first.bankrupt or second.bankrupt:
            return False
        if not (0 <= money_a <= first.money and 0 <= money_b <= second.money):
            return False
        if any(t not in first.properties for t in give):
            return False
        if any(t not in second.properties for t in take):
            return False
        if any(getattr(t, "houses", 0) > 0 for t in give + take):
            return False                      # nu se dau proprietăți cu case

        first.money += money_b - money_a
        second.money += money_a - money_b
        for tile in give:
            first.properties.remove(tile)
            second.add_property(tile)
        for tile in take:
            second.properties.remove(tile)
            first.add_property(tile)
        self.add_log(f"{first.name} și {second.name} au făcut un schimb")
        return True

    def color_group(self, colour: str) -> list:
            return [t for t in self.board if getattr(t, "colour", None) == colour]

    def has_set(self, tile) -> bool:
        if not hasattr(tile, "colour") or tile.owner is None:
            return False
        return all(t.owner == tile.owner for t in self.color_group(tile.colour))

    

    def build_house(self, tile) -> bool:
        if not self.can_build(tile):
            return False
        self.current_player.pay(tile.house_price)
        tile.houses += 1
        self.add_log(f"{self.current_player.name} a construit pe {tile.name}")
        return True


    def sell_house(self, tile) -> bool:
        if not self.can_sell(tile):
            return False
        tile.houses -= 1
        self.current_player.money += tile.house_price
        self.add_log(f"{self.current_player.name} a vândut o casă de pe {tile.name}")
        return True

    def calc_rent(self, tile, dice_total: int) -> int:
        kind = type(tile).__name__
        same = sum(1 for t in self.board if type(t).__name__ == kind and t.owner == tile.owner)
        if kind == "Railway":
            return tile.rent[same - 1]
        if kind == "Utility":
            return dice_total * (10 if same == 2 else 4)
        if tile.houses > 0:
            return tile.rent[tile.houses + 1]
        return tile.rent[1] if self.has_set(tile) else tile.rent[0]

    def can_build(self, tile) -> bool:
        p = self.current_player
        if self.phase not in ("ROLL", "END_TURN") or not self.has_set(tile):
            return False
        group = self.color_group(tile.colour)
        if any(t.mortgaged for t in group):
            return False
        return (tile.owner == p.name and tile.houses < 5 and p.can_afford(tile.house_price))

    def can_sell(self, tile) -> bool:
        if self.phase not in ("ROLL", "END_TURN", "DEBT") or getattr(tile, "houses", 0) == 0:
            return False
        return tile.owner == self.current_player.name

    def can_mortgage(self, tile) -> bool:
        if self.phase not in ("ROLL", "END_TURN", "DEBT"):
            return False
        if tile.owner != self.current_player.name or tile.mortgaged:
            return False
        if hasattr(tile, "colour"):
            return not any(t.houses for t in self.color_group(tile.colour))
        return True

    def can_unmortgage(self, tile) -> bool:
        p = self.current_player
        return (self.phase in ("ROLL", "END_TURN") and tile.mortgaged
                and tile.owner == p.name and p.can_afford(tile.mortgage_buy))

    def toggle_mortgage(self, tile) -> None:
        p = self.current_player
        if self.can_mortgage(tile):
            tile.mortgaged = True
            p.money += tile.mortgage
            self.add_log(f"{p.name} a ipotecat {tile.name}")
        elif self.can_unmortgage(tile):
            p.pay(tile.mortgage_buy)
            tile.mortgaged = False
            self.add_log(f"{p.name} a răscumpărat {tile.name}")

    def pay_rent(self, tile, dice_total: int) -> None:
        if tile.mortgaged:
            self.add_log(f"{tile.name} e ipotecată, nu se plătește chirie")
            return
        landlord = next(pl for pl in self.players if pl.name == tile.owner)
        self.charge(self.calc_rent(tile, dice_total), landlord)

    def total_value(self, p) -> int:
        value = p.money
        for t in p.properties:
            value += getattr(t, "houses", 0) * getattr(t, "house_price", 0)
            if not t.mortgaged:
                value += t.mortgage
        return value

    def charge(self, amount: int, creditor) -> None:
        p = self.current_player
        if p.pay(amount, creditor):
            self.add_log(f"{p.name} plătește {amount}")
        elif self.total_value(p) >= amount:
            self.debt = amount
            self.creditor = None if creditor is None else self.players.index(creditor)
            self.phase = "DEBT"
            self.add_log(f"{p.name} trebuie să strângă {amount}")
        else:
            self.go_bankrupt(p, creditor)

    def pay_debt(self) -> None:
        if self.phase != "DEBT":
            return
        creditor = None if self.creditor is None else self.players[self.creditor]
        if self.current_player.pay(self.debt, creditor):
            self.add_log(f"{self.current_player.name} a plătit datoria de {self.debt}")
            self.debt = 0
            self.phase = "END_TURN"

    def go_bankrupt(self, p, creditor) -> None:
        for t in p.properties:
            if getattr(t, "houses", 0):
                p.money += t.houses * t.house_price
                t.houses = 0
        for t in p.properties:
            if creditor is None:             # datorie la bancă: redevin libere
                t.owner = None
                t.mortgaged = False
            else:
                creditor.add_property(t)
        if creditor is not None:
            creditor.money += p.money
        p.money = 0
        p.properties = []
        p.bankrupt = True
        self.add_log(f"{p.name} a dat faliment")

        alive = [pl for pl in self.players if not pl.bankrupt]
        if len(alive) == 1:
            self.phase = "GAME_OVER"
            self.add_log(f"{alive[0].name} a câștigat!")
        else:
            self.phase = "END_TURN"
        
    
