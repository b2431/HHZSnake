import pygame
import random
from button import Button
import sys
import datetime
from game_modes import Game_Modes

#Server URLs für Scoreboard
url_set = "http://localhost:8000/submit-score"
url_get = "http://localhost:8000/scoreboard"

#Spielfeld- und Menügrößen
grid_width = 25 
grid_height = 25 #30
cell_size = 25 #20
screen_width = grid_width * cell_size
screen_height = grid_height * cell_size
half_screen_width = int(screen_width / 2)
half_screen_height = int(screen_height / 2)

menu_grid_width = 40
menu_grid_height = 30
menu_cell_size = 20
menu_screen_width = menu_grid_width *menu_cell_size
menu_screen_height =menu_grid_height *menu_cell_size
half_menu_screen_width = int(menu_screen_width/2)
half_menu_screen_height = int(menu_screen_height/2)


#Farben
white = (255, 255, 255)
black = (0, 0, 0) 
green = (0, 200, 0)
red = "#cf1b2a"
dark_red = "#ad1522"
grey = (100, 100, 100)
very_dark_grey = "#303030" 
dark_grey= "#424141" 
blue = "#0d5ad6"
light_blue = "#1b6df2"
yellow = "#f2c01f"
light_yellow = "#fcc426"
light_green = (170, 215, 81)
dark_green = (162, 209, 73)
very_dark_green = (0, 100, 0)
very_very_dark_green = (0, 50, 0)
pink = "#f059d4"
dark_pink = "#f041d0"
orange = "#eb9c57"
dark_orange = "#e88e3f" #e68530

#Farbauswahl
snake_color_options = (
    (light_blue,blue, "Blue"), 
    (red, dark_red, "Red"), 
    (light_yellow,yellow, "Yellow"), 
    (pink, dark_pink, "Pink")
)
cell_color_options = (
    (light_green, dark_green, "Green"),
    (dark_grey, very_dark_grey, "Black"),
    (orange, dark_orange, "Orange")
)
current_snake_color = 0
current_cell_color = 0



pygame.init()
pygame.font.init()
pygame.mixer.init()
score_sound = pygame.mixer.Sound('01_Codes/score_sound.mp3')  # Sounddatei
screen = pygame.display.set_mode((menu_screen_width, menu_screen_height))
pygame.display.set_caption("HHZ Snake")
clock = pygame.time.Clock()
font = pygame.font.Font(None, int(cell_size * 2))
big_button_font = pygame.font.Font(None, int(cell_size * 5))
mid_button_font = pygame.font.Font(None, int(cell_size * 3))

#liste mit den Vektoren (oben, rechts, unten, links)
DIRECTIONS = [(0, -1), (1, 0), (0, 1), (-1, 0)]

#allgemeiner Score
score = 0

#Anpassungen
snake_color_head = snake_color_options[current_snake_color][0]
snake_color = snake_color_options[current_snake_color][1]
snake_face = True
cell_color1 = cell_color_options[current_cell_color][1]
cell_color2 = cell_color_options[current_cell_color][0]
wall_color = grey

sound_on = True
music_on = False

#game options
speed_up = False
start_speed = 7
number_of_apples = 2
always_growing = False #nicht mit in settings packen
#game modes
no_border_mode = False
extra_walls_mode = False
inverted_mode = False
snake_bot_mode = False
labyrinth_mode = False

ranked_game = False


def name_insert_menu():
    global name
    input_active = True
    name = ""
    input_option = pygame.Rect(250, 250, 300, 50)
    show_name = False
    input_font = pygame.font.Font(None, 36)
    title_font = pygame.font.Font(None, int(cell_size * 4))
    #Variablen um Zustände der Schlangen Teile zu speichern
    bs1, bs2, ys1, ys2 = initalize_background_snakes()
    bs1_dir, bs2_dir = 2,2 #runter
    ys1_dir, ys2_dir = 0,0 #hoch
    bs1_offset, bs2_offset, ys1_offset, ys2_offset = 0,0,0,0

    while input_active:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if input_option.collidepoint(event.pos):
                    show_name = True
                else:
                    show_name = False
            elif event.type == pygame.KEYDOWN:
                if show_name:
                    if event.key == pygame.K_RETURN:
                        input_active = False
                    elif event.key == pygame.K_BACKSPACE:
                        name = name[:-1]
                    else:
                        if len(name) < 15:
         
                            name += event.unicode
        #screen.blit(background_name, (0, 0))

        #Schlangen aktuallisieren
        draw_start_background(screen, bs1, bs2, ys1, ys2)
        bs1, bs1_dir, bs1_offset = animate_background_snakes(bs1,(4,3),(4, 26),(35, 26), (35, 3), bs1_dir, False, bs1_offset)
        ys2, ys2_dir, ys2_offset = animate_background_snakes(ys2,(4,3),(4, 26),(35, 26), (35, 3), ys2_dir, False, ys2_offset)
        
        bs2, bs2_dir, bs2_offset = animate_background_snakes(bs2,(5,4),(5, 25), (34, 25), (34, 4), bs2_dir, True, bs2_offset)
        ys1, ys1_dir, ys1_offset = animate_background_snakes(ys1,(5,4),(5, 25), (34, 25), (34, 4), ys1_dir, True, ys1_offset)

        #Namesfeld und Titel HHZ-Snake anzeigen
        name_text = input_font.render("Name: " + name, True, pygame.Color('black'))
        title_text = title_font.render("HHZ-Snake", True, pygame.Color('black'))
        pygame.draw.rect(screen, pygame.Color('lightgreen'), input_option)
        screen.blit(name_text, (input_option.x + 5, input_option.y + 10))
        screen.blit(title_text, (input_option.x -30, input_option.y - 90))
        if show_name:
            pygame.draw.rect(screen, pygame.Color('darkblue'), input_option, 2)
        pygame.display.flip()
        clock.tick(15)

