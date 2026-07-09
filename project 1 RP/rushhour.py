import csv
import heapq
from copy import deepcopy
from collections import deque 
# ----------------------------------------------------------
# RushHourPuzzle class
# ----------------------------------------------------------
class RushHourPuzzle:
    def __init__(self):
        self.board_height = 0
        self.board_width = 0
        self.vehicles = []
        self.walls = []
        self.board = []

    def setVehicles(self, filename):
        with open(filename, "r") as file:
            reader = csv.reader(file)
            lines = list(reader) # stor it in a list called lines 
            self.board_height, self.board_width = map(int, lines[0]) # apply int to each line hehe
            for line in lines[1:]: # every line except the fisrt one 
                if not line:
                    continue
                if line[0].startswith("#"):
                    _, x, y = line
                    self.walls.append((int(x), int(y)))
                else:
                    vid, x, y, orient, length = line
                    self.vehicles.append((vid, int(x), int(y), orient, int(length)))

    def setBoard(self):
        self.board = [[" " for _ in range(self.board_width)] for _ in range(self.board_height)]
        for (x, y) in self.walls:
            self.board[y][x] = "#"
        for (vid, x, y, orient, length) in self.vehicles:
            for i in range(length):
                if orient == "H":
                    self.board[y][x + i] = vid[0]
                else:
                    self.board[y + i][x] = vid[0]

    def printBoard(self):
        for row in self.board:
            print(" ".join(row))
        print()

    def isGoal(self):
        for (vid, x, y, orient, length) in self.vehicles:
            if vid[0] == "X":
                if x + length - 1 == self.board_width - 1:
                    return True
        return False

    def successorFunction(self):
        successors = []
        for i, (vid, x, y, orient, length) in enumerate(self.vehicles):
            if orient == "H":
                if x > 0 and self.board[y][x - 1] == " ":
                    new_state = deepcopy(self)
                    new_state.vehicles[i] = (vid, x - 1, y, orient, length)
                    new_state.setBoard()
                    successors.append(((vid, "L"), new_state))
                if x + length < self.board_width and self.board[y][x + length] == " ":
                    new_state = deepcopy(self)
                    new_state.vehicles[i] = (vid, x + 1, y, orient, length)
                    new_state.setBoard()
                    successors.append(((vid, "R"), new_state))
            else:
                if y > 0 and self.board[y - 1][x] == " ":
                    new_state = deepcopy(self)
                    new_state.vehicles[i] = (vid, x, y - 1, orient, length)
                    new_state.setBoard()
                    successors.append(((vid, "U"), new_state))
                if y + length < self.board_height and self.board[y + length][x] == " ":
                    new_state = deepcopy(self)
                    new_state.vehicles[i] = (vid, x, y + 1, orient, length)
                    new_state.setBoard()
                    successors.append(((vid, "D"), new_state))
        return successors


# ----------------------------------------------------------
# Node class
# ----------------------------------------------------------
class Node:
    def __init__(self, state, parent=None, action=None):
        self.state = state
        self.parent = parent
        self.action = action
        self.g = 0
        self.f = 0

    def __lt__(self, other): #less then 
        return self.f < other.f

    def getSolution(self):
        node = self
        actions = []
        while node and node.action:
            actions.append(node.action)
            node = node.parent
        return list(reversed(actions)) 
    
    def setF(self, heuristic_fn):
      h = heuristic_fn(self.state)
      self.f = self.g + h 

    def getPath(self):
       node = self
       path = []
       while node:
           path.append(node.state)
           node = node.parent
           return list(reversed(path))
  



# ----------------------------------------------------------
# Heuristic H3
# ----------------------------------------------------------
def heuristic_h3(state: RushHourPuzzle):
    """
    H3 heuristic:
    - Count how many vehicles are blocking the goal car X from reaching the exit.
    - For each blocking vehicle, count how many empty squares are available to move it.
    - Choose the blocking vehicle with the fewest options (hardest to move).
    - Return total blockers + penalty based on the hardest-to-move one.
    """
    # Find goal car X
    goal_car = None
    for (vid, x, y, orient, length) in state.vehicles:
        if vid[0] == "X":
            goal_car = (x, y, orient, length)
            break
    if not goal_car:
        return 0

    x, y, orient, length = goal_car
    exit_x = state.board_width - 1

    # Cars blocking X to the right
    blocking_cars = []
    for cx in range(x + length, state.board_width):
        cell = state.board[y][cx]
        if cell != " " and cell != "#":
            blocking_cars.append(cell)

    if not blocking_cars:
        return exit_x - (x + length - 1)

    car_difficulty = []
    for car in blocking_cars:
        for (vid, vx, vy, vorient, vlen) in state.vehicles:
            if vid[0] == car:
                free_moves = 0
                if vorient == "H":
                    if vx > 0 and state.board[vy][vx - 1] == " ":
                        free_moves += 1
                    if vx + vlen < state.board_width and state.board[vy][vx + vlen] == " ":
                        free_moves += 1
                else:
                    if vy > 0 and state.board[vy - 1][vx] == " ":
                        free_moves += 1
                    if vy + vlen < state.board_height and state.board[vy + vlen][vx] == " ":
                        free_moves += 1
                car_difficulty.append(free_moves)
                break

    min_free = min(car_difficulty) if car_difficulty else 0
    heuristic_value = len(blocking_cars) + (2 - min_free)
    return heuristic_value


