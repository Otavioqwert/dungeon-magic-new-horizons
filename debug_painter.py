import pygame
import sys

# Inicialização
pygame.init()

# Configurações
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
BORDER_SIZE = 15
GOLD_LIGHT = 2
GOLD_DARK = 1

# Cores
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
PURPLE = (138, 43, 226)  # Roxo vibrante
GOLD_LIGHT_COLOR = (255, 215, 0)
GOLD_DARK_COLOR = (184, 134, 11)

# Estados do grid
GRID_16 = 16
GRID_8 = 8
current_grid_size = GRID_16

# Estados do painter
current_shape = 'square'  # square, triangle, circle
current_size = 1  # 1, 2, 3
current_color = WHITE
holding_shape = False
shape_preview_pos = None

# Canvas (área de desenho)
canvas_width = WINDOW_WIDTH - (2 * BORDER_SIZE)
canvas_height = WINDOW_HEIGHT - (2 * BORDER_SIZE)
canvas = [[BLACK for _ in range(current_grid_size)] for _ in range(current_grid_size)]

# Setup da janela
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Dungeon Magic - Debug Painter")
clock = pygame.time.Clock()


def draw_borders():
    """Desenha as bordas: roxo vibrante (15px), dourado claro (2px), dourado escuro (1px)"""
    # Borda roxa externa
    pygame.draw.rect(screen, PURPLE, (0, 0, WINDOW_WIDTH, WINDOW_HEIGHT), BORDER_SIZE)
    
    # Borda dourada clara
    offset1 = BORDER_SIZE
    pygame.draw.rect(screen, GOLD_LIGHT_COLOR, 
                     (offset1, offset1, 
                      WINDOW_WIDTH - 2*offset1, 
                      WINDOW_HEIGHT - 2*offset1), 
                     GOLD_LIGHT)
    
    # Borda dourada escura
    offset2 = BORDER_SIZE + GOLD_LIGHT
    pygame.draw.rect(screen, GOLD_DARK_COLOR, 
                     (offset2, offset2, 
                      WINDOW_WIDTH - 2*offset2, 
                      WINDOW_HEIGHT - 2*offset2), 
                     GOLD_DARK)


def draw_grid():
    """Desenha a grid baseada no tamanho atual"""
    cell_width = canvas_width // current_grid_size
    cell_height = canvas_height // current_grid_size
    
    # Desenha células preenchidas
    for row in range(current_grid_size):
        for col in range(current_grid_size):
            x = BORDER_SIZE + col * cell_width
            y = BORDER_SIZE + row * cell_height
            color = canvas[row][col]
            pygame.draw.rect(screen, color, (x, y, cell_width, cell_height))
    
    # Desenha linhas da grid
    for i in range(current_grid_size + 1):
        # Linhas verticais
        x = BORDER_SIZE + i * cell_width
        pygame.draw.line(screen, (50, 50, 50), 
                        (x, BORDER_SIZE), 
                        (x, WINDOW_HEIGHT - BORDER_SIZE), 1)
        
        # Linhas horizontais
        y = BORDER_SIZE + i * cell_height
        pygame.draw.line(screen, (50, 50, 50), 
                        (BORDER_SIZE, y), 
                        (WINDOW_WIDTH - BORDER_SIZE, y), 1)