def initalize_background_snakes():
    #blue snake und yellow snake bestehen jeweils aus 2 Teilen (seperaten Schlangen)
    blue_snake_part1 = []
    blue_snake_part2 = []
    yellow_snake_part1 = []
    yellow_snake_part2 = []

    #blue snake
    for y in range (menu_grid_height -5, 2, -1):
        blue_snake_part1.append((4,y))
        if y > 3: blue_snake_part2.append((5,y))
    for x in range (5, menu_grid_width -15):
        blue_snake_part1.append((x,3))
        if x > 5: blue_snake_part2.append((x,4))
    
    #yellow snake, (gespiegelt)
    for y in range(4, menu_grid_height-3):
        if y < menu_grid_height-4: yellow_snake_part1.append((menu_grid_width -6, y))
        yellow_snake_part2.append((menu_grid_width -5, y))
    for x in range (menu_grid_width -6, 15, -1):
        if x < menu_grid_width -6: yellow_snake_part1.append((x, menu_grid_height -5))
        yellow_snake_part2.append((x, menu_grid_height -4))
    
    #Schlangen  mit richtiger reihenfolge der Körperteile in Startposition zurückgeben
    return blue_snake_part1,  blue_snake_part2, yellow_snake_part1, yellow_snake_part2 

def animate_background_snakes(snake_part, top_left, bottom_left, bottom_right, top_right, dir, bottom, offset):
    #Bewegung grundsätzlich nach gleichem Prinzip wie alle Schlangen
    head_x, head_y = snake_part[0]

    #wenn bestimmte Position erreicht dann Richtung ändern
    #unterer Teil der Schlange erreicht die Position 2 Frames vorher, dh offset eibauen bei Ecken
    if (head_x, head_y) == top_left: 
        if not dir == 2: offset = 2
        dir = 2 #runter
    elif (head_x, head_y) == bottom_left: 
        if not dir == 1: offset = 2
        dir = 1 #rechts
    elif (head_x, head_y) == bottom_right: 
        if not dir == 0: offset = 2
        dir = 0 #hoch
    elif (head_x, head_y) == top_right: 
        if not dir == 3: offset = 2
        dir = 3 #links
    else: offset = 0#keine direction veränderung

    if not bottom: offset = 0 #offset nicht bei oberem Teil

    dx, dy = DIRECTIONS[dir]
    if offset == 0:
        new_head = (head_x + dx, head_y + dy)
        snake_part.insert(0, new_head)
        snake_part.pop()
    else:  
        offset -= 1
    
    return snake_part, dir, offset

#Hintergrund zeichnen
def draw_start_background(screen, bs1, bs2, ys1, ys2):
    background_color = black
    for x in range(menu_grid_width):
            for y in range(menu_grid_height):
                rect = pygame.Rect(x * menu_cell_size, y * menu_cell_size, menu_cell_size, menu_cell_size)

                if (x,y) in bs1: 
                    background_color = blue
                    if (x,y) == bs1[2]: background_color = black
                elif (x,y) in bs2: 
                    background_color = blue
                elif (x,y) in ys1: 
                    background_color = yellow
                elif (x,y) in ys2: 
                    background_color = yellow
                    if (x,y) == ys2[2]: background_color = black
                else: 
                    if y %2 == 0: background_color = dark_green
                    else: background_color = light_green
                    #background_color = white

                pygame.draw.rect(screen, background_color, rect)

