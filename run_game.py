
import pygame
import time
import pickle
import copy
from collections import deque

GRID_SIZE = 8
ACTIONS = [(0,1),(0,-1),(1,0),(-1,0)]  
TILE = 60
FPS = 4

BASE_MAP = [
    ['S','.','P','.','.','.','G','.'],
    ['.','.','.','Z','G','Z','.','.'],
    ['Z','P','.','.','Z','.','.','.'],
    ['.','G','P','.','G','.','Z','G'],
    ['.','.','.','Z','.','G','.','.'],
    ['Z','.','.','P','.','.','.','G'],
    ['.','.','.','Z','.','P','.','.'],
    ['E','G','.','.','.','G','.','.']
]

# cores
COLORS = {
    '.': (0, 0, 0),
    'S': (255, 255, 0), #amarelo
    'P': (120, 120, 120), #cinza
    'G': (0, 255, 0), #verde    
    'Z': (255, 0, 0), #vermelho
    'E': (0, 0, 255) #azul
}


with open("qtable.pkl", "rb") as f:
    Q = pickle.load(f)

env_map = copy.deepcopy(BASE_MAP)


ax = ay = 0
for yy in range(GRID_SIZE):
    for xx in range(GRID_SIZE):
        if env_map[yy][xx] == 'S':
            ax, ay = xx, yy

def is_terminal(cell):
    return cell in ['Z', 'E']

def valid(map_env, x, y):
    if x < 0 or y < 0 or x >= GRID_SIZE or y >= GRID_SIZE:
        return False
    if map_env[y][x] == 'P':
        return False
    return True

# ===== BFS: 
def bfs_path(map_env, start, goal):

    queue = deque()
    queue.append(start)
    visited = set([start])
    parent = {} 

    while queue:
        cur = queue.popleft()
        if cur == goal:
            path = []
            p = cur
            while p != start:
                path.append(p)
                p = parent[p]
            path.reverse()
            return path 
        for dx, dy in ACTIONS:
            nx, ny = cur[0] + dx, cur[1] + dy
            if not (0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE):
                continue
            if (nx, ny) in visited:
                continue
            cell = map_env[ny][nx]
            if cell == 'P' or cell == 'Z':
                continue
            visited.add((nx, ny))
            parent[(nx, ny)] = cur
            queue.append((nx, ny))
    return None

def get_presentes_restantes(map_env):
    presentes = []
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            if map_env[y][x] == 'G':
                presentes.append((x, y))
    return presentes

def escolher_melhor_presente(map_env, start):
    presentes = get_presentes_restantes(map_env)
    melhores = []
    for p in presentes:
        caminho = bfs_path(map_env, start, p)
        if caminho is not None:
            melhores.append((len(caminho), p, caminho))
    if not melhores:
        return None, None
    melhores.sort(key=lambda t: t[0])
    _, target, path = melhores[0]
    return target, path

def encontrar_saida(map_env):
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            if map_env[y][x] == 'E':
                return (x, y)
    return None

pygame.init()
screen = pygame.display.set_mode((GRID_SIZE*TILE, GRID_SIZE*TILE))
pygame.display.set_caption("Agente Pós-Apocalíptico com BFS")
clock = pygame.time.Clock()
running = True

print("\n Simulação iniciada (BFS). Agora coleta presentes alcançáveis sem travar.")


planned_path = []  
path_idx = 0

while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    
    screen.fill((0,0,0))
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            rect = pygame.Rect(x*TILE, y*TILE, TILE, TILE)
            pygame.draw.rect(screen, COLORS[env_map[y][x]], rect)
            pygame.draw.rect(screen, (40,40,40), rect, 1)

   
    pygame.draw.rect(screen, (255,255,0), (ax*TILE+8, ay*TILE+8, TILE-16, TILE-16))

    
    if path_idx >= len(planned_path):
        
        target, path = escolher_melhor_presente(env_map, (ax, ay))
        if target is not None:
            planned_path = path  
            path_idx = 0
        else:
            
            restantes = get_presentes_restantes(env_map)
            if len(restantes) == 0:
              
                saida = encontrar_saida(env_map)
                if saida is None:
                    print("Erro: saída não encontrada.")
                    running = False
                    break
                path_to_exit = bfs_path(env_map, (ax, ay), saida)
                if path_to_exit is None:
                    print("Saída inacessível a partir daqui.")
                    running = False
                    break
                planned_path = path_to_exit
                path_idx = 0
            else:
                
                print("Existem presentes, mas nenhum alcançável (bloqueado). Reiniciando mapa em 2s...")
                pygame.display.flip()
                time.sleep(2)
                env_map = copy.deepcopy(BASE_MAP)
               
                for yy in range(GRID_SIZE):
                    for xx in range(GRID_SIZE):
                        if env_map[yy][xx] == 'S':
                            ax, ay = xx, yy
                            break
                planned_path = []
                path_idx = 0
                continue


    if path_idx < len(planned_path):
        nx, ny = planned_path[path_idx]

        if valid(env_map, nx, ny):
            ax, ay = nx, ny
            path_idx += 1
        else:
            
            planned_path = []
            path_idx = 0
            continue

  
    if env_map[ay][ax] == 'G':
        env_map[ay][ax] = '.'
   
        if (ax, ay) in Q:
            Q[(ax, ay)] = [0.0, 0.0, 0.0, 0.0]

        planned_path = []
        path_idx = 0


    cell_here = env_map[ay][ax]
    if is_terminal(cell_here):
        if cell_here == 'Z':
            print("☠️ Encontrou zumbi. Reiniciando mapa em 2s...")
        else:
            print("🏁 Chegou à saída. Reiniciando mapa em 2s...")
        pygame.display.flip()
        time.sleep(2)
        env_map = copy.deepcopy(BASE_MAP)
        for yy in range(GRID_SIZE):
            for xx in range(GRID_SIZE):
                if env_map[yy][xx] == 'S':
                    ax, ay = xx, yy
                    break
        planned_path = []
        path_idx = 0

    pygame.display.flip()

pygame.quit()
print("Simulação encerrada.")