def draw_shape(surface, shape_type, size, color, pos, alpha=128):
    """Desenha formas geométricas com tamanho proporcional"""
    x, y = pos
    base_size = 20
    actual_size = base_size * size
    
    # Cria surface transparente
    temp_surface = pygame.Surface((actual_size * 2, actual_size * 2), pygame.SRCALPHA)
    color_with_alpha = (*color, alpha)
    
    center = (actual_size, actual_size)
    
    if shape_type == 'square':
        rect = pygame.Rect(center[0] - actual_size//2, 
                          center[1] - actual_size//2, 
                          actual_size, actual_size)
        pygame.draw.rect(temp_surface, color_with_alpha, rect)
    
    elif shape_type == 'circle':
        pygame.draw.circle(temp_surface, color_with_alpha, center, actual_size//2)
    
    elif shape_type == 'triangle':
        points = [
            (center[0], center[1] - actual_size//2),
            (center[0] - actual_size//2, center[1] + actual_size//2),
            (center[0] + actual_size//2, center[1] + actual_size//2)
        ]
        pygame.draw.polygon(temp_surface, color_with_alpha, points)
    
    surface.blit(temp_surface, (x - actual_size, y - actual_size))


def get_grid_pos(mouse_pos):
    """Converte posição do mouse para posição na grid"""
    x, y = mouse_pos
    
    if (x < BORDER_SIZE or x > WINDOW_WIDTH - BORDER_SIZE or
        y < BORDER_SIZE or y > WINDOW_HEIGHT - BORDER_SIZE):
        return None
    
    cell_width = canvas_width // current_grid_size
    cell_height = canvas_height // current_grid_size
    
    col = (x - BORDER_SIZE) // cell_width
    row = (y - BORDER_SIZE) // cell_height
    
    return (row, col)


def paint_at_position(grid_pos):
    """Pinta células na grid baseado na forma e tamanho"""
    if grid_pos is None:
        return
    
    row, col = grid_pos
    radius = current_size
    
    for dr in range(-radius, radius + 1):
        for dc in range(-radius, radius + 1):
            r, c = row + dr, col + dc
            
            if 0 <= r < current_grid_size and 0 <= c < current_grid_size:
                if current_shape == 'square':
                    canvas[r][c] = current_color
                
                elif current_shape == 'circle':
                    distance = (dr*dr + dc*dc) ** 0.5
                    if distance <= radius:
                        canvas[r][c] = current_color
                
                elif current_shape == 'triangle':
                    if dr >= 0 and abs(dc) <= (radius - dr):
                        canvas[r][c] = current_color


def draw_ui():
    """Desenha informações da UI"""
    font = pygame.font.Font(None, 24)
    
    info_texts = [
        f"Grid: {current_grid_size}x{current_grid_size} (G para trocar)",
        f"Forma: {current_shape} (1=quadrado, 2=triângulo, 3=círculo)",
        f"Tamanho: {current_size} (Q/E para mudar)",
        f"Cor: {'BRANCO' if current_color == WHITE else 'PRETO'} (C para trocar)",
        "Clique para pintar | R para limpar | S para salvar"
    ]
    
    y_offset = 10
    for text in info_texts:
        surface = font.render(text, True, GOLD_LIGHT_COLOR)
        shadow = font.render(text, True, BLACK)
        screen.blit(shadow, (12, y_offset + 2))
        screen.blit(surface, (10, y_offset))
        y_offset += 25


def resize_canvas(new_grid_size):
    """Redimensiona o canvas mantendo o que for possível"""
    global canvas, current_grid_size
    
    new_canvas = [[BLACK for _ in range(new_grid_size)] for _ in range(new_grid_size)]
    
    # Copia o que couber
    min_size = min(current_grid_size, new_grid_size)
    for row in range(min_size):
        for col in range(min_size):
            new_canvas[row][col] = canvas[row][col]
    
    canvas = new_canvas
    current_grid_size = new_grid_size


def open_save_manager():
    """Abre o gerenciador de sprites salvos"""
    try:
        from saved_id_manager import SavedIDManager
        
        # Cria uma cópia profunda do canvas
        canvas_copy = [[cell for cell in row] for row in canvas]
        
        # Abre o gerenciador em nova janela
        manager = SavedIDManager()
        sprite_id, code = manager.run(canvas_copy, current_grid_size)
        
        # Reinicializa a janela do painter após fechar o manager
        global screen
        screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Dungeon Magic - Debug Painter")
        
    except ImportError:
        print("ERRO: saved_id_manager.py não encontrado!")
        print("Certifique-se de que o arquivo está no mesmo diretório.")
    except Exception as e:
        print(f"Erro ao abrir gerenciador: {e}")
        # Restaura a janela em caso de erro
        screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Dungeon Magic - Debug Painter")


# Game loop
running = True
mouse_pressed = False

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        elif event.type == pygame.KEYDOWN:
            # Trocar grid
            if event.key == pygame.K_g:
                new_size = GRID_8 if current_grid_size == GRID_16 else GRID_16
                resize_canvas(new_size)
            
            # Trocar formas
            elif event.key == pygame.K_1:
                current_shape = 'square'
            elif event.key == pygame.K_2:
                current_shape = 'triangle'
            elif event.key == pygame.K_3:
                current_shape = 'circle'
            
            # Trocar tamanho
            elif event.key == pygame.K_q:
                current_size = max(1, current_size - 1)
            elif event.key == pygame.K_e:
                current_size = min(3, current_size + 1)
            
            # Trocar cor
            elif event.key == pygame.K_c:
                current_color = BLACK if current_color == WHITE else WHITE
            
            # Limpar canvas
            elif event.key == pygame.K_r:
                canvas = [[BLACK for _ in range(current_grid_size)] 
                         for _ in range(current_grid_size)]
            
            # Abrir gerenciador de IDs salvos
            elif event.key == pygame.K_s:
                open_save_manager()
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Botão esquerdo
                mouse_pressed = True
                grid_pos = get_grid_pos(event.pos)
                paint_at_position(grid_pos)
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                mouse_pressed = False
        
        elif event.type == pygame.MOUSEMOTION:
            if mouse_pressed:
                grid_pos = get_grid_pos(event.pos)
                paint_at_position(grid_pos)
    
    # Renderização
    screen.fill(BLACK)
    draw_grid()
    draw_borders()
    
    # Preview da forma no mouse
    mouse_pos = pygame.mouse.get_pos()
    if BORDER_SIZE < mouse_pos[0] < WINDOW_WIDTH - BORDER_SIZE and \
       BORDER_SIZE < mouse_pos[1] < WINDOW_HEIGHT - BORDER_SIZE:
        draw_shape(screen, current_shape, current_size, current_color, mouse_pos, 128)
    
    draw_ui()
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