#Menü für Spielmodi
def game_modes_menu():
    global no_border_mode, extra_walls_mode, inverted_mode, snake_bot_mode, labyrinth_mode

    title_text_surface = mid_button_font.render("Game Modes", None, "White")
    title_text_rect = title_text_surface.get_rect(center= (half_menu_screen_width, 50))

    running = True
    while running:
        #screen.blit(background_name, (0, 0))
        draw_backgroud_pattern(screen, cell_color1, cell_color2)
        screen.blit(title_text_surface, title_text_rect)

        #Buttons für das Menü Spielmodi
        back_button = Button(None, (100, 550), "Back", font, white, green)
        no_border_button = Button(None, (half_menu_screen_width, 120), f"No Border", font, green if no_border_mode else grey, None)
        extra_walls_button = Button(None, (half_menu_screen_width, 190), f"Extra Walls", font, green if extra_walls_mode else grey, None)
        inverted_button = Button(None, (half_menu_screen_width, 260), f"Inverted", font, green if inverted_mode else grey, None)
        bot_button = Button(None, (half_menu_screen_width, 330), f"Snake Bot", font, green if snake_bot_mode else grey, None)
        labyrinth_button = Button(None, (half_menu_screen_width, 400), f"Labyrinth", font, green if labyrinth_mode else grey, None)

        start_game_button = Button(None, (half_menu_screen_width, 500), f"Start Game", mid_button_font, grey, green)

        #Buttons aktualisieren und zeichnen
        for button in [back_button, no_border_button, extra_walls_button, inverted_button, bot_button, labyrinth_button, start_game_button]:
            button.changeColor(pygame.mouse.get_pos())
            button.update(screen, black)
            pygame.draw.rect(screen, white, button.rect, 2)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_button.checkForInput(pygame.mouse.get_pos()):
                    running = False
                #ein und aus Schalten der Modis mit den Buttons, und Logik um zu steuern welche Modis sich nicht kombinieren lassen
                elif no_border_button.checkForInput(pygame.mouse.get_pos()):
                    if no_border_mode == False:
                        no_border_mode = True
                        labyrinth_mode =False #no border Modus lässt sich nicht mit Labyrinth Modus kombinieren
                        #lässt sich auch nicht mit der kombi schlangen ki und extra walls kombinieren
                        if snake_bot_mode == extra_walls_mode == True: snake_bot_mode = False
                    else: no_border_mode = False
                elif extra_walls_button.checkForInput(pygame.mouse.get_pos()):
                    if extra_walls_mode == False:
                        extra_walls_mode = True
                        labyrinth_mode =False
                        if no_border_mode == snake_bot_mode == True: no_border_mode = False
                    else: extra_walls_mode = False
                elif inverted_button.checkForInput(pygame.mouse.get_pos()):
                    if inverted_mode == False: inverted_mode = True
                    else: inverted_mode = False
                elif bot_button.checkForInput(pygame.mouse.get_pos()):
                    if snake_bot_mode == False:
                        snake_bot_mode = True
                        labyrinth_mode = False
                        if extra_walls_mode == no_border_mode == True: extra_walls_mode = False
                    else: snake_bot_mode = False
                elif labyrinth_button.checkForInput(pygame.mouse.get_pos()):
                    if labyrinth_mode == False:
                        labyrinth_mode = True
                        no_border_mode = extra_walls_mode = snake_bot_mode = False
                    else: labyrinth_mode = False
                elif start_game_button.checkForInput(pygame.mouse.get_pos()):
                    main()#spiel starten


        clock.tick(30)

#Menü Settings Einstellungen
def settings_menu():
    global sound_on, music_on, speed_up, start_speed, number_of_apples, snake_face
    global current_snake_color, snake_color_head, snake_color
    global current_cell_color, cell_color1, cell_color2, wall_color

    speed_options = [5, 7, 10, 12 , 15]
    apple_options = [1, 2, 3, 4, 5]

    audio_text_surface = font.render("Audio Settings", None, "White")
    audio_text_rect = audio_text_surface.get_rect(center= (half_menu_screen_width, 50))

    gameoptions_text_surface = font.render("Game Options", None, "White")
    gameoptions_text_rect = gameoptions_text_surface.get_rect(center=(half_menu_screen_width, 190))

    customization_text_surface = font.render("Customization", None, "White")
    customization_text_rect = customization_text_surface.get_rect(center= (half_menu_screen_width, 380))


    running = True
    while running:
        #screen.blit(background_name, (0, 0))
        draw_backgroud_pattern(screen, cell_color1, cell_color2)

        

        back_button = Button(None, (100,550), "Back", font, white, green)

        sound_button = Button(None, (half_menu_screen_width, 90), f"Sound: {'On' if sound_on else 'Off'}", font, white, green)
        music_button = Button(None, (half_menu_screen_width, 140), f"Music: {'On' if music_on else 'Off'}", font, white, green)

        speed_button = Button(None, (half_menu_screen_width, 230), f"Speed-Up: {'On' if speed_up else 'Off'}", font, white, green)
        start_speed_button = Button(None, (half_menu_screen_width, 280), f"Start-Speed: {start_speed}", font, white, green)
        apples_button = Button(None, (half_menu_screen_width, 330), f"Apples: {number_of_apples}", font, white, green)

        snake_face_button = Button(None, (half_menu_screen_width, 420), f"Snake Face:{'On' if snake_face else 'Off'}", font, white, green)
        snake_color_button = Button(None, (half_menu_screen_width, 470), f"Snake color: {snake_color_options[current_snake_color][2]}", font, snake_color_options[current_snake_color][1], None)
        cell_color_button = Button(None, (half_menu_screen_width, 520), f"Background color: {cell_color_options[current_cell_color][2]}", font, cell_color_options[current_cell_color][1], None)
        
        
        for button in [back_button, sound_button, speed_button, start_speed_button, apples_button, snake_color_button, cell_color_button, snake_face_button, music_button]:
            button.changeColor(pygame.mouse.get_pos())
            button.update(screen, black)
            pygame.draw.rect(screen, white, button.rect, 2)
        
        screen.blit(audio_text_surface, audio_text_rect)
        screen.blit(gameoptions_text_surface, gameoptions_text_rect)
        screen.blit(customization_text_surface, customization_text_rect)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if back_button.checkForInput(pygame.mouse.get_pos()):
                    running = False

                elif sound_button.checkForInput(pygame.mouse.get_pos()):
                    sound_on = not sound_on
                    if sound_on:
                        pygame.mixer.unpause()
                    else:
                        pygame.mixer.pause()
                        score_sound.stop()  # Score-Sound sofort stoppen

                elif speed_button.checkForInput(pygame.mouse.get_pos()):
                    speed_up = not speed_up
                elif start_speed_button.checkForInput(pygame.mouse.get_pos()):
                    index = speed_options.index(start_speed)
                    start_speed = speed_options[(index + 1) % len(speed_options)]
                elif apples_button.checkForInput(pygame.mouse.get_pos()):
                    index = apple_options.index(number_of_apples)
                    number_of_apples = apple_options[(index + 1) % len(apple_options)]

                elif snake_color_button.checkForInput(pygame.mouse.get_pos()):
                    current_snake_color = (current_snake_color +1)%len(snake_color_options)
                    snake_color_head = snake_color_options[current_snake_color][0]
                    snake_color = snake_color_options[current_snake_color][1]
                elif cell_color_button.checkForInput(pygame.mouse.get_pos()):
                    current_cell_color = (current_cell_color +1)%len(cell_color_options)
                    cell_color1 = cell_color_options[current_cell_color][1]
                    cell_color2 = cell_color_options[current_cell_color][0]
                    if cell_color_options[current_cell_color][2] == "Black": wall_color = black
                    else: wall_color = grey
                
                elif snake_face_button.checkForInput(pygame.mouse.get_pos()):
                    snake_face = not snake_face
                
                elif music_button.checkForInput(pygame.mouse.get_pos()):
                    music_on = not music_on


