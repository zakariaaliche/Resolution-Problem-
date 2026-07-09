import pygame
import random
from typing import List, Tuple
import time

# ----------------- GA Logic -----------------
BOARD_SIZE = 8
NUM_SQUARES = BOARD_SIZE * BOARD_SIZE
CHROMOSOME_LENGTH = NUM_SQUARES - 1

DIRECTION_DELTAS = {
    1: (1, 2), 2: (2, 1), 3: (2, -1), 4: (1, -2),
    5: (-1, -2), 6: (-2, -1), 7: (-2, 1), 8: (-1, 2)
}


class Chromosome:
    def __init__(self, genes: List[int] = None):
        if genes is None:
            self.genes = [random.randint(1, 8) for _ in range(CHROMOSOME_LENGTH)]
        else:
            self.genes = genes.copy()

    def crossover(self, partner: "Chromosome") -> Tuple["Chromosome", "Chromosome"]:
        point = random.randint(1, CHROMOSOME_LENGTH - 1)
        g1 = self.genes[:point] + partner.genes[point:]
        g2 = partner.genes[:point] + self.genes[point:]
        return Chromosome(g1), Chromosome(g2)

    def mutate(self, mutation_probability: float):
        for i in range(len(self.genes)):
            if random.random() <= mutation_probability:
                self.genes[i] = random.randint(1, 8)

    def copy(self) -> "Chromosome":
        return Chromosome(self.genes)


class Knight:
    def __init__(self, chromosome: Chromosome = None):
        self.chromosome = chromosome.copy() if chromosome else Chromosome()
        self.position = (0, 0)
        self.path: List[Tuple[int, int]] = [self.position]
        self.fitness = 0

    @staticmethod
    def in_bounds(pos: Tuple[int, int]) -> bool:
        x, y = pos
        return 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE

    def move_forward(self, direction: int):
        dx, dy = DIRECTION_DELTAS[direction]
        x, y = self.position
        new = (x + dx, y + dy)
        self.position = new
        self.path.append(new)

    def check_moves(self):
        self.position = (0, 0)
        self.path = [self.position]
        cycle_forward = random.choice([True, False])

        for i in range(len(self.chromosome.genes)):
            original_move = self.chromosome.genes[i] # wetry to apply the original move 
            found_valid = False
            dx, dy = DIRECTION_DELTAS[original_move]
            potential = (self.position[0] + dx, self.position[1] + dy)
            if self.in_bounds(potential) and potential not in self.path:
                self.move_forward(original_move)
                continue
                # hna rah nsayo alternative moves 
            order = []
            if cycle_forward:
                for k in range(1, 8):
                    cand = ((original_move - 1 + k) % 8) + 1
                    order.append(cand)
            else:
                for k in range(1, 8):
                    cand = ((original_move - 1 - k) % 8) + 1
                    order.append(cand)

            for cand in order:
                dx, dy = DIRECTION_DELTAS[cand]
                potential = (self.position[0] + dx, self.position[1] + dy)
                if self.in_bounds(potential) and potential not in self.path:
                    self.chromosome.genes[i] = cand #n3wdo to repair our chromosomes
                    self.move_forward(cand)
                    found_valid = True
                    break

            if not found_valid:
                self.move_forward(original_move)

    def evaluate_fitness(self):
        visited = set()
        fitness = 0
        for pos in self.path:
            if not self.in_bounds(pos) or pos in visited:
                break
            visited.add(pos)
            fitness += 1
        self.fitness = fitness
        return self.fitness

    def copy(self) -> "Knight":
        return Knight(self.chromosome.copy())


class Population:
    def __init__(self, population_size: int):
        self.population_size = population_size
        self.generation = 1
        self.knights: List[Knight] = [Knight() for _ in range(population_size)]

    def check_population(self):
        for knight in self.knights:
            knight.check_moves()

    def evaluate(self) -> Tuple[int, Knight]:
        best = None
        best_fit = -1
        for knight in self.knights:
            fit = knight.evaluate_fitness()
            if fit > best_fit:
                best_fit = fit
                best = knight
        return best_fit, best

    def tournament_selection(self, size: int = 3) -> Tuple[Knight, Knight]:
        sample = random.sample(self.knights, size)
        sorted_sample = sorted(sample, key=lambda k: k.fitness, reverse=True)
        parent1 = sorted_sample[0]
        parent2 = sorted_sample[1] if len(sorted_sample) > 1 else sorted_sample[0]
        return parent1, parent2

    def create_new_generation(self, crossover_probability: float = 1.0, mutation_probability: float = 0.01):
        new_knights: List[Knight] = []
        while len(new_knights) < self.population_size:
            p1, p2 = self.tournament_selection()
            if random.random() <= crossover_probability:
                child1_chrom, child2_chrom = p1.chromosome.crossover(p2.chromosome)
            else:
                child1_chrom, child2_chrom = p1.chromosome.copy(), p2.chromosome.copy()
            child1_chrom.mutate(mutation_probability)
            child2_chrom.mutate(mutation_probability)
            new_knights.append(Knight(child1_chrom))
            if len(new_knights) < self.population_size:
                new_knights.append(Knight(child2_chrom))
        self.knights = new_knights
        self.generation += 1


