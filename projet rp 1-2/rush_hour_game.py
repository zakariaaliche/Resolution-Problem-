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
        try:
            with open(filename, "r") as file:
                reader = csv.reader(file)
                lines = list(reader)
                if not lines:
                    raise ValueError("Empty CSV")
                self.board_height, self.board_width = map(int, lines[0])
                for line in lines[1:]:
                    if not line:
                        continue
                    if line[0].startswith("#"):
                        _, x, y = line
                        self.walls.append((int(x), int(y)))
                    else:
                        vid, x, y, orient, length = line
                        self.vehicles.append((vid, int(x), int(y), orient, int(length)))
        except FileNotFoundError:
            print(f"File not found: {filename}")
            raise
        except Exception as e:
            print("Error reading vehicles:", e)
            raise

    def setBoard(self):
        self.board = [[" " for _ in range(self.board_width)] for _ in range(self.board_height)]
        for (x, y) in self.walls:
            if 0 <= y < self.board_height and 0 <= x < self.board_width:
                self.board[y][x] = "#"
        for (vid, x, y, orient, length) in self.vehicles:
            for i in range(length):
                if orient == "H":
                    xx = x + i
                    if 0 <= y < self.board_height and 0 <= xx < self.board_width:
                        self.board[y][xx] = vid[0]
                else:
                    yy = y + i
                    if 0 <= yy < self.board_height and 0 <= x < self.board_width:
                        self.board[yy][x] = vid[0]

    def isGoal(self):
        for (vid, x, y, orient, length) in self.vehicles:
            if vid[0] == "X" and x + length - 1 == self.board_width - 1:
                return True
        return False

    def successorFunction(self):
        successors = []
        self.setBoard()
        for i, (vid, x, y, orient, length) in enumerate(self.vehicles):
            if orient == "H":
                if x > 0 and self.board[y][x - 1] == " ":
                    new_state = deepcopy(self)
                    new_state.vehicles[i] = (vid, x - 1, y, orient, length)
                    successors.append(((vid, "L"), new_state))
                if x + length < self.board_width and self.board[y][x + length] == " ":
                    new_state = deepcopy(self)
                    new_state.vehicles[i] = (vid, x + 1, y, orient, length)
                    successors.append(((vid, "R"), new_state))
            else:
                if y > 0 and self.board[y - 1][x] == " ":
                    new_state = deepcopy(self)
                    new_state.vehicles[i] = (vid, x, y - 1, orient, length)
                    successors.append(((vid, "U"), new_state))
                if y + length < self.board_height and self.board[y + length][x] == " ":
                    new_state = deepcopy(self)
                    new_state.vehicles[i] = (vid, x, y + 1, orient, length)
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

    def __lt__(self, other):
        return self.f < other.f

    def getSolution(self):
        node = self
        actions = []
        while node and node.action:
            actions.append(node.action)
            node = node.parent
        return list(reversed(actions))


# ----------------------------------------------------------
# Heuristics
# ----------------------------------------------------------
def heuristic_h1(state):
    for (vid, x, y, orient, length) in state.vehicles:
        if vid[0] == "X":
            return (state.board_width - 1) - (x + length - 1)
    return 0


def heuristic_h2(state):
    h1 = heuristic_h1(state)
    blockers = 0
    state.setBoard()
    for (vid, x, y, orient, length) in state.vehicles:
        if vid[0] == "X":
            for bx in range(x + length, state.board_width):
                if state.board[y][bx] != " " and state.board[y][bx] != "#":
                    blockers += 1
    return h1 + blockers


def heuristic_h3(state):
    goal_car = None
    for (vid, x, y, orient, length) in state.vehicles:
        if vid[0] == "X":
            goal_car = (x, y, orient, length)
            break
    if not goal_car:
        return 0

    x, y, orient, length = goal_car
    exit_x = state.board_width - 1 #exit position  li nkhrjo menha 
    state.setBoard()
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
    return len(blocking_cars) + (2 - min_free)


# ----------------------------------------------------------
# BFS and A*
# ----------------------------------------------------------
def BFS(s, successorsFn, isGoal):
    Open = deque()
    Closed = []
    init_node = Node(s, None, None)
    if isGoal(init_node.state):
        return init_node
    Open.append(init_node)

    while Open:
        current = Open.popleft()
        Closed.append(current.state)
        for action, successor in successorsFn(current.state):
            child = Node(successor, current, action)
            if isGoal(child.state):
                return child
            if not any(c.vehicles == child.state.vehicles for c in Closed) and \
               not any(o.state.vehicles == child.state.vehicles for o in Open):
                Open.append(child)
    return None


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
    return None, None
