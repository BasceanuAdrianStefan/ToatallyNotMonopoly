import math
from dataclasses import dataclass, field


@dataclass
class Property:
    name: str
    colour: str
    poz: int
    price: int
    house_price: int
    rent: list[int] = field(default_factory=list)
    owner: str | None = None
    houses: int = 0
    mortgaged: bool = False
    
    @property
    def mortgage(self) -> int:
        return self.price // 2

    @property
    def mortgage_buy(self) -> int:
        return math.ceil(self.mortgage * 1.1)


@dataclass
class Railway:
    name: str
    poz: int
    price: int = 200
    rent: list[int] = field(default_factory=lambda: [25, 50, 100, 200])
    owner: str | None = None
    mortgaged: bool = False
    @property
    def mortgage(self) -> int:
        return self.price // 2

    @property
    def mortgage_buy(self) -> int:
        return math.ceil(self.mortgage * 1.1)


@dataclass
class Utility:
    name: str
    poz: int
    price: int = 150
    rent: int = 4
    owner: str | None = None
    mortgaged: bool = False

    @property
    def mortgage(self) -> int:
        return self.price // 2

    @property
    def mortgage_buy(self) -> int:
        return math.ceil(self.mortgage * 1.1)


@dataclass
class Event:
    name: str
    poz: int
    event_type: str
    move: int | None = None
    money: int = 0


Tile = Property | Railway | Event | Utility



def build() -> list[Tile]:
    board: list[Tile] = [
        Event("Start", 0, "start", money=200),
        Property("Ion Bratianu Park", "brown", 1, 60, 50, [2, 4, 10, 30, 90, 160, 250]),
        Event("Chest", 2, "chest"),
        Property("Liberty Park", "brown", 3, 60, 50, [4, 8, 20, 60, 180, 320, 450]),
        Event("Pay 200", 4, "pay", money=-200),
        Railway("Bus Station Nufarul", 5),
        Property("Oradea Shopping City", "light_blue", 6, 100, 50, [6, 12, 30, 90, 270, 400, 550]),
        Event("Chance", 7, "chance"),
        Property("Prima Shops", "light_blue", 8, 100, 50, [6, 12, 30, 90, 270, 400, 550]),
        Property("Lotus Center", "light_blue", 9, 120, 50, [8, 16, 40, 100, 300, 450, 600]),
        Event("Jail", 10, "prison"),
        Property("Moon Church", "pink", 11, 140, 100, [10, 20, 50, 150, 450, 625, 750]),
        Utility("Electrical Company", 12),
        Property("Zoo", "pink", 13, 140, 100, [10, 20, 50, 150, 450, 625, 750]),
        Property("Tarii Crisurilor Museum", "pink", 14, 160, 100, [12, 24, 60, 180, 500, 700, 900]),
        Railway("Central Railway", 15),
        Property("1st December Park", "orange", 16, 180, 100, [14, 28, 70, 200, 550, 750, 950]),
        Event("Chest", 17, "chest"),
        Property("Ciuperca", "orange", 18, 180, 100, [14, 28, 70, 200, 550, 750, 950]),
        Property("AquaPark Nymphea", "orange", 19, 200, 100, [16, 32, 80, 220, 600, 800, 1000]),
        Event("Free Parking", 20, "free_parking"),
        Property("Calea Republicii", "red", 21, 220, 150, [18, 36, 90, 250, 700, 875, 1050]),
        Event("Chance", 22, "chance"),
        Property("Palatul Moskovits Miksa", "red", 23, 220, 150, [18, 36, 90, 250, 700, 875, 1050]),
        Property("Vasile Alecsandri", "red", 24, 240, 150, [20, 40, 100, 300, 750, 925, 1100]),
        Railway("West Railway", 25),
        Property("Palatul Baroc", "yellow", 26, 260, 150, [22, 44, 110, 330, 800, 975, 1150]),
        Property("Teatrul Regina Maria", "yellow", 27, 260, 150, [22, 44, 110, 330, 800, 975, 1150]),
        Utility("Water Company", 28),
        Property("Casa Darvas-La Roche", "yellow", 29, 280, 150, [24, 48, 120, 360, 850, 1025, 1200]),
        Event("Go to Jail", 30, "go_to_prison", move=10),
        Property("Piata Ferdinand", "green", 31, 300, 200, [26, 52, 130, 390, 900, 1100, 1275]),
        Property("Cetatea Oradea", "green", 32, 300, 200, [26, 52, 130, 390, 900, 1100, 1275]),
        Event("Chest", 33, "chest"),
        Property("Palatul Vulturul Negru", "green", 34, 320, 200, [28, 56, 150, 450, 1000, 1200, 1400]),
        Railway("East Railway", 35),
        Event("Chance", 36, "chance"),
        Property("Piata Unirii", "dark_blue", 37, 350, 200, [35, 70, 175, 500, 1100, 1300, 1500]),
        Event("Tax 100", 38, "pay", money=-100),
        Property("Baile Felix", "dark_blue", 39, 400, 200, [50, 100, 200, 600, 1400, 1700, 2000]),
    ]
    return board




