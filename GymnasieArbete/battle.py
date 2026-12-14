
from dataclasses import dataclass
import pygame as pg


@dataclass(frozen=True)
class Creature:
    name: str
    hp: int
    attack: int
    move: str
    skin: tuple
    pattern: tuple


CREATURES = (
    Creature("Mossknytt", 22, 4, "Rotstöt",
             ("#527653", "#98bf71", "#d7e69a"), (
        "      ab    ab  ", "     abba  abb  ", "      abbaabb   ",
        "    aaabbbbaaa  ", "   abbbbbbbbbba ", "  abccbbbbccbbba",
        "  abbdbbbbdbbbba", "  abbbbbbbbbbbba", "   abbccccccbba ",
        "    abbbbbbbaa  ", "    aaba  abaa  ")),

    Creature("Glödsvans", 18, 5, "Glödskutt",
             ("#9a503c", "#e68b50", "#fbd686"), (
        "   aa    aa     ", "   abaaaaaba    ", "   abbbbbbba   c",
        "  abbdbbdbbba  cb", "  abbcbbccbba cba", "   abccccbaa abba",
        "    abbbbbbaabba", "   abbbccbbbbaa ", "   abbbccbbba   ",
        "    abba abba   ")),

    Creature("Daggvinge", 20, 4, "Vindpust",
             ("#41677b", "#7eb1b2", "#c2e8cf"), (
        "    c     c     ", "     a   a      ", " aa   aaa   aa  ",
        "accbaabbbaabcca ", "abbccadbdaaccbba", " abbcabbbacbbba ",
        "  aaabcccbaaaa  ", "   abacccaba    ", "  abbaab aabba  ",
        "   aa  a   aa   "))
)


def creature_image(species):
    pixels = pg.Surface(
        (max(map(len, species.pattern)), len(species.pattern)),
        pg.SRCALPHA
    )

    palette = dict(zip("abcd", (*species.skin, "#222c32")))

    for y, line in enumerate(species.pattern):
        for x, char in enumerate(line):
            if char in palette:
                pixels.set_at((x, y), palette[char])

    return pg.transform.scale_by(pixels, 4)


@dataclass
class Move:
    name: str
    power: int
    accuracy: int
    max_pp: int
    heal: int = 0
    pp: int = 0

    def __post_init__(self):
        self.pp = self.max_pp


class Battle:
    max_hp = 30

    def __init__(self, species, rng):
        self.species = species
        self.rng = rng

        self.hp = self.max_hp
        self.enemy_hp = species.hp

        self.turn = 1
        self.result = None
        self.message = f"En vild {species.name} dök upp!"

        self.moves = [
            Move("Snabbslag", 7, 100, 25),
            Move("Rotknuff", 11, 95, 15),
            Move("Kraftstöt", 15, 80, 8),
            Move("Återhämtning", 0, 100, 5, heal=10)
        ]

        self.button_rects = []
        self.fly_rect = pg.Rect(0, 0, 0, 0)

    @property
    def heavy(self):
        return self.turn % 3 == 2

    @property
    def next_attack(self):
        return self.species.move if self.heavy else "Snabbattack"

    @property
    def next_damage(self):
        return self.species.attack + (5 if self.heavy else 0)

    def act(self, action):
        if self.result:
            return

        if action == "fly":
            self.result = "Du lyckades fly!"
            return

        if isinstance(action, str):
            if action.isdigit():
                action = int(action) - 1
            else:
                return

        if not isinstance(action, int) or not 0 <= action < 4:
            return

        move = self.moves[action]

        if move.pp <= 0:
            self.message = f"{move.name} har inga PP kvar!"
            return

        move.pp -= 1

        if move.heal > 0:
            healed = min(move.heal, self.max_hp - self.hp)
            self.hp += healed
            self.message = f"Mange återhämtade {healed} HP!"

        else:
            if self.rng.randint(1, 100) > move.accuracy:
                self.message = f"{move.name} missade!"
            else:
                damage = max(1, move.power + self.rng.randint(-2, 2))
                self.enemy_hp = max(0, self.enemy_hp - damage)

                self.message = (
                    f"Mange använde {move.name}! "
                    f"{self.species.name} tog {damage} skada!"
                )

                if self.enemy_hp <= 0:
                    self.result = f"Du vann! {self.species.name} besegrades!"
                    return

        damage = self.next_damage
        self.hp = max(0, self.hp - damage)

        self.message += f" Fienden attackerade och gjorde {damage} skada!"

        self.turn += 1

        if self.hp <= 0:
            self.result = "Mange blev besegrad! Tillbaka till start!"



