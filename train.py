# train.py
import random
import pickle
import copy

GRID_SIZE = 8
ACTIONS = [(0,1),(0,-1),(1,0),(-1,0)]  

# mapa base 
BASE_MAP = [
    ['S','.','.','G','.','.','.','.'],
    ['.','P','.','.','.','Z','.','.'],
    ['.','.','.','.','.','.','.','.'],
    ['.','.','P','.','G','.','Z','.'],
    ['.','.','.','.','.','.','.','.'],
    ['Z','.','.','P','.','.','.','.'],
    ['.','.','.','.','.','P','.','.'],
    ['E','G','.','.','.','.','.','.']
]

# parâmetros do Q-learning
EPISODES = 2500
MAX_STEPS_PER_EP = 200
ALPHA = 0.1
GAMMA = 0.95
EPSILON_START = 0.9
EPSILON_MIN = 0.05
EPSILON_DECAY = 0.9995

#
def reward(cell):
    if cell == 'G': return 10
    if cell == 'Z': return -20
    if cell == 'E': return 50
    return -1

def is_terminal(cell):
    return cell in ['Z', 'E']

def valid(map_env, x, y):
    if x < 0 or y < 0 or x >= GRID_SIZE or y >= GRID_SIZE:
        return False
    if map_env[y][x] == 'P':
        return False
    return True


Q = {}
for y in range(GRID_SIZE):
    for x in range(GRID_SIZE):
        Q[(x,y)] = [0.0, 0.0, 0.0, 0.0]

print(" INICIANDO TREINAMENTO Q-LEARNING (console-only)...\n")

epsilon = EPSILON_START
for ep in range(1, EPISODES+1):
  
    env_map = copy.deepcopy(BASE_MAP)

    
    sx = sy = 0
    for yy in range(GRID_SIZE):
        for xx in range(GRID_SIZE):
            if env_map[yy][xx] == 'S':
                sx, sy = xx, yy

    x, y = sx, sy
   
    visited = set()
    for step in range(MAX_STEPS_PER_EP):
        
        if random.random() < epsilon:
            a = random.randint(0, 3)
        else:
          
            a = Q[(x,y)].index(max(Q[(x,y)]))

        dx, dy = ACTIONS[a]
        nx, ny = x + dx, y + dy

       
        if not valid(env_map, nx, ny):
            r = -8
            
            old = Q[(x,y)][a]
            Q[(x,y)][a] += ALPHA * (r + GAMMA * max(Q[(x,y)]) - old)  
          
            continue

        cell = env_map[ny][nx]
        r = reward(cell)

  
        if cell == 'G':
            env_map[ny][nx] = '.' 

      
        old = Q[(x,y)][a]
        Q[(x,y)][a] += ALPHA * (r + GAMMA * max(Q[(nx,ny)]) - old)

       
        x, y = nx, ny
 
        if (x,y) in visited:
            for ia in range(4):
                Q[(x,y)][ia] *= 0.999  
            visited.add((x,y))

        if is_terminal(cell):
            break

    if epsilon > EPSILON_MIN:
        epsilon *= EPSILON_DECAY
        if epsilon < EPSILON_MIN:
            epsilon = EPSILON_MIN

    if ep % 250 == 0 or ep == 1:
        print(f"Treinamento: episódio {ep}/{EPISODES}  — epsilon={epsilon:.4f}")

print("\n TREINAMENTO CONCLUÍDO. Salvando Q-table em 'qtable.pkl' ...")
with open("qtable.pkl", "wb") as f:
    pickle.dump(Q, f)
print("qtable.pkl salvo com sucesso.\n")
print("Agora execute 'python run_game.py' para ver a simulação visual com Pygame.")
