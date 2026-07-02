import random
class Game_Modes(): 
    def __init__(self,grid, grid_width, grid_height, directions):
         self.grid = grid #es wird keine Kopie erstellt sondern eine neue Referenz zum gleichen grid Objekt -> Änderungen  werden übertragen
         self.grid_width = grid_width
         self.grid_height = grid_height
         self.DIRECTIONS = directions

    
    def create_border(self): 
        #Wände am Rand zeichnen 
        for x in range (self.grid_width):
            self.grid[x][0] = 2
            self.grid[x][self.grid_height -1] = 2
        for y in range (self.grid_height):
            self.grid[0][y] = 2
            self.grid[self.grid_width-1] [y] = 2

        
    def extra_walls(self, wall_num):
        y_pos = [] #Liste der y koordinaten der Wände
        for i in range(wall_num):
            next_y_pos = random.randint(3,self.grid_height-4)
            safety_count = 0
            #Wand soll nicht auf gleiche position wie andere schon bestehende Wand, soll min Abstand von 2 zur nächsten Wand haben, soll nicht in der Mitte des Spielfelds sein (wo Spieler startet)
            while next_y_pos in y_pos or next_y_pos +1 in y_pos or next_y_pos -1 in y_pos or next_y_pos +2 in y_pos or next_y_pos -2 in y_pos or next_y_pos == self.grid_width//2:
                next_y_pos = random.randint(3, self.grid_height-4) #zufällige y pos
                safety_count += 1
                if safety_count == 500: #falls wall_num zu hoch angesetzt ist um endlos Schleife zu vermeiden
                    next_y_pos = 0
                    print("unsuccesfull")
                    break
            y_pos.append(next_y_pos) #gültige pos in Liste einfügen
            length = random.randint(self.grid_width//2, self.grid_width-2)
            #Hälfte der Wände von links, andere Hälfte von rechts
            if i % 2 == 0: 
                for j in range(length):
                        self.grid[j][y_pos[i]] = 2
            elif i % 2== 1:
                for j in range(length):
                        self.grid[self.grid_width-j-1][y_pos[i]] = 2
    

    def create_labyrinth(self):
        first_wall = True
        for i in range (1,self.grid_width-1):
            if i%2 == 0: #durch jede 2. Spalten auf dem Spielfeld gehen
                #zufällige Position in der Spalte ermitteln (bei erster Wand weiter unten damit der Spieler mehr Zeit zum reagieren hat)
                if first_wall == True:
                    passage = random.randint(5, self.grid_height-2) 
                    first_wall = False
                else: passage = random.randint(1, self.grid_height-2)
                #Wand ziehen mit Durchgang an der bestimmten Stelle
                for j in range (self.grid_height):
                    if not j == passage :self.grid[i][j] = 2
                    else: self.grid[i][j] = 4#unsichtbarer check point
        #am Ende Block platzieren der zum neu starten benutz wrid
        goal = random.randint(1,self.grid_height-2)
        self.grid[self.grid_width - 1][goal] = 10
    

    #diese Methode wird im Hauptprogramm im Schlangen Modus aufgerufen
    def snake_bot_movement(self,bot, prev_dir):
        #bewegung nach gleichen Prinzip wie Spieler Schlange
        head_x, head_y = bot[0]
        dir = self.snake_bot_smart_controler(head_x%self.grid_width, head_y%self.grid_height, prev_dir) #Richtung bestimmen
        if not dir == -100: 
            dx, dy = self.DIRECTIONS[dir]
            new_head = ((head_x + dx)%self.grid_width, (head_y + dy)%self.grid_height)
            bot.insert(0, new_head)

            if not self.grid[new_head[0]][new_head[1]] == 3: 
                tail_x, tail_y = bot.pop()
                self.grid[tail_x][tail_y] = 0
            self.grid[new_head[0]][new_head[1]] = 5
            
        else: #Schlange hat sich festgefahren, reset
            print("no moves avaliable")
            for body in bot:
                x,y = body
                self.grid[x][y] = 0
            bot = [(1,7)]
            dir = prev_dir

        return bot, dir #zurück geben der bewegten Schlange und der Richtung

    def snake_bot_smart_controler(self,head_x,head_y, prev_dir): 

        dx, dy = self.DIRECTIONS[prev_dir]
        left_dir = (prev_dir - 1) % 4 #je nach prev_dir kanns east oder north sein
        right_dir = (prev_dir + 1) % 4 #je nach prev_dir west oder south
        dx1, dy1 = self.DIRECTIONS[left_dir]
        dx2, dy2 = self.DIRECTIONS[right_dir]

        favored_direction = self.snake_path_finder( head_x, head_y, prev_dir)#mogliche Richtungsänderung wenn Apfel lokalisiert
        if favored_direction == "north": 
            if prev_dir == 1 and not self.grid[head_x +dx1][ head_y +dy1] in (1,2, 5) :return left_dir #immer überprüfen ob nicht Hinderniss im weg bevor neue Richtung zurückgegebe wird
            elif prev_dir == 3 and not self.grid[head_x +dx2][ head_y +dy2] in (1,2, 5) :return right_dir
        if favored_direction == "south": 
            if prev_dir == 1 and not self.grid[head_x +dx2][ head_y +dy2] in (1,2, 5) :return right_dir
            elif prev_dir == 3 and not self.grid[head_x +dx1][ head_y +dy1] in (1,2, 5) :return left_dir
        if favored_direction == "east": 
            if prev_dir == 0 and not self.grid[head_x +dx2][ head_y +dy2] in (1,2,5) :return right_dir
            elif prev_dir == 2 and not self.grid[head_x +dx1][ head_y +dy1] in (1,2,5) :return left_dir
        if favored_direction == "west": 
            if prev_dir == 0 and not self.grid[head_x +dx1][ head_y +dy1] in (1,2,5) :return left_dir
            elif prev_dir == 2 and not self.grid[head_x +dx2][ head_y +dy2] in (1,2,5) :return right_dir
        
        #kein Apfel entdeckt bzw Schlange schon auf der Richtigen Spur
        if not  self.grid[(head_x +dx)%self.grid_height][(head_y +dy)%self.grid_height] in (1,2,5): return prev_dir
        #Ausweichen
        else:
            possible_directions = []
            if not self.grid[(head_x+dx1) %self.grid_width][(head_y+dy1)%self.grid_height] in (1,2,5): possible_directions.append(left_dir)
            if not self.grid[(head_x+dx2) %self.grid_width][(head_y+dy2)%self.grid_height] in (1,2,5): possible_directions.append(right_dir)

            if len(possible_directions) == 0: return -100 #wenn auch in beiden anderen Richtungen ein Hinderniss ist
            elif len(possible_directions) == 1: return possible_directions[0]
            #wenn beide Richtungen möglich für eine Seite entscheiden auf der sich auch min ein Apfel befindet
            else: 
                apple_on_side = False
                if prev_dir in (0,2): 
                    for x in range(head_x, self.grid_width, 1):
                        for y in range(self.grid_height):
                            if self.grid[x][y] == 3: 
                                apple_on_side = True
                                break
                    if apple_on_side and prev_dir == 0: return possible_directions[1]
                    if not apple_on_side and prev_dir == 2: return possible_directions[1]
                    else: return possible_directions[0]
                if prev_dir in (1,3): 
                    for y in range (head_y, self.grid_height, 1): 
                        for x in range (self.grid_width): 
                            if self.grid[x][y] == 3: 
                                apple_on_side = True
                                break
                    if apple_on_side and prev_dir == 1: return possible_directions[1]
                    if not apple_on_side and prev_dir == 3: return possible_directions[1]
                    else: return possible_directions[0]
                    


                    
    def snake_path_finder(self, head_x, head_y, prev_dir): 
        apple_east, apple_west = -1, -1
        wall_east = False
        apple_north, apple_south = -1, -1
        wall_south = False
        #durch seine Zeile loopen
        for x in range (self.grid_width): 
             if self.grid[x][head_y] == 3: #Apfel gefunden
                #wenn sie nicht nach recht läuft und der Apfel links ist bzw wenn sie nicht nach links und der Apfel rechts
                if not (prev_dir == 1 and x <= head_x) and not (prev_dir == 3 and x >= head_x): 
                    if x < head_x: apple_west = x #links vom Kopf
                    elif x > head_x and wall_east == False: apple_east = x
             
             if self.grid[x][head_y] == 2: #Wand gefunden
                 if x < head_x and not apple_west == -1: #falls links vom Kopf erst Apfel dann Wand gefunden -> Apfel Fund löschen
                     if x > apple_west: apple_west = -1
                 elif x > head_x: wall_east = True #falls recht vom Kopf Wand, dann markieren, dass keine weiteren Äpfel rechts von ihr markiert werden
        #ducrh seine Spalte loopen, selbes Prinzip
        for y in range (self.grid_height): 
            if self.grid[head_x][y] == 3:
                if not (prev_dir == 0 and y >= head_y) and not (prev_dir == 2 and y <= head_y): 
                    if y < head_y: apple_north = y
                    elif y > head_y and wall_south == False: apple_south = y

            if self.grid[head_x][y] == 2:
                if y < head_y and not apple_north == -1: 
                    if y > apple_north: apple_north = -1
                if y > head_y: wall_south = True
        
        apple_x = self.determine_closest_apple(head_x, apple_west, apple_east) #nächsten Apfel in x bestimmen 
        apple_y = self.determine_closest_apple(head_y, apple_north, apple_south) #näachten Apfel in y bestimmen

        #bestimmen welche Richtung zurückgeben (falls apple_x und apple_y beide nicht none, dann welches am nächsten ist)
        if not apple_x == None and not apple_y == None: 
            if abs(head_x-apple_x) < abs(head_y -apple_y):
                if apple_x < head_x: return "west"
                else: return "east"
            else: 
                if apple_y < head_y: return "north"
                else: return "south"
        if not apple_x == None and apple_y == None: 
            if apple_x < head_x: return "west"
            else: return "east"
        if apple_x == None and not apple_y == None: 
            if apple_y < head_y: return "north"
            else: return "south"
        else: return None
            

    def determine_closest_apple(self, head, apple1, apple2): 
        if apple1 == -1 and apple2 == -1: return None
        elif apple1 == -1 and not apple2 == -1: return apple2
        elif not apple1 == -1 and apple2 == -1: return apple1
        else: 
            distance1 = head - apple1
            distance2 = apple2 -head
            if distance1 < distance2: return apple1
            else: return apple2
        



    #wird nicht mehr benutzt, zur Sicherheit vor erst noch da
    def snake_bot_ai_old(self,head_x,head_y, prev_dir):
        #Richtungsvariablen
        dx, dy = self.DIRECTIONS[prev_dir] #richtung beibehalgen
        left_dir = (prev_dir - 1) % 4
        right_dir = (prev_dir + 1) % 4
        dx1, dy1 = self.DIRECTIONS[left_dir]
        dx2, dy2 = self.DIRECTIONS[right_dir]
        
        if not self.grid[(head_x+dx) %self.grid_width][(head_y+dy)%self.grid_height] in (1,2,5): #nach Hinderniss vor dem Kopf der Schlange prüfen, falls ja -> Ausweichen
            #unterscheiden ob sich die Schlange in x oder y richtung bewegt und die Spalte/Zeile auf der ihr Kopf liegt scannen
            if prev_dir in (0, 2): #y
                for x in range (self.grid_width): #Zeile nach Apfel prüfen
                    if self.grid[x][head_y] == 3: 
                        if x > head_x: #von oben rechts von unten links
                            if prev_dir == 0 and not self.grid[head_x +dx2][ head_y +dy2] in (1,2) : return right_dir
                            if prev_dir == 2 and not self.grid[head_x +dx1][ head_y +dy1] in (1,2): return left_dir
                        elif x < head_x: #von oben links von unten rechts
                            if prev_dir == 0 and not self.grid[head_x +dx1][head_y +dy1] in (1,2): return left_dir
                            if prev_dir == 2 and not self.grid[head_x +dx2][head_y +dy2] in (1,2) : return right_dir
                return prev_dir
            if prev_dir in (1,3): #x
                for y in range (self.grid_height): #Spalte nach Apfel prüfen
                    if self.grid[head_x][y] == 3:
                        if y > head_y: #von links links, von rechts rechts
                            if prev_dir == 3 and not self.grid[head_x +dx1][head_y +dy1] in (1,2): return left_dir
                            if prev_dir == 1 and not self.grid[head_x +dx2][head_y +dy2] in (1,2) : return right_dir
                        if y < head_y: #von links rechts, von rechts links
                            if prev_dir == 3 and not self.grid[head_x +dx2][head_y +dy2] in (1,2) : return right_dir
                            if prev_dir == 1 and not self.grid[head_x +dx1][head_y +dy1] in (1,2) : return left_dir
                return prev_dir
        #Ausweichen
        else:
            #soweit möglich in zufällige Richtung ausweichen (nicht optimal)
            possible_directions = []
            if not self.grid[(head_x+dx1) %self.grid_width][(head_y+dy1)%self.grid_height] in (1,2,5): possible_directions.append(left_dir)
            if not self.grid[(head_x+dx2) %self.grid_width][(head_y+dy2)%self.grid_height] in (1,2,5): possible_directions.append(right_dir)

            if len(possible_directions) == 0: return -100 #wenn auch in beiden anderen Richtungen ein Hinderniss ist
            elif len(possible_directions) == 1: return possible_directions[0]
            else: return random.choice(possible_directions)




