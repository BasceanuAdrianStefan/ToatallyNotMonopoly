from dataclasses import *


@dataclass
class Card:
    description: str
    move_to: int | None = None
    money: int | None = None
    jail_card: bool = False
    collect_go: bool = False
    per_house: int | None = None
    per_hotel: int | None = None
    


Chance = Card
Chest = Card
CHANCE_DECK: list[Chance]=[
    #Chance("Go to Start",0,collect_go=True),
    Chance("Go to Baile Felix",39)
    ]
CHEST_DECK: list[Chest]=[
    Chance("Go to jail !",10,jail_card = True, collect_go=False)]