def draw_backgroud_pattern(surface, color1, color2):
    for x in range(menu_grid_width):
        for y in range(menu_grid_height):
            rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)
            if (x + y) % 2 == 0:
                background_color = color1
            else:
                background_color = color2
            pygame.draw.rect(surface, background_color, rect)
#Hauptmenü
def start_menu():
    global ranked_game
    screen = pygame.display.set_mode((menu_screen_width, menu_screen_height))
    #screen.blit(backgground_image, (0, 0)) (herausgenommen weil bereits in while menu_running Schleife)
    #pygame.mixer.music.load("background_music.mp3")   (müssen erst passende Musik aussuchen und hochladen)
    #pygame.mixer.music.set_volume(0.7)
    #pygame.mixer.music.play(100)
    # Hintergrundbild als Surface erzeugen
    
    menu_running = True
    while menu_running:
        #screen.fill(black) herausgenommen weil wir das Muster als Hintergrundbild haben
        # Start-Button
        draw_backgroud_pattern(screen, cell_color1, cell_color2)

        start_button = Button(None, (half_menu_screen_width, half_menu_screen_height - 70), "      Ranked      ", big_button_font, white, green)
        leaderboard_button = Button(None, (half_menu_screen_width, half_menu_screen_height + 50), " Leaderboard ", big_button_font, white, green)
        gamemodes_button = Button(None, (half_menu_screen_width, half_menu_screen_height + 170), "Custom Game", big_button_font, white, green)
        settings_button = Button(None, (730, 30), "Settings", font, white, green)
        
        for button in [start_button, leaderboard_button, gamemodes_button, settings_button]:
            button.changeColor(pygame.mouse.get_pos())
            button.update(screen, black)
            pygame.draw.rect(screen, white, button.rect, 2)

        pygame.display.update()  # Bildschirm aktualisieren

        # Ereignisse abfragen
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if start_button.rect.collidepoint(event.pos):  # Prüfen, ob der Start-Button geklickt wurde
                    #pygame.mixer.music.stop()
                    ranked_game = True
                    menu_running = False
                elif leaderboard_button.rect.collidepoint(event.pos):
                    #pygame.mixer.music.stop()
                    show_leaderboard()
                elif gamemodes_button.rect.collidepoint(event.pos):
                    #pygame.mixer.music.stop()
                    game_modes_menu()
                elif settings_button.rect.collidepoint(event.pos):
                    settings_menu()

#platziert einen Apfel zufällig im Spielfeld
def place_apple():
    global grid
    found = False
    while found == False:
        x = random.randint(0, grid_width -1)
        y = random.randint(0, grid_height -1)
        if grid [x][y] == 0: 
            grid [x][y] = 3
            found = True

