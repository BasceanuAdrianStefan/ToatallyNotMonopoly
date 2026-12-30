from functools import lru_cache

import pygame

SCALE = 4

@lru_cache(maxsize=512)                    # nu redesenează aceeași formă la fiecare cadru
def _shape(size, color, width, corners):
    big = pygame.Surface((size[0] * SCALE, size[1] * SCALE), pygame.SRCALPHA)
    big.fill((*color[:3], 0))              # transparent, fără margini închise
    radius, tl, tr, bl, br = [c * SCALE if c >= 0 else c for c in corners]
    pygame.draw.rect(big, color, big.get_rect(), width * SCALE, radius, tl, tr, bl, br)
    return pygame.transform.smoothscale(big, size)

def rounded(surf, color, rect, width=0, border_radius=0,
            border_top_left_radius=-1, border_top_right_radius=-1,
            border_bottom_left_radius=-1, border_bottom_right_radius=-1):
    rect = pygame.Rect(rect)
    corners = (border_radius, border_top_left_radius, border_top_right_radius, border_bottom_left_radius, border_bottom_right_radius)
    if max(corners) <= 0 or rect.w <= 0 or rect.h <= 0:
        pygame.draw.rect(surf, color, rect, width)       # colțuri drepte
        return
    surf.blit(_shape(rect.size, tuple(pygame.Color(color)), width, corners), rect)

def circle(surf, color, center, radius, width=0):
    r = int(radius)
    rect = pygame.Rect(0, 0, 2 * r, 2 * r)
    rect.center = (round(center[0]), round(center[1]))
    rounded(surf, color, rect, width, border_radius=r)