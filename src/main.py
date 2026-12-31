import math

import pygame

from board import Property, build
from GameEngine import GameState
from graphics import circle, rounded
from player import Player

W, H = 1440, 900
BG, GOLD, IVORY = "#12302E", "#E2B04A", "#F4EEDF"
BROWN, LIGHT_BLUE, PINK, ORANGE, RED, YELLOW, GREEN, DARK_BLUE = "#401901", "#5beafc", "#f202a6", "#f25e02" , "#f20206","#fcf405", "#0c5904", "#00044d"
PAWNS = ["#B23A34", "#24479B", "#24704A", "#7A3E8E", "#A85A12", "#1F6F78"]
COLOURS = {
    "brown": BROWN, "light_blue": LIGHT_BLUE, "pink": PINK,
    "orange": ORANGE, "red": RED, "yellow": YELLOW,
    "green": GREEN, "dark_blue": DARK_BLUE,
}
class Button:
    def __init__(self, x, y, w, h, text, on_click, style="gold"):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.on_click = on_click
        self.style = style
        self.enabled = True

    def handle(self, event):
        if (self.enabled and event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1 and self.rect.collidepoint(event.pos)):
            self.on_click()

    def draw(self, surf, font):
        hover = self.enabled and self.rect.collidepoint(pygame.mouse.get_pos())
        radius = self.rect.h // 2
        text_color = BG
        if self.style == "gold":
            rounded(surf, "#EFC66E" if hover else GOLD, self.rect, border_radius=radius)
        elif self.style == "dark":
            rounded(surf, "#1C4A47" if hover else BG, self.rect, border_radius=radius)
            text_color = IVORY
        else:                                              # contur
            if hover:
                rounded(surf, "#EDE5D0", self.rect, border_radius=radius)
            border = BG if self.enabled else "#B9C0BA"
            rounded(surf, border, self.rect, 2, border_radius=radius)
            if not self.enabled:
                rounded(surf, "#E3DAC3", self.rect, border_radius=radius)   # fundal gri
                text_color = "#6B756F"
        label = font.render(self.text, True, text_color)
        surf.blit(label, label.get_rect(center=self.rect.center))
        


