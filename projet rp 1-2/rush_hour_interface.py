import pygame
import threading
from rush_hour_game import RushHourPuzzle, BFS, AStar, heuristic_h1, heuristic_h2, heuristic_h3

# ----------------------------------------------------------
# Initialize pygame
# ----------------------------------------------------------
pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Rush Hour Puzzle")
font = pygame.font.SysFont("arial", 28)
clock = pygame.time.Clock()

# ----------------------------------------------------------
# Colors
# ----------------------------------------------------------
WHITE = "#ede0d4"
BLACK = "#0a0908"
GRAY = "#ddb892"
RED = "#6f1d1b"
BLUE = "#7f5539"
COLORS = [RED, BLUE, "#333d29", "#c2c5aa", "#fad643", "#76520e"]

# ----------------------------------------------------------
# Draw text helper
# ----------------------------------------------------------
def draw_text(text, x, y, color=BLACK):
    label = font.render(text, True, color)
    screen.blit(label, (x, y))

# ----------------------------------------------------------
# Draw board (centered, soft-rounded vehicles)
# ----------------------------------------------------------
def draw_board(puzzle):
    cell_size = 60
    board_width_px = puzzle.board_width * cell_size
    board_height_px = puzzle.board_height * cell_size

    # Center board
    start_x = (800 - board_width_px) // 2
    start_y = (600 - board_height_px) // 2

    screen.fill(WHITE)

    # Draw grid
    for y in range(puzzle.board_height):
        for x in range(puzzle.board_width):
            rect = pygame.Rect(start_x + x * cell_size, start_y + y * cell_size, cell_size, cell_size)
            pygame.draw.rect(screen, GRAY, rect, 1, border_radius=8)

    drawn = set()
    for y in range(puzzle.board_height):
        for x in range(puzzle.board_width):
            val = puzzle.board[y][x]
            if val == " " or val == "#" or val in drawn:
                continue

            # Find all cells belonging to this vehicle
            coords = [(x, y)]
            nx = x + 1
            while nx < puzzle.board_width and puzzle.board[y][nx] == val:
                coords.append((nx, y))
                nx += 1
            ny = y + 1
            while ny < puzzle.board_height and puzzle.board[ny][x] == val:
                coords.append((x, ny))
                ny += 1

            drawn.add(val)

            # Rectangle area for the vehicle
            min_x = min(c[0] for c in coords)
            max_x = max(c[0] for c in coords)
            min_y = min(c[1] for c in coords)
            max_y = max(c[1] for c in coords)

            rect = pygame.Rect(
                start_x + min_x * cell_size,
                start_y + min_y * cell_size,
                (max_x - min_x + 1) * cell_size,
                (max_y - min_y + 1) * cell_size,
            )

            # Choose color
            if val == "X":
                color = RED
            else:
                color = COLORS[ord(val) % len(COLORS)]

            # Draw main car rectangle with rounded corners
            pygame.draw.rect(screen, color, rect.inflate(-6, -6), border_radius=12)
            # Add a soft border (outline)
            pygame.draw.rect(screen, BLACK, rect.inflate(-6, -6), width=2, border_radius=12)
            draw_text(val, rect.x + 6, rect.y + 6)

    # Draw walls
    for y in range(puzzle.board_height):
        for x in range(puzzle.board_width):
            if puzzle.board[y][x] == "#":
                rect = pygame.Rect(start_x + x * cell_size, start_y + y * cell_size, cell_size, cell_size)
                pygame.draw.rect(screen, BLACK, rect.inflate(-4, -4), border_radius=8)

    pygame.display.flip()

# ----------------------------------------------------------
# Menu screen
# ----------------------------------------------------------
def menu_screen():
    buttons = [
        ("1", "1. BFS", 300, 200),
        ("2", "2. A* (H1)", 300, 270),
        ("3", "3. A* (H2)", 300, 340),
        ("4", "4. A* (H3)", 300, 410),
    ]
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                for key, text, x, y in buttons:
                    rect = pygame.Rect(x - 20, y - 10, 200, 50)
                    if rect.collidepoint((mx, my)):
                        return key

        screen.fill(WHITE)
        draw_text("RUSH HOUR SOLVER", 270, 80, BLUE)
        for key, text, x, y in buttons:
            rect = pygame.Rect(x - 20, y - 10, 200, 50, border_radius=10)
            pygame.draw.rect(screen, GRAY, rect)
            draw_text(text, x, y)
        pygame.display.update()
        clock.tick(30)

# ----------------------------------------------------------
# Animate the solution
# ----------------------------------------------------------
def animate_solution(path):
    for state in path:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
        state.setBoard()
        draw_board(state)
        pygame.time.delay(800)
    draw_text("Solved!", 350, 550, RED)
    pygame.display.flip()
    pygame.time.delay(1500)

# ----------------------------------------------------------
# Solver thread function
# ----------------------------------------------------------
def run_solver(choice, puzzle, result_container):
    if choice == "1":
        result = BFS(puzzle, RushHourPuzzle.successorFunction, RushHourPuzzle.isGoal)
        if result:
            node = result
            path = []
            while node:
                path.append(node.state)
                node = node.parent
            result_container.append(list(reversed(path)))
    else:
        h = heuristic_h1 if choice == "2" else heuristic_h2 if choice == "3" else heuristic_h3
        solution, goal_node = AStar(puzzle, RushHourPuzzle.successorFunction, RushHourPuzzle.isGoal, h)
        if goal_node:
            node = goal_node
            path = []
            while node:
                path.append(node.state)
                node = node.parent
            result_container.append(list(reversed(path)))

# ----------------------------------------------------------
# Main loop
# ----------------------------------------------------------
if __name__ == "__main__":
    choice = menu_screen()
    puzzle = RushHourPuzzle()
    puzzle.setVehicles("puzzle.csv")
    puzzle.setBoard()

    result_container = []
    solver_thread = threading.Thread(target=run_solver, args=(choice, puzzle, result_container))
    solver_thread.start()

    solving = True
    while solving:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
        screen.fill(WHITE)
        draw_text("Solving... please wait", 280, 260, BLUE)
        pygame.display.flip()

        if not solver_thread.is_alive():
            solving = False
        clock.tick(30)

    if result_container:
        animate_solution(result_container[0])
    else:
        screen.fill(WHITE)
        draw_text("No solution found.", 300, 260, RED)
        pygame.display.flip()
        pygame.time.delay(1500)

    pygame.quit()