#prüft ob bestimmte Anzahl an Äpfel im Spielfeld und gleicht defiziete aus
def apple_control(num_apples): 
    count_apples = 0
    for x in range (grid_height):
        for y in range (grid_height):
            if grid[x][y] == 3: count_apples +=1
    for x in range (num_apples - count_apples):
        place_apple()

#pygame.mixer.init()
#eating_sound = pygame.mixer.Sound("eat.wav")
#Datei müssen wir noch hochladen
#def play_eating_sound(volume=0.5):
    #eating_sound.set_volume(volume)
    #eating_sound.play(1)

#Scoreboard Logik
def send_score(name, points):
    correct_format = {"name": name, "points": points}
    response = requests.post(url_set, data=correct_format)
    print(f"Status Code: {response.status_code}, Antwort: {response.text}")

def get_scoreboard():
    response = requests.get(url_get, timeout=1)#wenn es Probleme gibt, dann Timeout auf 3+ Sekunden setzen

    if response.status_code == 200:
        if not response.text.strip():
            print("empty")
            return []

        scores = []
        for line in response.text.splitlines():
            name, points = line.split(':')
            scores.append({"name": name, "points": int(points)})
        return scores

    else:
        print("Error with Scoreboard")
        return []

#Anzeige des aktuellen Scores    
def score_display():
    text = font.render(f"Score: {score}", True, white)
    text_width = text.get_width()
    screen.blit(text, ((int(screen_width / 2) - int(text_width / 2), 30)) ) # Text etwas weiter unten

