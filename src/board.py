from dataclasses import dataclass, field
import math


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
        Event("Start", 1, "start", money=200),
        Property("Ion Bratianu Park", "brown", 2, 60, 50, [2, 4, 10, 30, 90, 160, 250]),
        Event("Chest", 3, "chest"),
        Property("Liberty Park", "brown", 4, 60, 50, [4, 8, 20, 60, 180, 320, 450]),
        Event("Pay 200", 5, "pay", money=-200),
        Railway("Bus Station Nufarul", 6),
        Property("Oradea Shopping City", "light_blue", 7, 100, 50, [6, 12, 30, 90, 270, 400, 550]),
        Event("Chance", 8, "chance"),
        Property("Prima Shops", "light_blue", 9, 100, 50, [6, 12, 30, 90, 270, 400, 550]),
        Property("Lotus Center", "light_blue", 10, 120, 50, [8, 16, 40, 100, 300, 450, 600]),
        Event("Prison", 11, "prison"),
        Property("Moon Church", "pink", 12, 140, 100, [10, 20, 50, 150, 450, 625, 750]),
        Utility("Electrical Company", 13),
        Property("Zoo", "pink", 14, 140, 100, [10, 20, 50, 150, 450, 625, 750]),
        Property("Tarii Crisurilor Museum", "pink", 15, 160, 100, [12, 24, 60, 180, 500, 700, 900]),
        Railway("Central Railway", 16),
        Property("1st December Park", "orange", 17, 180, 100, [14, 28, 70, 200, 550, 750, 950]),
        Event("Chest", 18, "chest"),
        Property("Ciuperca", "orange", 19, 180, 100, [14, 28, 70, 200, 550, 750, 950]),
        Property("AquaPark Nymphea", "orange", 20, 200, 100, [16, 32, 80, 220, 600, 800, 1000]),
        Event("Free Parking", 21, "free_parking"),
        Property("Calea Republicii", "red", 22, 220, 150, [18, 36, 90, 250, 700, 875, 1050]),
        Event("Chance", 23, "chance"),
        Property("Moskovits Miksa Palace", "red", 24, 220, 150, [18, 36, 90, 250, 700, 875, 1050]),
        Property("Vasile Alecsandri Street", "red", 25, 240, 150, [20, 40, 100, 300, 750, 925, 1100]),
        Railway("Tram Station", 26),
        Property("Palatul Baroc", "yellow", 27, 260, 150, [22, 44, 110, 330, 800, 975, 1150]),
        Property("Teatrul Regina Maria", "yellow", 28, 260, 150, [22, 44, 110, 330, 800, 975, 1150]),
        Utility("Water Company", 29),
        Property("Casa Darvas-La Roche", "yellow", 30, 280, 150, [24, 48, 120, 360, 850, 1025, 1200]),
        Event("Go to Prison", 31, "go_to_prison", move=11),
        Property("Piata Ferdinand", "green", 32, 300, 200, [26, 52, 130, 390, 900, 1100, 1275]),
        Property("Cetatea Oradea", "green", 33, 300, 200, [26, 52, 130, 390, 900, 1100, 1275]),
        Event("Chest", 34, "chest"),
        Property("Palatul Vulturul Negru", "green", 35, 320, 200, [28, 56, 150, 450, 1000, 1200, 1400]),
        Railway("Oradea International Airport", 36),
        Event("Chance", 37, "chance"),
        Property("Piata Unirii", "dark_blue", 38, 350, 200, [35, 70, 175, 500, 1100, 1300, 1500]),
        Event("Tax 100", 39, "pay", money=-100),
        Property("Baile Felix", "dark_blue", 40, 400, 200, [50, 100, 200, 600, 1400, 1700, 2000]),
    ]
    return board