class Setup:
    def __init__(self, app):
        self.app = app
        self.count = 2
        self.names = [""] * 6
        self.active = 0
        self.error = ""
        self.back_button = Button(80, 40, 140, 44, "Înapoi", self.go_back, "outline")
        self.start_button = Button(0, 0 , 380, 60, "Începe Jocul", self.start, "gold")
        self.count_buttons = []
        for n in range(2, 7):
            btn = Button(0, 180, 60, 60, str(n), lambda n=n: self.set_count(n))
            self.count_buttons.append(btn)

    def set_count(self, n):
        self.count = n
        self.active = min(self.active, n - 1)
        self.error = ""

    def go_back(self):
        self.app.scene = MainMenu(self.app)

    def start(self):
        players = [n.strip() for n in self.names[:self.count]]
        if any(not name for name in players):
            self.error = "Completează numele tuturor jucătorilor."
            return
        if len(set(players)) != len(players):
            self.error = "Numele jucătorilor trebuie să fie diferite."
            return
        self.app.scene = BoardGame(self.app, players)

    def _layout(self, w, h):
        step, bw = 80, 60
        total_w = len(self.count_buttons) * step - (step - bw)
        start_x = (w - total_w) // 2
        row_y = 180
        for i, btn in enumerate(self.count_buttons):
            btn.rect = pygame.Rect(start_x + i * step, row_y, bw, 60)
            btn.style = "gold" if (i + 2) == self.count else "dark"

        self._list_top = 275
        self._row_h = 50
        self._row_gap = 16       # spațiul între câmpurile de nume
        self._btn_gap = 24       # distanța de la ultimul jucător la „Începe Jocul”

        last_rect = self.name_rect(self.count - 1, w)
        self.start_button.rect.centerx = w // 2
        self.start_button.rect.top = last_rect.bottom + self._btn_gap

    def name_rect(self, i, w=None):
        if w is None:
            w = self.app.screen.get_width()
        rw, rh = 420, getattr(self, "_row_h", 50)
        gap = getattr(self, "_row_gap", 16)
        y = getattr(self, "_list_top", 275) + i * (rh + gap)
        return pygame.Rect((w - rw) // 2, y, rw, rh)

    

    def handle(self, event):
        w, h = self.app.screen.get_size()
        self._layout(w, h)

        self.back_button.handle(event)
        for btn in self.count_buttons:
            btn.handle(event)
        self.start_button.handle(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i in range(self.count):
                if self.name_rect(i, w).collidepoint(event.pos):
                    self.active = i

        if event.type == pygame.TEXTINPUT and len(self.names[self.active]) < 14:
            self.names[self.active] += event.text
            self.error = ""

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.names[self.active] = self.names[self.active][:-1]
            elif event.key == pygame.K_TAB:
                self.active = (self.active + 1) % self.count
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.start()

    def draw(self, surf):
        surf.fill(BG)
        w, h = surf.get_size()
        self._layout(w, h)

        title = self.app.big.render("Jucători", True, IVORY)
        surf.blit(title, title.get_rect(center=(w // 2, 100)))

        self.back_button.draw(surf, self.app.font)
        for btn in self.count_buttons:
            btn.draw(surf, self.app.font)

        for i in range(self.count):
            rect = self.name_rect(i, w)
            is_active = i == self.active
            rounded(surf, "#FFFDF7" if is_active else IVORY, rect, border_radius=12)
            if is_active:
                rounded(surf, GOLD, rect, 3, border_radius=12)

            pawn_center = (rect.x + 28, rect.centery)
            circle(surf, PAWNS[i], pawn_center, 12)

            raw = self.names[i]
            caret = "|" if (is_active and (pygame.time.get_ticks() // 500) % 2 == 0) else ""
            text = (raw + caret) if raw or is_active else f"Jucător {i + 1}"
            color = BG if (raw or is_active) else "#6B756F"
            label = self.app.font.render(text, True, color)
            surf.blit(label, label.get_rect(midleft=(rect.x + 52, rect.centery)))

        if self.error:
            err = self.app.font.render(self.error, True, "#E87A72")
            surf.blit(err, err.get_rect(center=(w // 2, self.start_button.rect.top - 24)))

        self.start_button.draw(surf, self.app.font)

class BoardGame:
    def __init__(self, app, names):
        self.app = app
        w, h = app.screen.get_size()

        margin = h * 0.015
        self.size = min(w, h) - 2 * margin
        self.left = margin
        self.top = (h - self.size) / 2
        self.corner = self.size * 0.13
        self.cell = (self.size - 2 * self.corner) / 9
        self.font = pygame.font.Font(None, int(h * 0.018))
        self.panel_font = pygame.font.Font(None, int(h * 0.035))
        self.selected = None

        self.tiles = build()
        self.game = GameState(self.tiles, [Player(n) for n in names])
        
        """
        #TEST PROPRIETATI BANI BANKRUPCY
        properties = [tile for tile in self.tiles if hasattr(tile, "price")]

        for i, tile in enumerate(properties):
            player = self.game.players[i % 2]
            player.add_property(tile)

        self.game.players[0].money = 0
        self.game.players[1].money = 0
        
        properties = [tile for tile in self.tiles if hasattr(tile, "price")]

        self.game.players[1].add_property(properties[-1])
        """
        self.game.players[0].jail_card = 1
        # 3. butoanele
        u = h / 900
        self.u = u
        gap, pad = int(10 * u), int(22 * u)
        x = int(self.left + self.size + 16 * u)
        width = int(min(w - x - margin, self.size * 0.6))
        self.panel = pygame.Rect(x, int(self.top), width, int(self.size))

        self.title_font = pygame.font.Font(None, int(40 * u))
        self.name_font = pygame.font.Font(None, int(24 * u))
        self.name_font.set_bold(True)
        self.money_font = pygame.font.Font(None, int(30 * u))
        self.money_font.set_bold(True)
        self.text_font = pygame.font.Font(None, int(22 * u))

        inner = self.panel.inflate(-2 * pad, -2 * pad)
        small_h, big_h = int(52 * u), int(60 * u)
        small_w = (inner.w - 2 * gap) // 3
        y_small = inner.bottom - small_h
        y_big = y_small - gap - big_h

        self.menu_button = Button(inner.right - int(90 * u), inner.y, int(90 * u), int(44 * u), "Meniu", self.go_menu, "outline")
        self.roll_button = Button(inner.x, y_big, inner.w, big_h, "Aruncă zarurile", self.roll)
        self.end_button = Button(inner.x, y_big, inner.w, big_h, "Termină tura",self.game.end_turn, "dark")
        self.buy_button = Button(inner.x, y_small, small_w, small_h, "Cumpără",self.game.buy_current, "outline")
        self.auction_button = Button(inner.x + small_w + gap, y_small, small_w, small_h, "Licitație", self.open_auction, "outline")        
        self.trade_button = Button(inner.x + 2 * (small_w + gap), y_small, small_w, small_h, "Schimb", self.open_trade, "outline")
        cw, ch = int(360 * u), int(520 * u)
        self.card = pygame.Rect(0, 0, cw, ch)
        self.card.center = (int(self.left + self.size / 2), int(self.top + self.size / 2))
        bw, bh = (cw - 3 * gap) // 2, int(48 * u)
        y2 = self.card.bottom - bh - gap
        y1 = y2 - bh - gap
        self.build_button = Button(self.card.x + gap, y1, bw, bh, "Construiește", self.build_house)
        self.sell_button = Button(self.card.x + 2 * gap + bw, y1, bw, bh, "Vinde", self.sell_house, "outline")
        self.mortgage_button = Button(self.card.x + gap, y2, cw - 2 * gap, bh, "",self.mortgage, "outline")
        self.pay_button = Button(inner.x, y_big, inner.w, big_h, "", self.game.pay_debt)
        self.pawn_at = [float(p.poz) for p in self.game.players]
        self.last_tick = pygame.time.get_ticks()
        self.card_button = Button(self.card.x + gap, self.card.bottom - int(62 * u),self.card.w - 2 * gap, int(52 * u), "OK", self.game.apply_card)

    def open_auction(self):
        self.game.start_auction()
        self.app.scene = AuctionScreen(self.app, self)
    def edge(self, n):
        if n == 0:
            return 0
        if n == 11:
            return self.size
        return self.corner + (n - 1) * self.cell
    def open_trade(self):
        self.app.scene = TradeScreen(self.app, self)
    def tile_rect(self, i):
        side = i // 10      
        k = i % 10          
        if side == 0:
            col, row = 10 - k, 10
        elif side == 1:
            col, row = 0, 10 - k
        elif side == 2:
            col, row = k, 0
        else:
            col, row = 10, k

        x1 = round(self.left + self.edge(col))
        x2 = round(self.left + self.edge(col + 1))
        y1 = round(self.top + self.edge(row))
        y2 = round(self.top + self.edge(row + 1))
        return pygame.Rect(x1, y1, x2 - x1, y2 - y1)

    def go_menu(self):
        self.app.scene = MainMenu(self.app)

    def visible_buttons(self):
        if self.is_moving():
            return [self.menu_button]
        if self.game.phase == "CARD":
            return [self.menu_button, self.card_button]
        g, phase = self.game, self.game.phase
        self.buy_button.enabled = phase == "BUY_DECISION"
        self.auction_button.enabled = phase == "BUY_DECISION"
        self.trade_button.enabled = phase in ("ROLL", "END_TURN")
        buttons = [self.menu_button, self.buy_button, self.auction_button, self.trade_button]
        if phase == "ROLL":
            buttons.append(self.roll_button)
        elif phase == "END_TURN":
            again = g.doubles and not g.current_player.in_jail
            self.end_button.text = "Dă din nou" if again else "Termină tura"
            buttons.append(self.end_button)
        elif phase == "DEBT":
            self.pay_button.text = f"Plătește datoria: {g.debt} lei"
            self.pay_button.enabled = g.current_player.can_afford(g.debt)
            self.pay_button.style = "gold" if self.pay_button.enabled else "outline"
            buttons.append(self.pay_button)

        tile = self.selected_property()
        if tile and tile.owner == g.current_player.name:
            if isinstance(tile, Property):
                self.build_button.enabled = g.can_build(tile)
                self.build_button.style = "gold" if self.build_button.enabled else "outline"
                self.sell_button.enabled = g.can_sell(tile)
                self.sell_button.style = "dark" if self.sell_button.enabled else "outline"
                buttons += [self.build_button, self.sell_button]
            if tile.mortgaged:
                self.mortgage_button.text = f"Răscumpără: {tile.mortgage_buy} lei"
                self.mortgage_button.enabled = g.can_unmortgage(tile)
            else:
                self.mortgage_button.text = f"Ipotechează: +{tile.mortgage} lei"
                self.mortgage_button.enabled = g.can_mortgage(tile)
            buttons.append(self.mortgage_button)
        if self.is_moving():
            return [self.menu_button]
        return buttons

    def draw_event_card(self, surf):
        if self.game.phase != "CARD" or self.is_moving():
            return
        chance = self.game.card_kind == "chance"
        rounded(surf, IVORY, self.card, border_radius=int(18 * self.u))
        rounded(surf, GOLD, self.card, 6, border_radius=int(18 * self.u))

        title = self.title_font.render("Chance" if chance else "Chest", True, BG)
        surf.blit(title, title.get_rect(center=(self.card.centerx, self.card.y + int(70 * self.u))))

        y = self.card.centery - int(40 * self.u)
        for line in self.wrap(self.game.card.description, self.card.w - 60, self.money_font):
            img = self.money_font.render(line, True, BG)
            surf.blit(img, img.get_rect(center=(self.card.centerx, y)))
            y += self.money_font.get_linesize()

    def draw_property_card(self, surf):
        tile = self.selected_property()
        if tile is None:
            return
        u = self.u
        rounded(surf, IVORY, self.card, border_radius=int(18 * u))
        head = pygame.Rect(self.card.x, self.card.y, self.card.w, int(70 * u))
        colour = getattr(tile, "colour", None)
        rounded(surf, COLOURS.get(colour, "#3C4846"), head,
                         border_top_left_radius=int(18 * u),
                         border_top_right_radius=int(18 * u))
        ink = BG if colour in ("yellow", "light_blue") else "white"
        name = self.name_font.render(tile.name, True, ink)
        surf.blit(name, name.get_rect(center=head.center))

        active = -1
        if isinstance(tile, Property):
            names = ["Chirie", "Set complet", "1 casă", "2 case", "3 case", "4 case", "Hotel"]
            rows = list(zip(names, tile.rent))
            rows.append(("Preț casă", tile.house_price))
            if tile.owner and not tile.mortgaged:
                active = tile.houses + 1 if tile.houses else int(self.game.has_set(tile))
        elif isinstance(tile.rent, list):
            rows = [(f"Gări: {n}", v) for n, v in enumerate(tile.rent, 1)]
        else:
            rows = [("O companie", "zaruri x 4"), ("Ambele", "zaruri x 10")]
        rows.append(("Ipotecă", tile.mortgage))
        rows.append(("Proprietar", tile.owner or "liber"))

        y = head.bottom + int(10 * u)
        for n, (label, value) in enumerate(rows):
            row = pygame.Rect(self.card.x + int(14 * u), y, self.card.w - int(28 * u), int(30 * u))
            if n == active:
                rounded(surf, "#FBE7AE", row, border_radius=6)
            left = self.text_font.render(label, True, BG)
            right = self.text_font.render(str(value), True, BG)
            surf.blit(left, left.get_rect(midleft=(row.x + 8, row.centery)))
            surf.blit(right, right.get_rect(midright=(row.right - 8, row.centery)))
            y += row.h
    def selected_property(self):
        if self.selected is None:
            return None
        tile = self.tiles[self.selected]
        return tile if hasattr(tile, "price") else None

    def mortgage(self):
        self.game.toggle_mortgage(self.selected_property())
    def draw_panel(self, surf):
        u = self.u
        rounded(surf, IVORY, self.panel, border_radius=int(20 * u))
        inner = self.panel.inflate(int(-44 * u), int(-44 * u))

        title = self.title_font.render(f"Rândul: {self.game.current_player.name}", True, BG)
        surf.blit(title, (inner.x, inner.y + int(8 * u)))

        y = inner.y + int(58 * u)
        for n, p in enumerate(self.game.players):
            card = pygame.Rect(inner.x, y, inner.w, int(62 * u))
            current = n == self.game.current_idx
            radius = int(14 * u)
            if current:
                rounded(surf, "#FFFDF7", card, border_radius=radius)
            rounded(surf, GOLD if current else "#D8CDB2", card, 2, border_radius=radius)

            # cerc cu inițiala
            center = (card.x + int(33 * u), card.centery)
            circle(surf, PAWNS[n], center, int(19 * u))
            letter = self.name_font.render(p.name[0].upper(), True, "white")
            surf.blit(letter, letter.get_rect(center=center))

            # numele și pătrățelele proprietăților
            left = card.x + int(64 * u)
            surf.blit(self.name_font.render(p.name, True, BG), (left, card.y + int(12 * u)))
            step = min(15 * u, (inner.w - 190 * u) / max(len(p.properties), 1))
            for i, tile in enumerate(p.properties):
                colour = COLOURS.get(getattr(tile, "colour", None), "#3C4846")
                rounded(surf, colour, (left + i * step, card.y + int(36 * u), int(12 * u), int(16 * u)),border_radius=3)

            money = self.money_font.render(f"{p.money} lei", True, BG)
            surf.blit(money, money.get_rect(midright=(card.right - int(14 * u), card.centery)))
            y += card.h + int(8 * u)

        # caseta cu mesaje
        box = pygame.Rect(inner.x, y + int(6 * u), inner.w, int(90 * u))
        rounded(surf, "#FFFDF7", box, border_radius=int(14 * u))
        messages = self.game.log[-2:] or ["Aruncă zarurile ca să începi."]
        line_y = box.y + int(14 * u)
        for message in messages:
            for line in self.wrap(message, box.w - int(32 * u), self.text_font):
                surf.blit(self.text_font.render(line, True, BG), (box.x + int(16 * u), line_y))
                line_y += self.text_font.get_linesize()

        for button in self.visible_buttons():
            button.draw(surf, self.name_font)

    def roll(self):
        self.game.step_turn_roll()
        self.selected = None

    def handle(self, event):
        for button in self.visible_buttons():
            button.handle(event)
        if event.type == pygame.MOUSEBUTTONDOWN:
            for i in range(40):
                if self.tile_rect(i).collidepoint(event.pos):
                    self.selected = i
        #TEST SANSA/CHEST
        if event.type == pygame.KEYDOWN and self.game.phase in ("ROLL", "END_TURN"):
            if event.key == pygame.K_c:
                self.game.draw_card("chance")
            elif event.key == pygame.K_h:
                self.game.draw_card("chest")

    


    def draw(self, surf):
        surf.fill("#12302E")
        for i, tile in enumerate(self.tiles):       # în loc de cele două rânduri
            rect = self.tile_rect(i)
            color = "#FBE7AE" if i == self.selected else "#F4EEDF"
            if getattr(tile, "mortgaged", False) and i != self.selected:
                color = "#BDB9AE"
            rounded(surf, color, rect)

            area = rect.copy()                      # locul pentru text
            if isinstance(tile, Property):          # doar ele au culoare
                t = int(self.cell * 0.2)            # grosimea benzii
                side = i // 10
                if side == 0:                       # jos: banda sus
                    band = (rect.x, rect.y, rect.w, t)
                    area.y += t
                    area.h -= t
                elif side == 1:                     # stânga: banda în dreapta
                    band = (rect.right - t, rect.y, t, rect.h)
                    area.w -= t
                elif side == 2:                     # sus: banda jos
                    band = (rect.x, rect.bottom - t, rect.w, t)
                    area.h -= t
                else:                               # dreapta: banda în stânga
                    band = (rect.x, rect.y, t, rect.h)
                    area.x += t
                    area.w -= t
                rounded(surf, COLOURS[tile.colour], band)
                strip = pygame.Rect(band)
                s = int(t * 0.7)
                for n in range(1 if tile.houses == 5 else tile.houses):
                    if side in (0, 2):
                        house = pygame.Rect(strip.x + 4 + n * (s + 3), strip.centery - s // 2, s, s)
                        if tile.houses == 5:
                            house.w = 2 * s          # hotel
                    else:
                        house = pygame.Rect(strip.centerx - s // 2, strip.y + 4 + n * (s + 3), s, s)
                        if tile.houses == 5:
                            house.h = 2 * s
                    color = "#E01B1B" if tile.houses == 5 else "#22C55E" 
                    rounded(surf, color, house)
                    rounded(surf, "white", house, 2)       
                    

            rounded(surf, "#8D9A8F", rect, 1)

            lines = self.wrap(tile.name, area.w - 6)
            if hasattr(tile, "price"):              # evenimentele nu au preț
                lines.append(f"{tile.price} lei")
            self.draw_lines(surf, lines, area)
        self.draw_pawns(surf)
        self.draw_property_card(surf)     
        self.draw_event_card(surf)
        self.draw_panel(surf)

    
    def is_moving(self):
        return any(not p.bankrupt and self.pawn_at[n] != p.poz for n, p in enumerate(self.game.players))

    def pawn_point(self, i, n, r):              # locul pionului n pe căsuța i
        rect = self.tile_rect(i)
        x = rect.x + 2 * r + (n % 3) * int(2.3 * r)
        y = rect.bottom - 2 * r - (n // 3) * int(2.3 * r)
        return x, y
    def draw_pawns(self, surf):
        now = pygame.time.get_ticks()
        step = min(now - self.last_tick, 50) / 1000 * 4     # 8 = căsuțe pe secundă
        self.last_tick = now
        r = int(self.cell * 0.11)
        was_moving = self.is_moving()

        for n, p in enumerate(self.game.players):
            if p.bankrupt:
                continue
            if (p.poz - self.pawn_at[n]) % 40 <= step:
                self.pawn_at[n] = float(p.poz)              # a ajuns
            else:
                self.pawn_at[n] = (self.pawn_at[n] + step) % 40

            a = int(self.pawn_at[n])                        # căsuța de unde pleacă
            f = self.pawn_at[n] - a                         # cât a parcurs (0..1)
            x1, y1 = self.pawn_point(a, n, r)
            x2, y2 = self.pawn_point((a + 1) % 40, n, r)
            x = x1 + (x2 - x1) * f
            y = y1 + (y2 - y1) * f - math.sin(math.pi * f) * r * 1.5   # săritură
            circle(surf, PAWNS[n], (x, y), r)
        if was_moving and not self.is_moving():     
            self.selected = self.game.current_player.poz


    def wrap(self, text, max_width, font=None):
        font = font or self.font
        lines = []
        for word in text.split():
            if lines and font.size(lines[-1] + " " + word)[0] <= max_width:
                lines[-1] += " " + word
            else:
                lines.append(word)
        return lines

    def draw_lines(self, surf, lines, area):
        height = self.font.get_linesize()
        y = area.centery - height * len(lines) / 2
        for line in lines:
            img = self.font.render(line, True, "#12302E")
            surf.blit(img, img.get_rect(midtop=(area.centerx, y)))
            y += height

    

    def build_house(self):
        self.game.build_house(self.selected_property())

    def sell_house(self):
        self.game.sell_house(self.selected_property())

    


class MainMenu:
    def __init__(self, app):
        self.app = app
        self.button = Button(96, 450, 380, 64, "Joc Nou", self.new_game)

    def new_game(self):
        self.app.scene = Setup(self.app)

    def handle(self, event):
        self.button.handle(event)

    def draw(self, surf):
        surf.fill(BG)
        title = self.app.big.render("MONOPOLY", True, IVORY)
        surf.blit(title, (96, 250))
        self.button.draw(surf, self.app.font)

class AuctionScreen:
    def __init__(self, app, board):
        self.app = app
        self.board = board                  # ne întoarcem la aceeași tablă
        self.game = board.game
        self.tile = self.game.board[self.game.current_player.poz]

        w, h = app.screen.get_size()
        self.u = min(w / 1440, h / 900)     # scara
        self.ox = (w - 1440 * self.u) / 2   # centrare
        self.oy = (h - 900 * self.u) / 2

        self.title_font = self.font(40)
        self.huge_font = self.font(104)
        self.big_font = self.font(26, True)
        self.normal = self.font(17)
        self.bold = self.font(18, True)

        self.back = Button(*self.r(1220, 36, 164, 44), "", self.go_back)
        self.bids = []
        for n, step in enumerate((10, 50, 100)):
            button = Button(*self.r(440 + n * 184, 696, 172, 76), "", lambda s=step: self.game.place_bid(s))
            self.bids.append((step, button))
        self.quit = Button(*self.r(440, 790, 540, 52), "", self.game.auction_pass)

    # ---------- ajutoare ----------
    def r(self, x, y, w, h):                 # dreptunghi din design -> ecran
        u = self.u
        return pygame.Rect(self.ox + x * u, self.oy + y * u, w * u, h * u)

    def font(self, size, bold=False):
        f = pygame.font.Font(None, int(size * self.u * 1.3))
        f.set_bold(bold)
        return f

    def text(self, surf, value, font, color, x, y, anchor="center"):
        img = font.render(value, True, color)
        point = (self.ox + x * self.u, self.oy + y * self.u)
        surf.blit(img, img.get_rect(**{anchor: point}))

    def box(self, surf, color, rect, radius, width=0):
        rounded(surf, color, rect, width, border_radius=int(radius * self.u))

    def go_back(self):
        self.app.scene = self.board

    # ---------- click-uri ----------
    def handle(self, event):
        if self.game.phase != "AUCTION":     # licitația s-a terminat
            self.back.handle(event)
            return
        player = self.game.players[self.game.auction_turn]
        for step, button in self.bids:
            button.enabled = player.can_afford(self.game.auction_bid + step)
            button.handle(event)
        self.quit.handle(event)

    # ---------- desen ----------
    def draw(self, surf):
        surf.fill(BG)
        running = self.game.phase == "AUCTION"
        self.text(surf, "Licitație", self.title_font, IVORY, 56, 58, "midleft")

        color = "#5C7F77" if running else IVORY
        self.box(surf, color, self.back.rect, 22, 2)
        self.text(surf, "Înapoi la tablă", self.bold, color, 1302, 58)

        self.draw_card(surf)
        self.draw_center(surf, running)
        self.draw_players(surf, running)

    def draw_card(self, surf):
        t = self.tile
        rows = [("Valoare", f"{t.price} lei")]
        if isinstance(t, Property):
            names = ["Chirie", "Set complet", "1 casă", "2 case", "3 case", "4 case", "Hotel"]
            rows += [(n, f"{v} lei") for n, v in zip(names, t.rent)]
        elif isinstance(t.rent, list):       # gară
            rows += [(f"Gări: {i}", f"{v} lei") for i, v in enumerate(t.rent, 1)]
        else:                                # companie
            rows += [("O companie", "zaruri x 4"), ("Ambele", "zaruri x 10")]

        height = max(340, 170 + len(rows) * 26)
        head = COLOURS.get(getattr(t, "colour", None), "#3C4846")
        rounded(surf, head, self.r(56, 104, 320, height),
                         border_radius=int(160 * self.u))
        body = self.r(56, 254, 320, height - 150)
        rounded(surf, "#FFFDF7", body,
                         border_bottom_left_radius=int(18 * self.u),
                         border_bottom_right_radius=int(18 * self.u))

        title_color = BG if getattr(t, "colour", "") in ("yellow", "light_blue") else "white"
        lines = self.board.wrap(t.name, int(260 * self.u), self.big_font)
        y = 236 - (len(lines) - 1) * 30
        for line in lines:
            self.text(surf, line, self.big_font, title_color, 216, y)
            y += 30

        y = 278
        for name, value in rows:
            self.text(surf, name, self.normal, BG, 82, y, "midleft")
            self.text(surf, value, self.bold, BG, 350, y, "midright")
            y += 26

    def draw_center(self, surf, running):
        g = self.game
        self.box(surf, IVORY, self.r(404, 104, 612, 760), 24)
        self.text(surf, "Oferta cea mai mare", self.bold, "#54635F", 710, 146)
        self.text(surf, f"{g.auction_bid} lei", self.huge_font, BG, 710, 225)
        leader = "Nicio ofertă încă"
        if g.auction_leader is not None:
            leader = f"de la {g.players[g.auction_leader].name}"
        self.text(surf, leader, self.bold, BG, 710, 305)

        if not running:
            self.box(surf, "#E3F1E8", self.r(440, 660, 540, 120), 18)
            y = 720
            for line in self.board.wrap(g.log[-1], int(500 * self.u), self.big_font):
                self.text(surf, line, self.big_font, BG, 710, y - 14)
                y += 30
            return

        player = g.players[g.auction_turn]
        self.text(surf, f"Licitează: {player.name}", self.big_font,PAWNS[g.auction_turn], 710, 662)

        for n, (step, button) in enumerate(self.bids):
            total = g.auction_bid + step
            ok = player.can_afford(total)
            hover = ok and button.rect.collidepoint(pygame.mouse.get_pos())
            fill = "#EFC66E" if hover else GOLD if ok else "#E6DCC3"
            self.box(surf, fill, button.rect, 18)
            x = 526 + n * 184
            self.text(surf, f"+{step}", self.big_font, BG, x, 722)
            self.text(surf, f"total {total} lei", self.normal, BG, x, 752)

        self.box(surf, "#9C2B24", self.quit.rect, 26, 2)
        self.text(surf, "Mă retrag", self.bold, "#9C2B24", 710, 816)

    def draw_players(self, surf, running):
        g = self.game
        for n, p in enumerate(g.players):
            y = 104 + n * 78
            rect = self.r(1044, y, 340, 68)
            self.box(surf, "#1C4A47", rect, 14)
            if running and n == g.auction_turn:
                self.box(surf, GOLD, rect, 14, 2)

            if n not in g.auction_players:
                status = "Retras"
            elif n == g.auction_leader:
                status = "Conduce"
            elif running and n == g.auction_turn:
                status = "Licitează acum"
            else:
                status = "În licitație"

            center = self.r(1080, y + 34, 0, 0).topleft
            circle(surf, PAWNS[n], center, int(20 * self.u))
            circle(surf, "white", center, int(20 * self.u), 2)
            self.text(surf, p.name[0].upper(), self.bold, "white", 1080, y + 34)
            self.text(surf, p.name, self.bold, IVORY, 1112, y + 24, "midleft")
            self.text(surf, status, self.normal, "#C5D6D0", 1112, y + 46, "midleft")
            self.text(surf, f"{p.money} lei", self.bold, IVORY, 1366, y + 34, "midright")

        y = 104 + len(g.players) * 78 + 24
        self.text(surf, "Istoric", self.big_font, IVORY, 1044, y, "midleft")
        start = max((i for i, m in enumerate(g.log) if m.startswith("Licitație pentru")),
                    default=0)
        for message in g.log[start:][::-1][:6]:
            y += 32
            for line in self.board.wrap(message, int(340 * self.u), self.normal)[:1]:
                self.text(surf, line, self.normal, "#C5D6D0", 1044, y, "midleft")

class TradeScreen(AuctionScreen):          # refolosește r, font, text, box, go_back
    def __init__(self, app, board):
        self.app, self.board, self.game = app, board, board.game
        w, h = app.screen.get_size()
        self.u = min(w / 1440, h / 900)
        self.ox = (w - 1440 * self.u) / 2
        self.oy = (h - 900 * self.u) / 2
        self.title_font = self.font(40)
        self.big_font = self.font(24, True)
        self.normal = self.font(15)
        self.bold = self.font(17, True)

        self.me = self.game.current_idx
        self.others = [i for i, p in enumerate(self.game.players)
                       if i != self.me and not p.bankrupt]
        self.buttons = []
        self.choose_partner(self.others[0])

    # ---------- acțiuni ----------
    def choose_partner(self, i):
        self.partner = i
        self.reset("Alege ce schimbi")

    def reset(self, message):
        self.selected = set()          # pozițiile căsuțelor alese
        self.cash = [0, 0]             # banii mei, banii partenerului
        self.stage = "edit"
        self.message = message

    def toggle(self, tile):
        if self.stage == "edit":
            self.selected ^= {tile.poz}     # adaugă sau scoate
            self.message = ""

    def change_cash(self, side, step):
        if self.stage == "edit":
            player = self.game.players[(self.me, self.partner)[side]]
            self.cash[side] = max(0, min(player.money, self.cash[side] + step))

    def chosen(self, idx):
        return [t for t in self.game.players[idx].properties if t.poz in self.selected]

    def send(self):
        if self.selected or any(self.cash):
            self.stage = "wait"
        else:
            self.message = "Oferta e goală"

    def accept(self):
        ok = self.game.execute_trade(self.me, self.partner,
                                     self.chosen(self.me), self.chosen(self.partner),
                                     self.cash[0], self.cash[1])
        self.reset("Schimb făcut!" if ok else "Schimb imposibil")

    def counter(self):
        self.stage = "edit"
        self.message = "Modificați oferta"

    # ---------- click și desen ----------
    def handle(self, event):
        for button in self.buttons:
            button.handle(event)

    def add(self, rect, action, label="", style="gold"):
        button = Button(*rect, label, action, style)
        self.buttons.append(button)
        return button

    def draw(self, surf):
        self.buttons = []                  # se refac la fiecare cadru
        surf.fill(BG)
        self.text(surf, "Trade", self.title_font, IVORY, 56, 60, "midleft")

        for n, i in enumerate(self.others):
            rect = self.r(400 + n * 130, 40, 120, 42)
            self.box(surf, PAWNS[i], rect, 21, 0 if i == self.partner else 2)
            self.text(surf, self.game.players[i].name, self.bold, "white",
                      460 + n * 130, 61)
            self.add(rect, lambda i=i: self.choose_partner(i))

        self.add(self.r(1220, 40, 164, 44), self.go_back, "Înapoi la tablă").draw(surf, self.bold)

        self.draw_side(surf, 0, self.me, 56)
        self.draw_side(surf, 1, self.partner, 870)
        self.draw_middle(surf)

    def draw_side(self, surf, side, idx, x):
        player = self.game.players[idx]
        self.box(surf, IVORY, self.r(x, 120, 514, 744), 18)
        rounded(surf, PAWNS[idx], self.r(x + 18, 120, 478, 8))
        verb = "oferă" if side == 0 else "dă"
        self.text(surf, f"{player.name} {verb}", self.big_font, BG, x + 22, 158, "midleft")
        self.text(surf, f"are {player.money} lei", self.bold, BG, x + 492, 158, "midright")

        for n, tile in enumerate(player.properties):
            col, row = n % 2, n // 2                # două coloane
            left, top = x + 18 + col * 243, 188 + row * 42
            rect = self.r(left, top, 235, 38)
            on = tile.poz in self.selected
            self.box(surf, "#E3F1E8" if on else "#FFFDF7", rect, 10)
            self.box(surf, "#24704A" if on else "#D8CDB2", rect, 10, 2)
            colour = COLOURS.get(getattr(tile, "colour", None), "#3C4846")
            rounded(surf, colour, self.r(left + 8, top + 7, 10, 24))

            name = tile.name
            while self.normal.size(name)[0] > 160 * self.u:   # taie numele lungi
                name = name[:-1]
            self.text(surf, name, self.normal, BG, left + 26, top + 19, "midleft")
            self.text(surf, str(tile.price), self.normal, BG, left + 226, top + 19, "midright")
            self.add(rect, lambda t=tile: self.toggle(t))

        self.text(surf, "Bani", self.bold, BG, x + 22, 826, "midleft")
        self.add(self.r(x + 250, 804, 44, 44), lambda: self.change_cash(side, -50),"-", "outline").draw(surf, self.big_font)
        self.text(surf, f"{self.cash[side]} lei", self.big_font, BG, x + 372, 826)
        self.add(self.r(x + 450, 804, 44, 44), lambda: self.change_cash(side, 50),"+", "outline").draw(surf, self.big_font)

    def draw_middle(self, surf):
        self.box(surf, IVORY, self.r(590, 120, 260, 744), 18)
        mine = sum(t.price for t in self.chosen(self.me)) + self.cash[0]
        theirs = sum(t.price for t in self.chosen(self.partner)) + self.cash[1]
        self.text(surf, "Valoare oferită", self.normal, BG, 720, 180)
        self.text(surf, f"{mine} lei", self.big_font, BG, 720, 212)
        self.text(surf, "Valoare cerută", self.normal, BG, 720, 270)
        self.text(surf, f"{theirs} lei", self.big_font, BG, 720, 302)
        self.text(surf, self.message, self.bold, BG, 720, 370)

        if self.stage == "edit":
            choices = [("Trimite oferta", self.send, "gold"),("Resetează", lambda: self.reset(""), "outline")]
        else:
            name = self.game.players[self.partner].name
            self.text(surf, f"{name}, ce alegi?", self.bold, BG, 720, 620)
            choices = [("Acceptă", self.accept, "gold"),("Contraofertă", self.counter, "outline"),("Refuză", lambda: self.reset("Ofertă refuzată"), "outline")]
        for n, (label, action, style) in enumerate(choices):
            self.add(self.r(610, 660 + n * 62, 220, 52), action, label, style).draw(surf, self.bold)
class App:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 32)
        self.big = pygame.font.Font(None, 120)
        self.scene = MainMenu(self)

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    self.scene.handle(event)
            self.scene.draw(self.screen)
            pygame.display.flip()
            self.clock.tick(60)
        pygame.quit()

App().run()