#Initialisieren der Schlangen und des Spielfelds
def start_game():
    global snake, grid, direction, snake_bot, snake_bot_direction
    #Snake als liste von Koordinaten -> jede Koordinate ein Körperteil
    snake = [(grid_width // 2, grid_height // 2)] #spawned in der mitte
    direction = 1 # Start nach rechts
    #2d Array mit 0 gefüllt -> jedes Element im Array eine Zelle des Spielfelds
    grid = []
    for x in range (grid_width):
        vertical_row = []
        grid.append(vertical_row)
        for y in range (grid_height):
            vertical_row.append(0)

    snake_bot = [(1, grid_height //2)]
    snake_bot_direction = 1

#Game Over Bildschirm
def game_over_screen():
    global score, ranked_game
    pygame.mixer.music.stop()  # Musik stoppen, wenn das Spiel vorbei ist
    score_anzeige = score
    if ranked_game: 
        try: send_score(name, score) #score an Server schicken
        except: print("Server offline")
    score = 0  # Score zurücksetzen
    screen = pygame.display.set_mode((menu_screen_width, menu_screen_height))
    
    draw_backgroud_pattern(screen, cell_color1, cell_color2)    

    restart_button = Button(None, (half_menu_screen_width, half_screen_height), " Restart (R)", big_button_font, white, black)
    quit_button = Button(None, (half_menu_screen_width, half_screen_height + 100), " Quit (Q)", big_button_font, white, black)
    menu_button = Button(None, (half_menu_screen_width, half_screen_height + 200), " Menu (M)", big_button_font, white, black)

    running = True  # <-- HIER setzen!
    while running:
        
        
         # Game Over Text zeichnen
        game_over_font = pygame.font.Font(None, int(cell_size * 6))
        game_over_text = game_over_font.render("Game Over!", True, dark_red)
        game_over_rect = game_over_text.get_rect(center=(half_menu_screen_width, half_menu_screen_height - 180))
        screen.blit(game_over_text, game_over_rect)
        
         # Score anzeigen
        score_font = pygame.font.Font(None, int(cell_size * 3))
        score_text = score_font.render(f"Score: {score_anzeige}", True, white)
        score_rect = score_text.get_rect(center=(half_menu_screen_width, half_menu_screen_height - 80))
        screen.blit(score_text, score_rect)

        if restart_button.rect.collidepoint(pygame.mouse.get_pos()):
            restart_color = black
        else:
            restart_color = dark_red
        restart_button.update(screen, restart_color)
        pygame.draw.rect(screen, white, restart_button.rect, 2)

        if quit_button.rect.collidepoint(pygame.mouse.get_pos()):
            quit_color = black
        else:
            quit_color = dark_red
        quit_button.update(screen, quit_color)
        pygame.draw.rect(screen, white, quit_button.rect, 2)

        if menu_button.rect.collidepoint(pygame.mouse.get_pos()):
            menu_color = black
        else:
            menu_color = dark_red
        menu_button.update(screen, menu_color)
        pygame.draw.rect(screen, white, menu_button.rect, 2)

        pygame.display.flip()  # Bildschirm aktualisieren


        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    main()
                elif event.key == pygame.K_q: 
                    running = False
                elif event.key == pygame.K_m:
                    ranked_game = False #reset 
                    start_menu()
                    main()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if restart_button.checkForInput(event.pos):
                    main()
                elif quit_button.checkForInput(event.pos):
                    running = False
                elif menu_button.checkForInput(event.pos):
                    ranked_game = False
                    start_menu()
                    main()

#Geschwindigkeit der Schlange
def speed_manager(enabled, start_speed):
    if enabled == True: return len(snake)//2 +start_speed
    else: return start_speed

#Zeichnet das Spielfeld und alle weiteren Objekte
def draw_game():
    for x in range(grid_width):
        for y in range(grid_height):
            rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)
            # Hintergrundfarbe basierend auf Kästchenposition
            if (x + y) % 2 == 0:
                background_color = cell_color1
            else:
                background_color = cell_color2
            # Hintergrund zeichnen
            pygame.draw.rect(screen, background_color, rect)

            # Spielfeldinhalte zeichnen
            if grid[x][y] == 1:
                if (x, y) == snake[0]:  # Kopf ist das erste Element in der Liste
                    pygame.draw.rect(screen, snake_color_head, rect)  
                    if snake_face == True:
                        eye_radius = cell_size // 7  # Augenradius
                        offset_X = cell_size // 4  # X-Position für die Augen
                        offset_Y = cell_size // 4  # Y-Position für die Augen
                        pygame.draw.circle(screen,black, (rect.x + offset_X, rect.y + offset_Y),eye_radius)
                        pygame.draw.circle(screen, black, (rect.x + cell_size - offset_X, rect.y + offset_Y), eye_radius)           
                        #Mund(kleiner Halbkreis)
                        mouth_rect = pygame.Rect(rect.x + cell_size//4, rect.y + cell_size//2, cell_size//2, cell_size//4) #Mundbereich
                        pygame.draw.arc(screen, black, mouth_rect, 3.14, 0, 2)
                else: pygame.draw.rect(screen, snake_color, rect)
            elif grid[x][y] == 2:
                pygame.draw.rect(screen, wall_color, rect)# Wand
            elif grid[x][y] == 3:
                # Apfel als Kreis zeichnen
                center_x = (x + 0.5) * cell_size  # Mittelpunkt X-Richtung
                center_y = (y + 0.5) * cell_size  # Mittelpunkt der Y-Richtung
                radius = cell_size // 2 - 1  # Radius des Kreises (leicht kleiner als die Zelle)
                pygame.draw.circle(screen, red, (int(center_x), int(center_y)), radius)
            elif grid[x][y] == 5:
                if (x, y) == snake_bot[0]: pygame.draw.rect(screen, yellow, rect)
                else: pygame.draw.rect(screen, light_yellow, rect)
            elif grid[x][y] == 10: pygame.draw.rect(screen, white, rect)


#Automatische Rotation im Ranked-Modus
def ranked_mode_rotation(intervall):
    global no_border_mode, extra_walls_mode, inverted_mode, snake_bot_mode, labyrinth_mode
    refrerence_time = datetime.datetime(2025, 1, 1, 0, 0, 0) #arbiträrer Zeitpunkt zm Vergleichen
    current_time = datetime.datetime.now() #Zeitpunkt jetzt
    #Vergangene Stunden ausrechnen und in Bezug zum Stunden Intervall setzen
    dif = current_time - refrerence_time 
    hours_passed = (dif.total_seconds()//3600) //intervall 
    #rotation
    if hours_passed % 3 == 0: 
        no_border_mode = True
        extra_walls_mode = inverted_mode = snake_bot_mode = labyrinth_mode = False
    elif hours_passed %3 == 1: 
        extra_walls_mode = True
        no_border_mode = inverted_mode = snake_bot_mode = labyrinth_mode = False
    elif hours_passed %3 == 2: 
        snake_bot_mode = True
        no_border_mode = inverted_mode = extra_walls_mode = labyrinth_mode = False

#Hauptspiel
def main():
    global direction, snake_bot, snake_bot_direction, score, snake, always_growing
    #lokal variablen um nicht die globalen Einstellungen durcheinander zu bringen
    number_of_apples_lokal = number_of_apples
    start_speed_lokal = start_speed
    speed_up_lokal = speed_up
    always_growing = False
    
     # Musik laden und abspielen (nur einmal starten)
    if music_on:
        pygame.mixer.music.load("01_Codes/background_music.mp3")
        pygame.mixer.music.set_volume(0.7)
        pygame.mixer.music.play(-1)  # -1 = Endlosschleife

    #grundlegende Variablen initialisieren
    start_game()
    gamemode = Game_Modes(grid, grid_width, grid_height, DIRECTIONS)
    
    #modifikationen des Ranked Modus steuern
    if ranked_game == True: 
        ranked_mode_rotation(1)
        if no_border_mode == True:
            speed_up_lokal = True
            number_of_apples_lokal = 1
            start_speed_lokal = 7
        elif extra_walls_mode == True:
            speed_up_lokal = False
            number_of_apples_lokal = 1
            start_speed_lokal = 7
        elif snake_bot_mode == True:
            speed_up_lokal = False
            number_of_apples_lokal = 2
            start_speed_lokal = 8

    #Modifikationen anwenden
    if no_border_mode == False: gamemode.create_border()
    if extra_walls_mode: gamemode.extra_walls(4)
    if labyrinth_mode:
        number_of_apples_lokal = 0
        snake = [(1,0)]
        start_speed_lokal = 5
        always_growing = True
        direction = 2
        gamemode.create_labyrinth()
    

    game = True
    screen = pygame.display.set_mode((screen_width, screen_height))
    while game:
        screen.fill(white)
        direction_changed = False # nur eine richtungsänderung pro frame
        speed = speed_manager(speed_up_lokal, start_speed_lokal) #speed ermitteln
        apple_control(number_of_apples_lokal)#kontrollieren wie viele Äpfel jederzeit auf dem Spielfeld sein müssen
        
        #Steuerung
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game = False
            elif event.type == pygame.KEYDOWN and not direction_changed:
                if not inverted_mode:
                    if (event.key == pygame.K_UP or event.key== pygame.K_w) and direction != 2:
                        direction = 0
                        direction_changed = True
                    elif (event.key == pygame.K_RIGHT or event.key== pygame.K_d) and direction != 3:
                        direction = 1
                        direction_changed = True
                    elif (event.key == pygame.K_DOWN or event.key == pygame.K_s) and direction != 0:
                        direction = 2
                        direction_changed = True
                    elif (event.key == pygame.K_LEFT or event.key == pygame.K_a) and direction != 1:
                        direction = 3
                        direction_changed = True
                else:
                    if (event.key == pygame.K_UP or event.key == pygame.K_w) and direction != 0:
                        direction = 2
                        direction_changed = True
                    elif (event.key == pygame.K_RIGHT or event.key == pygame.K_d) and direction != 1:
                        direction = 3
                        direction_changed = True
                    elif (event.key == pygame.K_DOWN or event.key == pygame.K_s) and direction != 2:
                        direction = 0
                        direction_changed = True
                    elif (event.key == pygame.K_LEFT or event.key == pygame.K_a) and direction != 3:
                        direction = 1
                        direction_changed = True

        #Bewegugslogik der Schlange 
        #Schlange wächst nach oben hin -> jedes neue Element wird an Kopf gesetzt und wird der neue Kopf
        #Bewegug kommt dadurch zu stande dass jedes Frame die Schlange um einen Kopf wächst und der ehemalige Kopf (bzw bei schon gewachsener Schlange das unterste Element) gelöscht wird
        #Außer wenn ein Apfel davor gegessen wurde dann wird nichts gelöscht (-> wächst um ein Element)
        head_x, head_y = snake[0]
        dx, dy = DIRECTIONS[direction]
        new_head = (((head_x + dx)%grid_width), ((head_y + dy)%grid_height))

        if grid[new_head[0]][new_head[1]] in (1, 2, 5): #checken auf Kollisionen mit sich selbts, wand, oder anderer Schlange
            game_over_screen()
            game = False
        else:
            snake.insert(0, new_head)
            
            if grid[new_head[0]][new_head[1]] in (3,4): #kollision mit Apfel oder unsichbarem checkpoint
                if sound_on:
                    score_sound.play()
                score +=1
            elif grid[new_head[0]][new_head[1]] == 10: #kollision mit ziel block im labyrinth Modus
                score +=1
                main()
            elif always_growing == False: 
                tail_x, tail_y = snake.pop()
                grid[tail_x][tail_y] = 0
                
            grid[new_head[0]][new_head[1]] = 1 #kopf der Schlange weiterbewegen

        #aktuallisieren der ki Schlange
        if snake_bot_mode == True: snake_bot, snake_bot_direction = gamemode.snake_bot_movement(snake_bot, snake_bot_direction)
       
        draw_game() # Die Daten im Spielfeldarray zeichnen
        score_display()  # Score zeichnen
        pygame.display.flip()
        clock.tick(speed)  # FPS
    pygame.mixer.music.stop()  # Musik stoppen, wenn das Spiel endet
    pygame.quit()
    exit()

#Medallien und Pokal für das Leaderboard
trophy = pygame.image.load("DFB.png")
silver_medal = pygame.image.load("silver.png")
bronze_medal = pygame.image.load("bronze.png")

#Leaderboard mit Scrollfunktion
class ShowLeaderboard:
    def __init__(self, screen, width, height):
        self.screen = screen
        self.width = width #breite des Bildschirms
        self.height = height #höhe des Bildschirms
        self.running = True #Steuerung ob das Leaderboard angezeigt wird

        # Schriftarten für Titel, Einträge und Zurück-Button
        self.title_font = pygame.font.Font(None, 80) 
        self.entry_font = pygame.font.Font(None, 50)
        self.back_font = pygame.font.Font(None, 40)

        # Button zum Zurückgehen ins Menü
        self.back_button = Button(None, (65, 30), "Back", font, white, green)

        self.scroll_offset = 0 #Scrollversatz für das Leaderboard
        self.scroll_speed = 20 # Scrollgeschwindigkeit

        self.medals = [ # Medaillen laden und skalieren
            pygame.transform.scale(silver_medal, (40, 40)), #40,40 = 40x40 Pixel
            pygame.transform.scale(bronze_medal, (40, 40)),
        ]
        self.trophy = pygame.transform.scale(trophy, (45, 45))  # Pokal skalieren
        # Beispiel-Scores (mehr als vorher für Scrolltest)
        try:
            self.scores = get_scoreboard()
        except Exception as e:
            self.scores = [{"name": f"Spieler {i+1}", "points": 150 - i * 5} for i in range(20)]

    def draw(self):
        #self.screen.fill((25, 25, 25))  #Bildschirm mit dunkler Farbe füllen (Hintergrund)
        draw_backgroud_pattern(self.screen, cell_color1, cell_color2)
        # Titel "Leaderboard" rendern
        title_surface = self.title_font.render("Leaderboard", True, (255, 255, 255)) #Überschrift in weiß
        title_rect = title_surface.get_rect(center=(self.width // 2, 80)) #Position
        self.screen.blit(title_surface, title_rect) #zeichnen

        # Einträge
        entry_y_start = 160 + self.scroll_offset
        entry_height = 60
        padding = 20 #Abstand zwischen den Einträgen und dem Rand
        entry_width = self.width - 2 * padding

        #Einträge (Name und Punkte) durchgehen
        for i, entry in enumerate(self.scores):
            name = entry["name"]
            score = entry["points"]
            y = entry_y_start + i * (entry_height + 15) #15 Pixel Abstand zwischen den Einträgen (y Position)

            # Wenn der Eintrag außerhalb des sichtbaren Bereichs ist, überspringen
            if y + entry_height < 140 or y > self.height - 30:
                continue

            entry_rect = pygame.Rect(padding, y, entry_width, entry_height) #Rechteck für den Eintrag
            colors = [(255, 215, 0), (192, 192, 192), (205, 127, 50)]  # Gold, Silber, Bronze
            if i < 3:
                pygame.draw.rect(self.screen, colors[i], entry_rect, border_radius=12)
            else:
                # Abwechselnde Farben für die Einträge ab Platz 4
                alt_color = (60, 60, 60) if i % 2 == 0 else (40, 40, 40)
                pygame.draw.rect(self.screen, alt_color, entry_rect, border_radius=12)


             # Medaille anzeigen (optional für Top 3)
            if i == 0:
                trophy_y = entry_rect.y + (entry_height - self.trophy.get_height()) // 2
                self.screen.blit(self.trophy, (entry_rect.x - 20, trophy_y))
            elif i == 1:
                medal_img = self.medals[0]  # Silbermedaille und Position
                medal_y = entry_rect.y + (entry_height - medal_img.get_height()) // 2
                self.screen.blit(medal_img, (entry_rect.x - 20, medal_y))
            elif i == 2:
                medal_img = self.medals[1]  # Bronzemedaille und Position
                medal_y = entry_rect.y + (entry_height - medal_img.get_height()) // 2
                self.screen.blit(medal_img, (entry_rect.x - 20, medal_y))

            # Name und Punkte rendern + zeichnen
            name_surface = self.entry_font.render(f"{i+1}. {name}", True, (255, 255, 255)) 
            score_surface = self.entry_font.render(str(score), True, (255, 255, 255))

            # Name links und Punkte rechts positionieren
            self.screen.blit(name_surface, (entry_rect.x + 20, entry_rect.y + 10))
            self.screen.blit(score_surface, (entry_rect.right - 80, entry_rect.y + 10))


        self.back_button.changeColor(pygame.mouse.get_pos()) # Button Farbe anpassen je nach Mausposition
        self.back_button.update(self.screen, grey) # Button aktualisieren
        pygame.draw.rect(self.screen, grey, self.back_button.rect, 2) # Rahmen um den Button

        pygame.display.flip()
    # Zeile 913-921
    def handle_scroll(self, direction):
        # Berechnet die maximale Scrollhöhe basierend auf der Anzahl der Einträge
        max_scroll = max(0, len(self.scores) * 75 - (self.height - 200))

        # Scrollversatz anpassen (hoch/runter je nach Richtung)
        self.scroll_offset += direction * self.scroll_speed

        # Begrenzung: nicht über Anfang oder Ende scrollen
        self.scroll_offset = max(-max_scroll, min(0, self.scroll_offset))  # Begrenzung nach oben und unten

    def run(self):
        # Haupt-Loop für das Leaderboard
        while self.running:
            self.draw() #alles zeichnen
            # Eingaben abfragen
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if self.back_button.checkForInput(event.pos):
                        self.running = False
                    elif event.button == 4:  # Mausrad hoch
                        self.handle_scroll(1)
                    elif event.button == 5:  # Mausrad runter
                        self.handle_scroll(-1)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.handle_scroll(1) # Scrollen mit Maustaste nach oben
                    elif event.key == pygame.K_DOWN:
                        self.handle_scroll(-1) # Scrollen mit Maustaste nach unten

#Funktion um das Leaderboard anzuzeigen
def show_leaderboard():
    leaderboard = ShowLeaderboard(screen, menu_screen_width, menu_screen_height)
    leaderboard.run()

if __name__ == "__main__":
    name_insert_menu()
    start_menu()
    main()
