import pygame
import random
import Xlib.display
import os
import subprocess 

# Inicializar Pygame
pygame.init()

# ----------------------------------------------------------------------
# --- Configuración de la Pantalla: RESOLUCIÓN FIJA 1920x1080 ---
# ----------------------------------------------------------------------
display = Xlib.display.Display()
screen_width = 1920
screen_height = 1080 
# Usamos pygame.NOFRAME para una ventana sin bordes
screen = pygame.display.set_mode((screen_width, screen_height), pygame.NOFRAME) 

# Enviar la ventana al fondo automáticamente usando wmctrl
pygame.display.set_caption("Live Code Wallpaper")
os.environ['SDL_VIDEO_WINDOW_POS'] = "%d,%d" % (0, 0)
os.environ['SDL_VIDEO_X11_WMCLASS'] = "no-desktop" 

try:
    subprocess.run(["sleep", "0.5"]) 
    subprocess.run(["wmctrl", "-r", "Live Code Wallpaper", "-b", "add,below"])
except FileNotFoundError:
    print("ADVERTENCIA: 'wmctrl' no se encontró. Instálalo con 'sudo apt install wmctrl'.")

# --- AJUSTE DE POSICIÓN PARA EL DOCK DE UBUNTU ---
DOCK_WIDTH = 70 

# --- Colores y Definición de Sintaxis (Sigue igual) ---
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
YELLOW = (255, 255, 0)
MAGENTA = (255, 0, 255)
BLUE = (173, 216, 230)

SYNTAX_COLORS = {
    'keyword': (ORANGE, ['import', 'from', 'def', 'class', 'if', 'elif', 'else', 'for', 'while', 'in', 'is', 'not', 'and', 'or', 'return', 'yield', 'with', 'as', 'try', 'except', 'finally', 'pass', 'break', 'continue', 'async', 'await']),
    'builtin': (CYAN, ['print', 'len', 'range', 'int', 'str', 'float', 'list', 'dict', 'set', 'tuple', 'True', 'False', 'None']),
    'string_char': (YELLOW), 
    'comment_char': (MAGENTA),
    'number': (BLUE),
}

def get_token_color(word):
    if word.startswith('#'):
        return SYNTAX_COLORS['comment_char']
    for color, tokens in [SYNTAX_COLORS['keyword'], SYNTAX_COLORS['builtin']]:
        if word in tokens:
            return color
    if word.startswith("'") or word.startswith('"'):
        return SYNTAX_COLORS['string_char']
    if word.replace('.', '', 1).isdigit():
        return SYNTAX_COLORS['number']
    return GREEN 

# ----------------------------------------------------------------------
# --- Carga de la Imagen de Fondo (Logo de Python) ---
# ----------------------------------------------------------------------
BACKGROUND_IMAGE_PATH = 'background.jpg'

try:
    background_image_orig = pygame.image.load(BACKGROUND_IMAGE_PATH).convert_alpha()
    background_image = background_image_orig 
    
    # ⭐⭐ CLARIDAD TOTAL: Opacidad máxima (255) para que el logo se vea brillante.
    background_image.set_alpha(255) 
    has_background = True
    
    target_width = background_image.get_width()
    target_height = background_image.get_height()
    x_pos = (screen_width - target_width) // 2
    y_pos = (screen_height - target_height) // 2
    
except pygame.error as e:
    print(f"Advertencia: Error al cargar la imagen '{BACKGROUND_IMAGE_PATH}': {e}. Se usará un fondo negro.")
    has_background = False
except Exception as e:
    print(f"Error desconocido al cargar la imagen: {e}. Se usará un fondo negro.")
    has_background = False

# Fuente y Tiempos
font_size = 24 
font = pygame.font.Font(None, font_size)
change_speed = 75 

