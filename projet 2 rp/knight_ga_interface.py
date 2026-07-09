import pygame
import random
from knight_ga_logic import Population, BOARD_SIZE, NUM_SQUARES

# ----------------- Pygame setup -----------------
CELL_SIZE = 60
MARGIN = 50
SCREEN_SIZE = BOARD_SIZE * CELL_SIZE + 2 * MARGIN
FPS = 5  # vitesse de l'animation

BLACK = (0, 0, 0)
GREEN = (0, 128, 0)
WHITE = (255, 255, 255)
LIGHT_GREEN = (144, 238, 144)

pygame.init()
screen = pygame.display.set_mode((SCREEN_SIZE, SCREEN_SIZE))
pygame.display.set_caption("Knight's Tour GA Visualization")
font = pygame.font.SysFont('Arial', 20)
clock = pygame.time.Clock()

# Charger l'image du cheval
knight_img = pygame.image.load("knight.png")
knight_img = pygame.transform.scale(knight_img, (CELL_SIZE - 10, CELL_SIZE - 10))


def draw_title():
    title_font = pygame.font.SysFont('Arial', 36, bold=True)
    title_surface = title_font.render("Solving the Knight", True, WHITE)
    title_rect = title_surface.get_rect(center=(SCREEN_SIZE // 2, MARGIN // 2))
    screen.blit(title_surface, title_rect)


def draw_info(generation, fitness):
    info_surface = font.render(f"Generation: {generation}   Best fitness: {fitness}", True, WHITE)
    screen.blit(info_surface, (SCREEN_SIZE // 2 - info_surface.get_width() // 2, SCREEN_SIZE - MARGIN // 2))


def draw_board(path=[], generation=0, fitness=0):
    screen.fill(BLACK)
    # dessiner l'échiquier
    for y in range(BOARD_SIZE):
        for x in range(BOARD_SIZE):
            rect = pygame.Rect(MARGIN + x * CELL_SIZE,
                               MARGIN + y * CELL_SIZE,
                               CELL_SIZE, CELL_SIZE)
            color = GREEN if (x + y) % 2 == 0 else BLACK
            pygame.draw.rect(screen, color, rect)

    # dessiner les cases visitées
    for idx, (x, y) in enumerate(path):
        rect = pygame.Rect(MARGIN + x * CELL_SIZE,
                           MARGIN + y * CELL_SIZE,
                           CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, LIGHT_GREEN, rect)
        text = font.render(str(idx + 1), True, BLACK)
        screen.blit(text, (MARGIN + x * CELL_SIZE + 5, MARGIN + y * CELL_SIZE + 5))

    # dessiner le cheval sur la dernière position
    if path:
        x, y = path[-1]
        screen.blit(knight_img, (MARGIN + x * CELL_SIZE + 5, MARGIN + y * CELL_SIZE + 5))

    # dessiner le titre et info
    draw_title()
    draw_info(generation, fitness)

    pygame.display.flip()


def animate_knight_path(path, generation, fitness):
    for i in range(1, len(path) + 1):
        draw_board(path[:i], generation, fitness)
        clock.tick(FPS)
        pygame.time.delay(150)


def run_ga_visual():
    population_size = 50
    crossover_probability = 1.0
    mutation_probability = 0.001
    max_generations = 5000

    population = Population(population_size)
    population.check_population()
    best_fit, best_knight = population.evaluate()
    generation = 1

    running = True
    found = False

    while running and generation <= max_generations:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        population.create_new_generation(crossover_probability, mutation_probability)
        population.check_population()
        best_fit, best_knight = population.evaluate()
        generation = population.generation

        print(f"Generation {generation} - Best fitness: {best_fit}")

        # animation étape par étape
        animate_knight_path(best_knight.path[:best_fit], generation, best_fit)

        if best_fit >= NUM_SQUARES:
            found = True
            break

    if found:
        print("Found full knight's tour!")
    else:
        print("Reached max generations without full tour.")

    # attendre que l'utilisateur ferme la fenêtre
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        animate_knight_path(best_knight.path[:best_fit], generation, best_fit)
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    run_ga_visual()