# ----------------------------------------------------------
# A* Algorithm
# ----------------------------------------------------------
def AStar(start_state, successorsFn, isGoal, h):
    open_list = []
    closed = set()
    init_node = Node(start_state)
    init_node.g = 0
    init_node.f = h(start_state)
    heapq.heappush(open_list, (init_node.f, init_node))

    while open_list:
        _, current = heapq.heappop(open_list)

        if isGoal(current.state):
            return current.getSolution(), current

        state_key = tuple(sorted(current.state.vehicles))
        if state_key in closed:
            continue
        closed.add(state_key)

        for action, successor in successorsFn(current.state):
            child = Node(successor, current, action)
            child.g = current.g + 1
            child.f = child.g + h(successor)

            succ_key = tuple(sorted(successor.vehicles))
            if succ_key not in closed:
                heapq.heappush(open_list, (child.f, child))

    return None


import heapq  # For the priority queue

def AStar(initial_state, heuristic):
    """
    A* search for the Rush Hour puzzle.
    :param initial_state: RushHourPuzzle object
    :param heuristic: function(state) -> estimated cost to goal
    """
    
    # 1️⃣ Create the root node
    root = Node(initial_state)
    root.g = 0
    root.f = heuristic(initial_state)

    # 2️⃣ Initialize the open and closed sets
    open_list = []  # priority queue (min-heap)
    heapq.heappush(open_list, (root.f, root))  # push tuple (priority, node)
    closed = set()

    # 3️⃣ Search loop
    while open_list:
        # 4️⃣ Choose the node with smallest f
        _, node = heapq.heappop(open_list)

        # 5️⃣ Check for goal
        if node.state.isGoal():
            return node  # Found solution
        
        # 6️⃣ Mark this state as visited
        state_signature = tuple(sorted(node.state.vehicles))
        closed.add(state_signature)

        # 7️⃣ Expand successors
        for (action, successor) in node.state.successorFunction():
            succ_sig = tuple(sorted(successor.vehicles))
            if succ_sig in closed:
                continue  # Skip already explored

            child = Node(successor, parent=node, action=action)
            child.g = node.g + 1
            child.f = child.g + heuristic(successor)

            # 8️⃣ Add to open list
            heapq.heappush(open_list, (child.f, child))
            closed.add(succ_sig)

    return None  # No solution found 
def h1(state):
    """
    Heuristic 1: Distance from the red car ('X') to the exit.
    """
    red = state.vehicles['X']
    x, y = red.position
    length = red.length
    board_size = state.size

    # Red car moves horizontally to the right; exit is at right edge.
    # Distance = number of empty cells to the right edge.
    distance = board_size - (y + length)
    return distance

def h2(state):
    """
    Heuristic 2: h1 + number of blocking vehicles between red car and exit.
    """
    red = state.vehicles['X']
    x, y = red.position
    length = red.length
    board_size = state.size

    # Distance to exit (same as h1)
    distance = board_size - (y + length)

    # Count cars blocking red car's path
    blocks = 0
    for vid, vehicle in state.vehicles.items():
        if vid == 'X':
            continue
        vx, vy = vehicle.position
        if vehicle.orientation == 'V':
            # A vertical car blocks if it's in the same row and between red car and exit
            if vx == x and y + length <= vy < board_size:
                blocks += 1
        else:
            # A horizontal car never blocks unless in the same row and in front
            if vx == x and vy > y:
                blocks += 1

    return distance + blocks

def h3(state):
    """
    Heuristic 3: h2 + number of vehicles that limit movement of blocking cars.
    """
    # Start from h2
    base = h2(state)

    # Add 1 for every car that blocks a blocking car
    penalty = 0
    for vid, vehicle in state.vehicles.items():
        # Skip the red car
        if vid == 'X':
            continue
        moves = state.getPossibleMoves(vid)
        if len(moves) == 0:
            penalty += 1  # Completely stuck car increases congestion

    return base + penalty


def BFS(initial_state):
    # Create root node
    root = Node(initial_state)
    
    # Check if already goal
    if root.state.isGoal():
        return root
    
    # Initialize queue (FIFO)
    frontier = deque([root])
    explored = set()

    while frontier:
        node = frontier.popleft()  # dequeue first element
        # Serialize the state (so it can be stored in a set)
        state_signature = tuple(sorted(node.state.vehicles))
        explored.add(state_signature)

        # Expand the node
        for (action, successor) in node.state.successorFunction():
            succ_signature = tuple(sorted(successor.vehicles))
            if succ_signature not in explored:
                child = Node(successor, parent=node, action=action)
                child.g = node.g + 1
                if child.state.isGoal():
                    return child
                frontier.append(child)
                explored.add(succ_signature)

    return None  # No solution found





# ----------------------------------------------------------
# Run Example
# ----------------------------------------------------------
if __name__ == "__main__":
    puzzle = RushHourPuzzle()
    puzzle.setVehicles("puzzle.csv")  # <-- your CSV file name
    puzzle.setBoard()
    print("Initial state:")
    puzzle.printBoard()

    solution, goal_node = AStar(puzzle, RushHourPuzzle.successorFunction, RushHourPuzzle.isGoal, heuristic_h3)

    if solution:
        print("Solution found in", len(solution), "moves:")
        print(solution)
        print("\n--- Steps ---\n")
        node = goal_node
        path = []
        while node:
            path.append(node.state)
            node = node.parent
        for s in reversed(path):
            s.printBoard()
    else:
        print("No solution found.")


if __name__ == "__main__":
    puzzle = RushHourPuzzle()
    puzzle.setVehicles("puzzle.csv")
    puzzle.setBoard()

    goal_node = BFS(puzzle)
    
    if goal_node:
        print(" Solution found!")
        print("Moves:", goal_node.getSolution())
        print("\nPath (board states):")
        for state in goal_node.getPath():
            state.printBoard()
    else:
        print(" No solution found.")