def draw_battle(view, battle, player_sprite, enemy_sprite, font):
    w, h = view.get_size()

    panel = pg.Rect(0, 0, min(520, w - 20), min(430, h - 20))
    panel.center = (w // 2, h // 2)

    pg.draw.rect(view, "#203b37", panel, border_radius=8)
    pg.draw.rect(view, "#b2bf91", panel, 3, border_radius=8)

    x = panel.left + 18
    y = panel.top + 14

    def label(text, pos, color="#f3efce", size=20):
        f = pg.font.Font(None, size)
        view.blit(f.render(str(text), False, color), pos)

    label("VILDMÖTE!", (x, y), "#afd89a", 28)

    arena = pg.Rect(x, y + 35, panel.width - 36, 100)
    pg.draw.rect(view, "#8ba977", arena, border_radius=5)

    for fraction, sprite in [
        (0.23, player_sprite),
        (0.76, enemy_sprite)
    ]:
        feet = (
            arena.left + round(arena.width * fraction),
            arena.bottom - 8
        )

        pg.draw.ellipse(
            view, "#688961",
            (feet[0] - 30, feet[1] - 5, 60, 10)
        )

        view.blit(sprite, sprite.get_rect(midbottom=feet))

    label(f"Mange  {battle.hp}/{battle.max_hp} HP", (x, y + 143))

    label(
        f"{battle.species.name}  "
        f"{battle.enemy_hp}/{battle.species.hp} HP",
        (x + panel.width // 2, y + 143)
    )

    bar_width = (panel.width - 55) // 2

    def health_bar(bx, by, current, maximum):
        pg.draw.rect(view, "#445954", (bx, by, bar_width, 10))
        ratio = max(0, min(1, current / maximum))
        pg.draw.rect(
            view, "#e4bf67",
            (bx, by, int(bar_width * ratio), 10)
        )

    health_bar(x, y + 166, battle.hp, battle.max_hp)
    health_bar(
        x + panel.width // 2, y + 166,
        battle.enemy_hp, battle.species.hp
    )

    label(
        battle.result or battle.message,
        (x, y + 188),
        "#ffffff",
        18
    )

    battle.button_rects = []

    if battle.result:
        label("ENTER - Fortsätt", (x, y + 235), "#afd89a", 25)
        battle.fly_rect = pg.Rect(0, 0, 0, 0)
        return

    label(
        f"Fiendens nästa attack: {battle.next_attack}",
        (x, y + 215),
        "#edce86"
    )

    label(
        f"Förväntad skada: {battle.next_damage}",
        (x, y + 237),
        "#edce86"
    )

    # Egen ruta för attacker
    attack_panel = pg.Rect(
        x, y + 265, 300, 105
    )

    pg.draw.rect(view, "#172e2b", attack_panel, border_radius=6)
    pg.draw.rect(view, "#b2bf91", attack_panel, 2, border_radius=6)

    label("ATTACKER", (attack_panel.x + 10, attack_panel.y + 5),
          "#afd89a", 20)

    for i, move in enumerate(battle.moves):
        column = i % 2
        row = i // 2

        bx = attack_panel.x + 8 + column * 145
        by = attack_panel.y + 32 + row * 32

        rect = pg.Rect(bx, by, 137, 27)
        battle.button_rects.append(rect)

        color = "#496c52" if move.pp > 0 else "#454545"

        pg.draw.rect(view, color, rect, border_radius=4)
        pg.draw.rect(view, "#b2bf91", rect, 1, border_radius=4)

        label(
            f"{i + 1}. {move.name}",
            (bx + 5, by + 4),
            "#ffffff" if move.pp > 0 else "#aaaaaa",
            16
        )

    # Separat Fly-knapp till höger
    battle.fly_rect = pg.Rect(
        attack_panel.right + 15,
        attack_panel.y + 32,
        95,
        59
    )

    pg.draw.rect(view, "#704b43", battle.fly_rect, border_radius=6)
    pg.draw.rect(view, "#d5a18e", battle.fly_rect, 2, border_radius=6)

    label(
        "FLY",
        (battle.fly_rect.centerx - 17, battle.fly_rect.centery - 10),
        "#ffffff",
        24
    )


    def label(text, pos, color="#f3efce", size=20):
        f = pg.font.Font(None, size)
        view.blit(f.render(str(text), False, color), pos)

    label("VILDMÖTE!", (x, y), "#afd89a", 28)

    arena = pg.Rect(x, y + 35, panel.width - 36, 105)
    pg.draw.rect(view, "#8ba977", arena, border_radius=5)

    for fraction, sprite in [
        (0.23, player_sprite),
        (0.76, enemy_sprite)
    ]:
        feet = (
            arena.left + round(arena.width * fraction),
            arena.bottom - 8
        )

        pg.draw.ellipse(
            view, "#688961",
            (feet[0] - 30, feet[1] - 5, 60, 10)
        )

        view.blit(sprite, sprite.get_rect(midbottom=feet))

    label(f"Mange  {battle.hp}/{battle.max_hp} HP", (x, y + 150))

    label(
        f"{battle.species.name}  "
        f"{battle.enemy_hp}/{battle.species.hp} HP",
        (x + panel.width // 2, y + 150)
    )

    bar_width = (panel.width - 55) // 2

    def health_bar(bx, by, current, maximum):
        pg.draw.rect(view, "#445954", (bx, by, bar_width, 10))
        ratio = max(0, min(1, current / maximum))
        pg.draw.rect(
            view, "#e4bf67",
            (bx, by, int(bar_width * ratio), 10)
        )

    health_bar(x, y + 174, battle.hp, battle.max_hp)
    health_bar(
        x + panel.width // 2, y + 174,
        battle.enemy_hp, battle.species.hp
    )

    label(
        battle.result or battle.message,
        (x, y + 198),
        "#ffffff",
        18
    )

    battle.button_rects = []

    if battle.result:
        label("ENTER - Fortsätt", (x, y + 245), "#afd89a", 25)
        battle.fly_rect = pg.Rect(0, 0, 0, 0)
        return

    label(
        f"Fiendens nästa attack: {battle.next_attack}",
        (x, y + 228),
        "#edce86"
    )

    label(
        f"Förväntad skada: {battle.next_damage}",
        (x, y + 249),
        "#edce86"
    )

    button_y = y + 275
    column_width = (panel.width - 50) // 2

    for i, move in enumerate(battle.moves):
        column = i % 2
        row = i // 2

        bx = x + column * column_width
        by = button_y + row * 39

        rect = pg.Rect(bx, by, column_width - 8, 32)
        battle.button_rects.append(rect)

        color = "#496c52" if move.pp > 0 else "#454545"

        pg.draw.rect(view, color, rect, border_radius=5)
        pg.draw.rect(view, "#b2bf91", rect, 1, border_radius=5)

        label(
            f"{i + 1}. {move.name}",
            (bx + 7, by + 3),
            "#ffffff" if move.pp > 0 else "#aaaaaa",
            19
        )

        label(
            f"{move.pp}/{move.max_pp}",
            (bx + column_width - 48, by + 7),
            "#e5eedb",
            16
        )

    battle.fly_rect = pg.Rect(x, panel.bottom - 27, 100, 23)

    pg.draw.rect(view, "#704b43", battle.fly_rect, border_radius=4)
    label("FLY", (battle.fly_rect.x + 32, battle.fly_rect.y + 2),
          "#ffffff", 18)
