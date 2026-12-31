"""Satan, tegnet rektangel for rektangel akkurat som i 2019."""
import pygame

BLACK, WHITE = (0, 0, 0), (255, 255, 255)


def draw_satan(win, e):
    r = pygame.draw.rect
    r(win, (225, 0, 225), (e.x , e.y, 200, 200))
    r(win, (255, 0, 255), (e.x + 50, e.y + 50, 100, 100))
    r(win, (255, 0, 255), (e.x + 30, e.y + 60, 20, 20))
    r(win, (255, 0, 255), (e.x + 150, e.y + 60, 20, 20))
    r(win, WHITE, (e.x + 65, e.y + 65, 20, 30))
    r(win, WHITE, (e.x + 115, e.y + 65, 20, 30))
    r(win, BLACK, (e.x + 70, e.y + 75, 10, 10))
    r(win, BLACK, (e.x + 120, e.y + 75, 10, 10))
    r(win, BLACK, (e.x + 48, e.y + 48, 104, 104), 2)
    r(win, BLACK, (e.x + 29, e.y + 60, 20, 20), 2)
    r(win, BLACK, (e.x + 151, e.y + 60, 20, 20), 2)
    r(win, BLACK, (e.x + 65, e.y + 65, 20, 30), 2)
    r(win, BLACK, (e.x + 115, e.y + 65, 20, 30), 2)
    r(win, BLACK, (e.x + 84, e.y + 100, 32, 32), 2)
    r(win, BLACK, (e.x + 90, e.y + 109, 7, 15))
    r(win, BLACK, (e.x + 103, e.y + 109, 7, 15))
    r(win, BLACK, (e.x + 83, e.y + 137, 36, 5))
    if e.health3 > 0:
        if e.walk % 2 == 0:
            if e.feet != 20:
                e.feet += 1
            elif e.feet == 20:
                e.feet = 0
    if e.feet < 11:
        r(win, (100, 0, 100), (e.x + 20, e.y + 200 + e.feet, 50, 28))
        r(win, (100, 0, 100), (e.x + 130, e.y + 210 - e.feet, 50, 28))
        r(win, (255, 0, 255), (e.x + 10, e.y + 200 + e.feet, 50, 30))
        r(win, (255, 0, 255), (e.x + 140, e.y + 210 - e.feet, 50, 30))
    elif e.feet > 10:
        r(win, (100, 0, 100), (e.x + 20, e.y + 220 - e.feet, 50, 28))
        r(win, (100, 0, 100), (e.x + 130, e.y + 190 + e.feet, 50, 28))
        r(win, (255, 0, 255), (e.x + 10, e.y + 220 - e.feet, 50, 30))
        r(win, (255, 0, 255), (e.x + 140, e.y + 190 + e.feet, 50, 30))
    if e.health1 < 8:
        if e.health1 < 1:
            r(win, (100, 0, 0), (e.x + 20, e.y + 160, 80, 37))
            r(win, BLACK, (e.x + 114, e.y + 137, 5, 12))
            r(win, BLACK, (e.x + 111, e.y + 137, 8, 8))
            r(win, BLACK, (e.x + 83, e.y + 137, 5, 12))
            r(win, BLACK, (e.x + 83, e.y + 137, 8, 8))
            r(win, (0, 0, 200), (e.x + 75, e.y + 100, 5, 10))
            r(win, (0, 0, 200), (e.x + 75, e.y + 115, 5, 10))
            r(win, (0, 0, 200), (e.x + 75, e.y + 130, 5, 10))
        r(win, (100, 0, 0), (e.x, e.y + 100, 10, 10))
        if e.health1 < 7:
            r(win, (255, 0, 0), (e.x + 3, e.y + 20, 5, 15))
            if e.health1 < 6:
                r(win, (255, 0, 0), (e.x + 15, e.y + 60, 10, 30))
                if e.health1 < 5:
                    r(win, (220, 0, 0), (e.x + 5, e.y + 115, 40, 50))
                    if e.health1 < 4:
                        r(win, (170, 0, 0), (e.x, e.y + 175, 70, 20))
                        if e.health1 < 3:
                            r(win, (70, 0, 0), (e.x + 40, e.y + 80, 5, 30))
                            if e.health1 < 2:
                                r(win, (100, 0, 0), (e.x + 10, e.y + 120, 30, 40))
    if e.health2 < 8:
        r(win, (100, 0, 0),(e.x + e.w - 20, e.y + 120, 20, 10))
        if e.health2 < 7:
            r(win, (240, 0, 0),(e.x + e.w - 45, e.y + 100, 10, 10))
            if e.health2 < 6:
                r(win, (70, 0, 0),(e.x + e.w - 30, e.y + 60, 30, 18))
                if e.health2 < 5:
                    r(win, (250, 0, 0),(e.x + e.w - 100, e.y + 155, 95, 40))
                    if e.health2 < 4:
                        r(win, (167, 0, 0),(e.x + e.w - 20,e.y + 137, 15, 17))
                        if e.health2 < 3:
                            r(win, (200, 0, 0),(e.x + e.w - 35, e.y + 115, 10, 5))
                            if e.health2 < 2:
                                r(win, (100, 0, 0),(e.x + e.w - 90, e.y + 160, 65, 30))
                                if e.health2 < 1:
                                    r(win, (40, 0, 0),(e.x + e.w - 80, e.y + 165, 45, 20))
                                    r(win, (0, 0, 200), (e.x + 120, e.y + 100, 5, 10))
                                    r(win, (0, 0, 200), (e.x + 120, e.y + 115, 5, 10))
                                    r(win, (0, 0, 200), (e.x + 120, e.y + 130, 5, 10))
    if (e.health1 > 0 or e.health2 > 0) and not e.bare:
        r(win, (100, 100, 100), (e.x, e.y, 200, 25))
        r(win, (140, 140, 140), (e.x + 93, e.y - 10, 16, 10))
        r(win, (70, 70, 70), (e.x, e.y - 5, 5, 5))
        r(win, (70, 70, 70), (e.x + 30, e.y - 5, 5, 5))
        r(win, (70, 70, 70), (e.x + 60, e.y - 5, 5, 5))
        r(win, (70, 70, 70), (e.x + 195, e.y - 5, 5, 5))
        r(win, (70, 70, 70), (e.x + 165, e.y - 5, 5, 5))
        r(win, (70, 70, 70), (e.x + 135, e.y - 5, 5, 5))
        r(win, (70, 70, 70), (e.x - 5, e.y + 10, 5, 5))
        r(win, (70, 70, 70), (e.x + 200, e.y + 10, 5, 5))
        if e.health1 > 0 and e.health2 > 0:
            r(win, (85, 85, 85), (e.x + 15, e.y - 10, 5, 10))
            r(win, (85, 85, 85), (e.x + 45, e.y - 10, 5, 10))
            r(win, (85, 85, 85), (e.x + 75, e.y - 10, 5, 10))
            r(win, (85, 85, 85), (e.x + 180, e.y - 10, 5, 10))
            r(win, (85, 85, 85), (e.x + 150, e.y - 10, 5, 10))
            r(win, (85, 85, 85), (e.x + 120, e.y - 10, 5, 10))
            r(win, (140, 140, 140), (e.x + 97, e.y - 20, 8, 10))
            r(win, (140, 140, 140), (e.x + 100, e.y - 30, 2, 10))
    if e.health3 < 8:
        r(win, (240, 0, 0),(e.x + 80, e.y, 20, 30))
        if e.health3 < 7:
            r(win, (140, 0, 0),(e.x + 83, e.y + 3, 14, 24))
            if e.health3 < 6:
                r(win, (200, 0, 0),(e.x, e.y, 40, 50))
                if e.health3 < 5:
                    r(win, (120, 0, 0),(e.x + 150, e.y + 20, 15, 10))
                    if e.health3 < 4:
                        r(win, (180, 0, 0),(e.x + 60, e.y + 35, 30, 10))
                        if e.health3 < 3:
                            r(win, (150, 0, 0),(e.x + 85, e.y + 55, 6, 10))
                            r(win, (150, 0, 0),(e.x + 100, e.y, 80, 40))
                            if e.health3 < 2:
                                r(win, (200, 0, 0),(e.x + 55, e.y + 100, 20, 40))