# ----------------------------------------------------------------------
# --- Contenido de Código y Inicialización (Sigue igual) ---
# ----------------------------------------------------------------------
python_code_snippets_col1 = [
    "import requests", "def fetch_data(url):", "  try:", "    response = requests.get(url)", 
    "    response.raise_for_status()", "    return response.json()", "  except Exception as e:", 
    "    print(f'Error: {e}')", "    return None", "URL = 'https://api.fake.dev/status'", "data = fetch_data(URL)",
]
python_code_snippets_col2 = [
    "from data_models import User", "class DatabaseConnector:", "  def __init__(self, db_name='app.db'):", 
    "    self.db = db_name", "    # Connect to the database here", "  def get_user_by_id(self, user_id):", 
    "    if user_id < 0:", "      return None", "    return User.query(user_id=1024)", 
    "for count in range(50):", "  print(f'Processing task: {count}')",
]
python_code_snippets_col3 = [
    "async def background_task(interval=10):", "  while True:", "    print('Running background job...')", 
    "    await asyncio.sleep(interval)", "my_config = {'mode': 'verbose', 'timeout': 30}", 
    "if my_config['mode'] == 'verbose':", "  pass # Keep monitoring", "assert type(interval) == int", 
    "PI_VALUE = 3.14159", "result = [x * 2 for x in range(15) if x % 3 == 0]",
]
all_code_snippets = [
    python_code_snippets_col1,
    python_code_snippets_col2,
    python_code_snippets_col3,
]

num_columns = 3
available_width = screen_width - DOCK_WIDTH 
column_width = available_width // num_columns

code_columns = []
for i in range(num_columns):
    code_columns.append([])
    for _ in range(screen_height // font_size + 5): 
        code_columns[i].append(random.choice(all_code_snippets[i]))

# ----------------------------------------------------------------------
# --- Bucle Principal del Fondo de Pantalla ---
# ----------------------------------------------------------------------
clock = pygame.time.Clock()
running = True
last_update_time = pygame.time.get_ticks()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    # 1. Lógica de Desplazamiento
    current_time = pygame.time.get_ticks()
    if current_time - last_update_time > change_speed:
        for i in range(num_columns):
            code_columns[i].pop(0) 
            code_columns[i].append(random.choice(all_code_snippets[i])) 
        last_update_time = current_time

    # 2. DIBUJAR EL FONDO (TRANSPARENCIA TOTAL)
    # ⭐⭐ CAMBIO CLAVE: Rellenar con negro SÓLO para "limpiar" el frame, y luego
    # volver a renderizar. Esto es un truco común para asegurar la transparencia en Pygame/Linux.
    screen.fill(BLACK) 
    
    # 3. Dibujar la Imagen de Fondo (100% de opacidad)
    if has_background:
        screen.blit(background_image, (x_pos, y_pos))

    # 4. Dibujar las Líneas Separadoras Verticales
    line_thickness = 2
    for i in range(1, num_columns):
        line_x = DOCK_WIDTH + (i * column_width)
        # Usamos un color verde oscuro para los separadores.
        pygame.draw.line(screen, (0, 100, 0), (line_x, 0), (line_x, screen_height), line_thickness) 

    # 5. Dibujar y Resaltar el Código
    for col_index, column_data in enumerate(code_columns):
        x_offset = DOCK_WIDTH + (col_index * column_width) 
        
        for line_index, line in enumerate(column_data):
            words = line.split(' ')
            current_x = x_offset + 10 
            
            for word_part in words:
                if not word_part:
                    current_x += font.size(' ')[0]
                    continue
                
                if '#' in word_part:
                    comment_start_index = word_part.find('#')
                    if comment_start_index > 0:
                        non_comment_part = word_part[:comment_start_index]
                        color = get_token_color(non_comment_part)
                        text_surface = font.render(non_comment_part, True, color)
                        screen.blit(text_surface, (current_x, line_index * font_size))
                        current_x += text_surface.get_width()
                    
                    comment_line = ' '.join(words[words.index(word_part):])
                    text_surface = font.render(comment_line, True, MAGENTA)
                    screen.blit(text_surface, (current_x + font.size(' ')[0], line_index * font_size))
                    break 

                color = get_token_color(word_part)
                text_surface = font.render(word_part, True, color)
                screen.blit(text_surface, (current_x, line_index * font_size))
                
                current_x += text_surface.get_width() + font.size(' ')[0]

    # Usamos .update() para refrescar la pantalla de manera eficiente.
    pygame.display.update() 
    clock.tick(60)

pygame.quit()
