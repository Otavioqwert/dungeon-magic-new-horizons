import pygame
import json
import os
from datetime import datetime

# Configurações da janela de relatório
REPORT_WIDTH = 500
REPORT_HEIGHT = 600
PADDING = 20

# Cores
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (60, 60, 60)
LIGHT_GRAY = (100, 100, 100)
PURPLE = (138, 43, 226)
GOLD = (255, 215, 0)


class SavedIDManager:
    def __init__(self):
        self.screen = None
        self.clock = None
        self.font_title = None
        self.font_normal = None
        self.font_code = None
        self.input_text = ""
        self.input_active = False
        self.saved_data = None
        self.generated_code = ""
        self.save_file = "saved_sprites.json"
        
    def initialize(self):
        """Inicializa a janela de relatório"""
        self.screen = pygame.display.set_mode((REPORT_WIDTH, REPORT_HEIGHT))
        pygame.display.set_caption("Saved ID Manager")
        self.clock = pygame.time.Clock()
        
        self.font_title = pygame.font.Font(None, 48)
        self.font_normal = pygame.font.Font(None, 28)
        self.font_code = pygame.font.Font(None, 20)
        
    def grid_to_pixel_code(self, canvas, grid_size):
        """Converte a grid em código de projeção em pixels"""
        # Calcula dimensões em pixels (assume célula de 16px)
        cell_size = 16
        width = grid_size * cell_size
        height = grid_size * cell_size
        
        # Cria representação compacta
        pixels = []
        for row_idx, row in enumerate(canvas):
            for col_idx, cell in enumerate(row):
                if cell == (255, 255, 255):  # Branco
                    x = col_idx * cell_size
                    y = row_idx * cell_size
                    pixels.append({
                        "x": x,
                        "y": y,
                        "w": cell_size,
                        "h": cell_size,
                        "c": 1  # 1 = branco, 0 = preto
                    })
        
        # Gera código Python readonly
        code_lines = [
            f"# Sprite ID: {{id}}",
            f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"# Dimensions: {width}x{height}px",
            f"# Grid: {grid_size}x{grid_size}",
            "",
            "SPRITE_DATA = {",
            f'    "id": "{{id}}",',
            f'    "width": {width},',
            f'    "height": {height},',
            f'    "grid_size": {grid_size},',
            f'    "cell_size": {cell_size},',
            '    "pixels": ['
        ]
        
        # Adiciona pixels de forma compacta
        for i, pixel in enumerate(pixels):
            comma = "," if i < len(pixels) - 1 else ""
            code_lines.append(f'        {pixel}{comma}')
        
        code_lines.extend([
            "    ]",
            "}",
            "",
            "# Para renderizar:",
            "# for p in SPRITE_DATA['pixels']:",
            "#     if p['c'] == 1:",
            "#         pygame.draw.rect(surface, WHITE, (p['x'], p['y'], p['w'], p['h']))"
        ])
        
        return "\n".join(code_lines)
    
    def save_sprite(self, sprite_id, canvas, grid_size):
        """Salva o sprite com ID no arquivo JSON"""
        # Carrega sprites existentes
        sprites = {}
        if os.path.exists(self.save_file):
            with open(self.save_file, 'r') as f:
                sprites = json.load(f)
        
        # Converte canvas para formato salvável
        canvas_data = []
        for row in canvas:
            canvas_data.append([list(cell) for cell in row])
        
        # Salva novo sprite
        sprites[sprite_id] = {
            "id": sprite_id,
            "canvas": canvas_data,
            "grid_size": grid_size,
            "timestamp": datetime.now().isoformat()
        }
        
        with open(self.save_file, 'w') as f:
            json.dump(sprites, f, indent=2)
        
        return True
    
    def draw_text_box(self, y_pos):
        """Desenha caixa de texto para ID"""
        box_rect = pygame.Rect(PADDING, y_pos, REPORT_WIDTH - 2*PADDING, 40)
        
        # Borda roxa se ativo, cinza se não
        border_color = PURPLE if self.input_active else LIGHT_GRAY
        pygame.draw.rect(self.screen, GRAY, box_rect)
        pygame.draw.rect(self.screen, border_color, box_rect, 2)
        
        # Texto do input
        text_surface = self.font_normal.render(self.input_text, True, WHITE)
        self.screen.blit(text_surface, (box_rect.x + 10, box_rect.y + 8))
        
        # Cursor piscante
        if self.input_active and pygame.time.get_ticks() % 1000 < 500:
            cursor_x = box_rect.x + 10 + text_surface.get_width() + 2
            pygame.draw.line(self.screen, GOLD, 
                           (cursor_x, box_rect.y + 8), 
                           (cursor_x, box_rect.y + 32), 2)
        
        return box_rect
    
    def draw_code_area(self, y_pos):
        """Desenha área do código gerado (read-only)"""
        area_height = REPORT_HEIGHT - y_pos - PADDING
        area_rect = pygame.Rect(PADDING, y_pos, REPORT_WIDTH - 2*PADDING, area_height)
        
        # Fundo escuro
        pygame.draw.rect(self.screen, (20, 20, 20), area_rect)
        pygame.draw.rect(self.screen, GOLD, area_rect, 2)
        
        # Renderiza código
        if self.generated_code:
            lines = self.generated_code.split('\n')
            y_offset = y_pos + 10
            
            for line in lines[:25]:  # Limita linhas visíveis
                code_surface = self.font_code.render(line, True, (0, 255, 100))
                self.screen.blit(code_surface, (PADDING + 10, y_offset))
                y_offset += 20
                
                if y_offset > REPORT_HEIGHT - PADDING - 20:
                    break
    
    def run(self, canvas, grid_size):
        """Executa o gerenciador de IDs salvos"""
        self.initialize()
        self.saved_data = (canvas, grid_size)
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    # Verifica se clicou na caixa de texto
                    mouse_pos = event.pos
                    input_rect = pygame.Rect(PADDING, 120, REPORT_WIDTH - 2*PADDING, 40)
                    self.input_active = input_rect.collidepoint(mouse_pos)
                
                elif event.type == pygame.KEYDOWN:
                    if self.input_active:
                        if event.key == pygame.K_RETURN:
                            # Gera código ao pressionar Enter
                            if self.input_text:
                                code = self.grid_to_pixel_code(canvas, grid_size)
                                self.generated_code = code.replace("{id}", self.input_text)
                                
                                # Salva no arquivo
                                self.save_sprite(self.input_text, canvas, grid_size)
                                
                        elif event.key == pygame.K_BACKSPACE:
                            self.input_text = self.input_text[:-1]
                        elif event.key == pygame.K_ESCAPE:
                            running = False
                        else:
                            # Adiciona caractere (alfanumérico e alguns especiais)
                            if len(self.input_text) < 30:
                                char = event.unicode
                                if char.isprintable():
                                    self.input_text += char
            
            # Renderização
            self.screen.fill(BLACK)
            
            # Título
            title = self.font_title.render("SPRITE SAVER", True, PURPLE)
            title_rect = title.get_rect(center=(REPORT_WIDTH // 2, 40))
            self.screen.blit(title, title_rect)
            
            # Linha decorativa
            pygame.draw.line(self.screen, GOLD, 
                           (PADDING, 80), 
                           (REPORT_WIDTH - PADDING, 80), 3)
            
            # Label do input
            label = self.font_normal.render("ID Number:", True, WHITE)
            self.screen.blit(label, (PADDING, 95))
            
            # Caixa de texto
            self.draw_text_box(120)
            
            # Instrução
            instruction = self.font_code.render("Press ENTER to generate code | ESC to close", True, LIGHT_GRAY)
            self.screen.blit(instruction, (PADDING, 170))
            
            # Label do código
            if self.generated_code:
                code_label = self.font_normal.render("Generated Pixel Projection:", True, WHITE)
                self.screen.blit(code_label, (PADDING, 200))
                
                # Área do código
                self.draw_code_area(230)
                
                # Info de salvamento
                save_info = self.font_code.render(f"Saved to: {self.save_file}", True, (100, 255, 100))
                self.screen.blit(save_info, (PADDING, REPORT_HEIGHT - 30))
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        return self.input_text, self.generated_code


if __name__ == "__main__":
    # Teste standalone
    pygame.init()
    
    # Cria um canvas de teste
    test_canvas = [[(0, 0, 0) for _ in range(16)] for _ in range(16)]
    # Desenha um padrão simples
    for i in range(8):
        test_canvas[i][i] = (255, 255, 255)
        test_canvas[i][15-i] = (255, 255, 255)
    
    manager = SavedIDManager()
    manager.run(test_canvas, 16)
