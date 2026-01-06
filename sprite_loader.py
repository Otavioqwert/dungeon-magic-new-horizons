import json
import os
import pygame
from datetime import datetime


class SpriteLoader:
    """Carrega e renderiza sprites salvos pelo ID"""
    
    def __init__(self, save_file="saved_sprites.json"):
        self.save_file = save_file
        self.sprites = {}
        self.load_all_sprites()
    
    def load_all_sprites(self):
        """Carrega todos os sprites do arquivo JSON"""
        if os.path.exists(self.save_file):
            with open(self.save_file, 'r') as f:
                self.sprites = json.load(f)
            print(f"Carregados {len(self.sprites)} sprites de {self.save_file}")
        else:
            print(f"Arquivo {self.save_file} não encontrado. Nenhum sprite carregado.")
    
    def get_sprite(self, sprite_id):
        """Busca um sprite pelo ID"""
        if sprite_id in self.sprites:
            return self.sprites[sprite_id]
        else:
            print(f"Sprite '{sprite_id}' não encontrado!")
            return None
    
    def list_all_sprites(self):
        """Lista todos os IDs de sprites disponíveis"""
        if not self.sprites:
            print("Nenhum sprite salvo ainda.")
            return []
        
        print("\n=== SPRITES SALVOS ===")
        for sprite_id, data in self.sprites.items():
            timestamp = data.get('timestamp', 'N/A')
            grid_size = data.get('grid_size', 'N/A')
            print(f"ID: {sprite_id} | Grid: {grid_size}x{grid_size} | Salvo em: {timestamp}")
        print("=====================\n")
        
        return list(self.sprites.keys())
    
    def render_sprite(self, sprite_id, surface, position, cell_size=16):
        """Renderiza um sprite em uma surface pygame"""
        sprite_data = self.get_sprite(sprite_id)
        if not sprite_data:
            return False
        
        canvas = sprite_data['canvas']
        grid_size = sprite_data['grid_size']
        x_offset, y_offset = position
        
        # Renderiza cada célula
        for row_idx, row in enumerate(canvas):
            for col_idx, cell in enumerate(row):
                color = tuple(cell)  # Converte lista para tupla RGB
                if color != (0, 0, 0):  # Pula células pretas (transparentes)
                    x = x_offset + col_idx * cell_size
                    y = y_offset + row_idx * cell_size
                    pygame.draw.rect(surface, color, (x, y, cell_size, cell_size))
        
        return True
    
    def get_sprite_surface(self, sprite_id, cell_size=16, transparent_black=True):
        """Cria uma surface pygame do sprite"""
        sprite_data = self.get_sprite(sprite_id)
        if not sprite_data:
            return None
        
        canvas = sprite_data['canvas']
        grid_size = sprite_data['grid_size']
        
        # Cria surface
        width = grid_size * cell_size
        height = grid_size * cell_size
        
        if transparent_black:
            surface = pygame.Surface((width, height), pygame.SRCALPHA)
            surface.fill((0, 0, 0, 0))  # Transparente
        else:
            surface = pygame.Surface((width, height))
            surface.fill((0, 0, 0))  # Preto sólido
        
        # Desenha sprite
        for row_idx, row in enumerate(canvas):
            for col_idx, cell in enumerate(row):
                color = tuple(cell)
                if not transparent_black or color != (0, 0, 0):
                    x = col_idx * cell_size
                    y = row_idx * cell_size
                    pygame.draw.rect(surface, color, (x, y, cell_size, cell_size))
        
        return surface
    
    def export_sprite_code(self, sprite_id):
        """Exporta o código Python do sprite"""
        sprite_data = self.get_sprite(sprite_id)
        if not sprite_data:
            return None
        
        canvas = sprite_data['canvas']
        grid_size = sprite_data['grid_size']
        cell_size = 16
        
        # Gera código
        code_lines = [
            f"# Sprite: {sprite_id}",
            f"# Grid: {grid_size}x{grid_size}",
            f"# Timestamp: {sprite_data.get('timestamp', 'N/A')}",
            "",
            f'SPRITE_{sprite_id.upper().replace("-", "_")} = {{',
            f'    "id": "{sprite_id}",',
            f'    "grid_size": {grid_size},',
            f'    "cell_size": {cell_size},',
            '    "pixels": ['
        ]
        
        # Adiciona pixels brancos
        pixels = []
        for row_idx, row in enumerate(canvas):
            for col_idx, cell in enumerate(row):
                if cell == [255, 255, 255]:  # Branco
                    x = col_idx * cell_size
                    y = row_idx * cell_size
                    pixels.append(f'        {{"x": {x}, "y": {y}, "w": {cell_size}, "h": {cell_size}}}')
        
        code_lines.append(',\n'.join(pixels))
        code_lines.extend([
            "    ]",
            "}"
        ])
        
        return '\n'.join(code_lines)


# ==========================
# EXEMPLO DE USO
# ==========================

if __name__ == "__main__":
    # Inicializa pygame para testes
    pygame.init()
    
    # Cria loader
    loader = SpriteLoader()
    
    # Lista todos os sprites
    loader.list_all_sprites()
    
    # Exemplo: Buscar sprite por ID
    sprite_id = input("\nDigite o ID do sprite para visualizar (ou Enter para pular): ")
    
    if sprite_id:
        sprite_data = loader.get_sprite(sprite_id)
        
        if sprite_data:
            print(f"\nSprite '{sprite_id}' encontrado!")
            print(f"Grid: {sprite_data['grid_size']}x{sprite_data['grid_size']}")
            print(f"Salvo em: {sprite_data.get('timestamp', 'N/A')}")
            
            # Exporta código
            code = loader.export_sprite_code(sprite_id)
            if code:
                print("\n=== CÓDIGO EXPORTADO ===")
                print(code)
                print("========================\n")
            
            # Cria janela para visualização
            print("Abrindo preview do sprite...")
            screen = pygame.display.set_mode((400, 400))
            pygame.display.set_caption(f"Preview: {sprite_id}")
            
            # Renderiza sprite
            surface = loader.get_sprite_surface(sprite_id, cell_size=20)
            if surface:
                running = True
                clock = pygame.time.Clock()
                
                while running:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                            running = False
                    
                    screen.fill((40, 40, 40))
                    screen.blit(surface, (50, 50))
                    
                    pygame.display.flip()
                    clock.tick(60)
            
            pygame.quit()
    
    print("\nLoader finalizado.")
