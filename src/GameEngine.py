import random
from dataclasses import dataclass, field


@dataclass
class GameState:
    board: list
    players: list
    current_idx: int = 0
    phase: str = "ROLL"  # "ROLL", "BUY_DECISION", "END_TURN", "GAME_OVER" ,"AUCTION"
    last_dice: tuple[int, int] = (0, 0)
    log: list[str] = field(default_factory=list)

    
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

    

    def step_turn_roll(self) -> dict:
        p = self.current_player
        d1, d2 = self.roll_dice()
        total = d1 + d2
        old_poz = p.poz
        passed_go = p.move(total, board_size=len(self.board))
        tile = self.board[p.poz]
        self.add_log(f"{p.name} a dat {d1}+{d2}={total} -> {tile.name}")
        if passed_go:
            self.add_log(f"{p.name} a trecut pe la Start (+200)")

        info = {"dice": (d1, d2), "tile": tile, "action": None}
        owner = getattr(tile, "owner", None)
        price = getattr(tile, "price", None)

        if price is not None and owner is None:
            self.phase = "BUY_DECISION"
            info["action"] = "OFFER_BUY"
        else:
            self.phase = "END_TURN"
        return info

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


        
    
