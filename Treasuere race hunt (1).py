import pygame
from heapq import heappush, heappop

WIDTH, HEIGHT = 1000, 1000
ROWS, COLS = 10, 10
TILE_SIZE = WIDTH // COLS
FPS = 3

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREY = (200, 200, 200)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
ORANGE = (255, 165, 0)

pygame.init()
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Treasure Hunt Race")
clock = pygame.time.Clock()


raw_map = [
    ['.', '.', '.', '.', '.', '.', '.', '.', '.', '.'],
    ['.', '#', '.', '.', '#', '.', '.', '#', '.', '.'],
    ['.', '.', '.', '#', '.', '.', '#', '.', '.', '.'],
    ['.', '#', '.', '.', '.', '#', '.', '.', '#', '.'],
    ['.', '.', '.', '.', '.', '.', '.', '#', '.', '.'],
    ['.', '.', '#', '.', '#', '.', '.', '.', '.', '.'],
    ['.', '.', '.', '.', '.', '.', '#', '.', '.', '.'],
    ['.', '#', '.', '#', '.', '.', '.', '.', '#', '.'],
    ['.', '.', '.', '.', '.', '#', '.', '.', '.', '.'],
    ['.', '.', '.', '.', '.', '.', '.', '.', '.', '.']
]

def draw_grid(grid):
    win.fill(WHITE)
    for i in range(ROWS):
        for j in range(COLS):
            rect = pygame.Rect(j * TILE_SIZE, i * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            symbol = grid[i][j]
            color = GREY
            if symbol == '#':
                color = BLACK
            elif symbol == 'T':
                color = ORANGE
            elif symbol == 'A':
                color = GREEN
            elif symbol == 'B':
                color = BLUE
            pygame.draw.rect(win, color, rect)
            pygame.draw.rect(win, GREY, rect, 1)
    pygame.display.update()


def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def greedy_move(pos, treasure, grid):
    directions = [(-1,0), (1,0), (0,-1), (0,1)]
    best = pos
    min_dist = heuristic(pos, treasure)
    for dx, dy in directions:
        nx, ny = pos[0] + dx, pos[1] + dy
        if 0 <= nx < ROWS and 0 <= ny < COLS and grid[nx][ny] not in ['#', 'A', 'B']:
            dist = heuristic((nx, ny), treasure)
            if dist < min_dist:
                best = (nx, ny)
                min_dist = dist
    return best


def a_star(start, goal, grid):
    open_set = []
    heappush(open_set, (0, start))
    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, goal)}

    while open_set:
        current = heappop(open_set)[1]
        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            return path[::-1]
        for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
            nx, ny = current[0]+dx, current[1]+dy
            neighbor = (nx, ny)
            if 0 <= nx < ROWS and 0 <= ny < COLS and grid[nx][ny] != '#':
                temp_g = g_score[current] + 1
                if temp_g < g_score.get(neighbor, float('inf')):
                    came_from[neighbor] = current
                    g_score[neighbor] = temp_g
                    f_score[neighbor] = temp_g + heuristic(neighbor, goal)
                    heappush(open_set, (f_score[neighbor], neighbor))
    return []


def get_click_positions(grid):
    positions = []
    print("Click on: Agent A → Agent B → Treasure")
    while len(positions) < 3:
        draw_grid(grid)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                row = y // TILE_SIZE
                col = x // TILE_SIZE
                if grid[row][col] == '.':
                    positions.append((row, col))
                    symbol = ['A', 'B', 'T'][len(positions) - 1]
                    grid[row][col] = symbol
    return positions

def main():
    grid = [row[:] for row in raw_map]
    pos_a, pos_b, treasure = get_click_positions(grid)

    path_b = a_star(pos_b, treasure, grid)
    b_index = 0

    run = True
    while run:
        clock.tick(FPS)
        draw_grid(grid)
        if pos_a != treasure:
            grid[pos_a[0]][pos_a[1]] = '.'
            pos_a = greedy_move(pos_a, treasure, grid)
            if grid[pos_a[0]][pos_a[1]] != 'T':
                grid[pos_a[0]][pos_a[1]] = 'A'
        if pos_b != treasure and b_index < len(path_b):
            grid[pos_b[0]][pos_b[1]] = '.'
            pos_b = path_b[b_index]
            b_index += 1
            if grid[pos_b[0]][pos_b[1]] != 'T':
                grid[pos_b[0]][pos_b[1]] = 'B'

        if pos_a == treasure or pos_b == treasure:
            winner = "Agent A (Greedy)" if pos_a == treasure else "Agent B (A*)"
            font = pygame.font.SysFont(None, 50)
            text = font.render(f"{winner} wins!", True, WHITE)
            text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            win.blit(text, text_rect)
            pygame.display.update()
            pygame.time.wait(3000) 
            run = False


    pygame.quit()

if __name__ == "__main__":
    main()

