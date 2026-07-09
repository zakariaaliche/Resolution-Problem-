import pygame
import sys
import time

# Knight Tour Logic -----------------------------------

moves = [
    (2, 1), (2, -1), (-2, 1), (-2, -1),
    (1, 2), (1, -2), (-1, 2), (-1, -2)
]

def inside_board(x, y):
    return 0 <= x < 8 and 0 <= y < 8

def successor_fct(x, y, visited):
    succ = []
    for dx, dy in moves:
        nx, ny = x + dx, y + dy
        if inside_board(nx, ny) and (nx, ny) not in visited:
            succ.append((nx, ny))
    return succ

def MRV(successors, visited):
    return sorted(successors, key=lambda pos:
                  len(successor_fct(pos[0], pos[1], visited | {pos}))
                  )

def LCV(successors, visited):
    def cost(pos):
        x, y = pos
        future = successor_fct(x, y, visited | {pos})
        return sum(len(successor_fct(a, b, visited | {pos, (a, b)})) for a, b in future)
    return sorted(successors, key=cost)

def backtracking(assignment):
    if len(assignment) == 64:
        return assignment

    x, y = assignment[-1]
    visited = set(assignment)

    successors = successor_fct(x, y, visited)
    successors = MRV(successors, visited)
    successors = LCV(successors, visited)

    for nx, ny in successors:
        assignment.append((nx, ny))
        sol = backtracking(assignment)
        if sol is not None:
            return sol
        assignment.pop()
    return None


# Pygame UI -----------------------------------

pygame.init()

BOARD_SIZE = 640
MARGIN = 40
WINDOW_H = BOARD_SIZE + MARGIN * 2 + 40  # extra for title
WINDOW_W = BOARD_SIZE + MARGIN * 2

screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
pygame.display.set_caption("Knight's Tour — Styled")

# Colors
BG = (0, 51, 0)           # Very dark green
LIGHT = (220, 255, 220)   # White-green
DARK = (0, 100, 0)        # Dark green
TEXT = (255, 255, 255)    # White text

font = pygame.font.SysFont("Arial", 20, bold=False)
title_font = pygame.font.SysFont("Arial", 40, bold=True)

# Knight image
knight_img = pygame.image.load("knight.png")
knight_img = pygame.transform.scale(knight_img, (40, 40))


def draw_frame():
    screen.fill(BG)

def draw_board():
    for row in range(8):
        for col in range(8):
            color = LIGHT if (row + col) % 2 == 0 else DARK
            pygame.draw.rect(
                screen,
                color,
                (
                    MARGIN + col * 80,
                    MARGIN + row * 80 + 40,  # shift down for title
                    80,
                    80
                )
            )

def draw_numbers():
    for i in range(8):
        num = font.render(str(i+1), True, TEXT)
        x = MARGIN + i * 80 + 40
        screen.blit(num, (x - num.get_width()//2, MARGIN + 15))     # top numbers
        screen.blit(num, (x - num.get_width()//2, MARGIN + 8*80 + 45))  # bottom numbers
    for i in range(8):
        num = font.render(str(i+1), True, TEXT)
        y = MARGIN + i * 80 + 40 + 40  # shift down for title
        screen.blit(num, (MARGIN - 25, y - num.get_height()//2))    # left
        screen.blit(num, (MARGIN + 8*80 + 5, y - num.get_height()//2))  # right

def draw_title():
    title = title_font.render("Knight's Tour", True, TEXT)
    screen.blit(title, ((WINDOW_W - title.get_width()) // 2, 5))  # top center

def draw_knight_at(pos):
    r, c = pos
    screen.blit(knight_img, (
        MARGIN + c * 80 + 20,
        MARGIN + r * 80 + 20 + 40  # shift down for title
    ))

def draw_path(path):
    for i in range(1, len(path)):
        r1, c1 = path[i-1]
        r2, c2 = path[i]
        pygame.draw.line(
            screen,
            (255, 0, 0),
            (MARGIN + c1*80 + 40, MARGIN + r1*80 + 40 + 40),
            (MARGIN + c2*80 + 40, MARGIN + r2*80 + 40 + 40),
            3
        )

def draw_numbers_on_squares(path):
    for idx, (r, c) in enumerate(path):
        num = font.render(str(idx+1), True, (0, 0, 0))
        screen.blit(num, (
            MARGIN + c*80 + 5,
            MARGIN + r*80 + 5 + 40
        ))


def main():
    assignment = [(0, 0)]
    print("Solving...")
    sol = backtracking(assignment)

    if sol is None:
        print("No solution.")
        sys.exit()

    print("Solution found!")

    for i in range(len(sol)):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        draw_frame()
        draw_title()
        draw_board()
        draw_numbers()
        draw_path(sol[:i+1])
        draw_numbers_on_squares(sol[:i+1])
        draw_knight_at(sol[i])

        pygame.display.flip()
        time.sleep(0.15)

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()


if __name__ == "__main__":
    main()