# ----------------- Pygame Visualization -----------------
CELL_SIZE = 60
MARGIN = 50
SCREEN_SIZE = BOARD_SIZE * CELL_SIZE + 2 * MARGIN
FPS = 30

BLACK = (0, 0, 0)
GREEN = (0, 128, 0)
WHITE = (255, 255, 255)
LIGHT_GREEN = (144, 238, 144)

pygame.init()
screen = pygame.display.set_mode((SCREEN_SIZE, SCREEN_SIZE))
pygame.display.set_caption("Knight's Tour GA Visualization")
font = pygame.font.SysFont('Arial', 20)
clock = pygame.time.Clock()

# Load knight image
try:
    knight_img = pygame.image.load("knight.png")
    knight_img = pygame.transform.scale(knight_img, (CELL_SIZE - 10, CELL_SIZE - 10))
except pygame.error:
    knight_img = pygame.Surface((CELL_SIZE - 10, CELL_SIZE - 10))
    knight_img.fill((255, 0, 0))


def draw_title():
    title_font = pygame.font.SysFont('Arial', 36, bold=True)
    title_surface = title_font.render("Knight's Tour", True, WHITE)
    title_rect = title_surface.get_rect(center=(SCREEN_SIZE // 2, MARGIN // 2))
    screen.blit(title_surface, title_rect)


def draw_info(generation, fitness):
    info_surface = font.render(f"Generation: {generation}   Best fitness: {fitness}", True, WHITE)
    screen.blit(info_surface, (SCREEN_SIZE // 2 - info_surface.get_width() // 2, SCREEN_SIZE - MARGIN // 2))


def draw_board(path=[], generation=0, fitness=0):
    screen.fill(BLACK)
    for y in range(BOARD_SIZE):
        for x in range(BOARD_SIZE):
            rect = pygame.Rect(MARGIN + x * CELL_SIZE, MARGIN + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            color = GREEN if (x + y) % 2 == 0 else BLACK
            pygame.draw.rect(screen, color, rect)

    for idx, (x, y) in enumerate(path):
        rect = pygame.Rect(MARGIN + x * CELL_SIZE, MARGIN + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, LIGHT_GREEN, rect)
        text = font.render(str(idx + 1), True, BLACK)
        text_rect = text.get_rect(center=(MARGIN + x * CELL_SIZE + CELL_SIZE // 2,
                                          MARGIN + y * CELL_SIZE + CELL_SIZE // 2))
        screen.blit(text, text_rect)

    if path:
        x, y = path[-1]
        screen.blit(knight_img, (MARGIN + x * CELL_SIZE + 5, MARGIN + y * CELL_SIZE + 5))

    draw_title()
    draw_info(generation, fitness)
    pygame.display.flip()


# ----------------- Main Function -----------------
def main():
    population_size = 50
    crossover_probability = 1.0
    mutation_probability = 0.01
    max_generations = 5000

    population = Population(population_size)

    found = False

    # Run GA until a full tour is found
    while population.generation <= max_generations:
        population.check_population()
        best_fit, best_knight = population.evaluate()
        print(f"Generation {population.generation} - Best fitness: {best_fit}")

        if best_fit >= NUM_SQUARES: #all welaw visited 
            found = True
            break

        population.create_new_generation(crossover_probability, mutation_probability)

    if found:
        print("Found full Knight's Tour!")
        print("Path:", best_knight.path)

        # Display the final solution step by step
        running = True
        step = 1
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            draw_board(best_knight.path[:step], population.generation, best_fit)

            if step < len(best_knight.path):
                step += 1
                time.sleep(0.2)  # Delay to see steps

            clock.tick(FPS)

    else:
        print("Max generations reached without full tour.")

    pygame.quit()


if __name__ == "__main__":
    main()
