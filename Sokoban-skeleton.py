try:  # import as appropriate for 2.x vs. 3.x
    import tkinter as tk
    import tkinter.messagebox as tkMessageBox
    from tkinter import simpledialog
except:
    import Tkinter as tk
    import tkMessageBox
    import tkSimpleDialog as simpledialog

from sokobanXSBLevels import *
from enum import Enum
"""
Direction :
    Utile pour gérer le calcul des positions pour les mouvements
"""
class Direction(Enum): #énumération qui définit les quatre directions possibles du joueur. Chaque direction possède une valeur numérique unique, ce qui permet de les identifier facilement dans le programme.
    Up = 1
    Down = 2
    Left = 3
    Right = 4

"""
Position :
    - stockage de coordoannées x et y,
    - vérification de x et y par rapport à une matrice
    - calcule de position relative à partir d'un offset (un décalage) et une direction
"""
class Position(object):#memoriser la position d'un element dans la matrice
    def __init__(self, x, y):#x:coord horizontale y:coords verticale
        self.x = x
        self.y = y

    def __str__(self):
        return 'Position(' + str(self.x) + ',' + str(self.y) + str(')')

    def getX(self):
        return self.x

    def getY(self):
        return self.y

    
    def positionTowards(self, direction, offset):#calculer une nouvelle position en fonction d'une direction et d'un décalage(ne deplace pas le personnage ).
        if direction == Direction.Up:
            return Position(self.x, self.y - offset)
            
        elif direction == Direction.Down:
            return Position(self.x, self.y + offset)
            
        elif direction == Direction.Left:
            return Position(self.x - offset, self.y)
            
        else:
            return Position(self.x + offset, self.y)

    def isValidInWharehouse(self, wharehouse):#vérifier si une position existe dans la matrice de l'entrepôt.
        return wharehouse.isPositionValid(self)#exemple: p = Position(3, 4) p.isValidInWharehouse(wharehouse)
        #Est-ce que la position (3,4) existe dans la matrice wharehouse ?
        
    def asCanvasPositionIn(self, elem):#pour affichage graphique : les coordonnees dans la matrice par exemple (3,4), Les coordonnées en pixels dans la fenêtre : par exemple (96,128)
        lx = self.getX() * elem.getWidth()#self.getX recupere la colonne,elem.getWidth() récupère la largeur d'une case en pixels.
        ly = self.getY() * elem.getHeight()
        return Position(lx, ly)#retourner un nouvel objet qui contient les coordonnées en pixels^$
        

"""
WharehousePlan : Plan de l'entrepot pour stocker les éléments.
    Les éléments sont stockés dans une matrice (#rawMatrix)
"""
class WharehousePlan(object):
    def __init__(self):
        # la matrice d'Elem
        self.rawMatrix = []# liste vide car on n'a encore ajouté aucune ligne

    def appendRow(self, row):#ajouter une ligne à la amatrice
        self.rawMatrix.append(row)
 
    def at(self, position):#récupérer l'élément qui se trouve à une position donnée dans la matrice.
        return self.rawMatrix[position.getY()][position.getX()]
    
    def atPut(self, position, elem):#inverse de la methode at(remplace un element par un autre)
        self.rawMatrix[position.getY()][position.getX()] = elem
        
    def isPositionValid(self, position):#empecher le joueur de sortir
        y = position.getY()
        x = position.getX()
        return 0 <= y < len(self.rawMatrix) and 0 <= x < len(self.rawMatrix[y])

    def hasFreePlaceAt(self, position):#si une case est libre
        return self.at(position).isFreePlace()#retourne True uniquement quand y'a floor

    def asXsbMatrix(self): #Son rôle est de transformer la matrice d'objets du jeu en une matrice au format XSB.
        return xsbMatrix(self.rawMatrix)
    
"""
Floor :
    Représente une case vide de la matrice
    (pas de None dans la matrice)
"""
class Floor(object):
    def __init__(self):
        None#abscence de valeur ou ecrire pass le sol n'a pas besoin de lui transmettre des valeurs ou numero
    def isMovable(self):#est ce que cet element peut bouger?
        return False#non car le sol ne bouge pas
    def canBeCovered(self):#Est-ce qu'une caisse ou le personnage peut se placer sur cet élément ?
        return True#oui
    def xsbChar(self):#retourne le caractère utilisé pour représenter le sol dans le format XSB.
        return ' '# espace vide
    def isFreePlace(self):#indique si la case est libre
        return True
"""
Goal :
    Représente une localisation à recouvrir d'un BOX (objectif du jeu).
    Le déménageur doit parvenir à couvrir toutes ces cellules à partir des caisses.
    Un Goal est static, il est toujours déssiné en dessous :
        Le zOrder est assuré par le tag du create_image (tag='static')
        et self.canvas.tag_raise("movable","static") dans Level
"""
class Goal(object):
    def __init__(self, canvas, position):
        self.canvas = canvas
        self.position = position
        self.image = tk.PhotoImage(file="goal.png")
        self.width = self.image.width()
        self.height = self.image.height()
        p = position.asCanvasPositionIn(self)#transforme en pixels
        self.id = canvas.create_image(
            p.getX(), p.getY(), anchor=tk.NW, image=self.image, tags="static"
        )

    def isMovable(self):
        return False #objectif ne bouge pas

    def getHeight(self):
        return self.height
    
    def getWidth(self):
        return self.width

    def canBeCovered(self):
        return True #une caisse ou le joueur peut se trouver sur un objectif
        
    def xsbChar(self):
        return '.'

    def isFreePlace(self):
        return False

"""
Wall : pour délimiter les murs
    Le déménageur ne peut pas traverser un mur.
    Un Wall est static, il est toujours déssiné en dessous :
        Le zOrder est assuré par le tag du create_image (tag='static')
        et self.canvas.tag_raise("movable","static") dans Level
"""
class Wall(object):#ressemble à goal
    def __init__(self, canvas, position):
        self.canvas = canvas
        self.position = position
        self.image = tk.PhotoImage(file="wall.png")
        self.width = self.image.width()
        self.height = self.image.height()
        p = position.asCanvasPositionIn(self)
        self.id = canvas.create_image(
            p.getX(), p.getY(), anchor=tk.NW, image=self.image, tags="static"
        )

    def getHeight(self):
        return self.height
    
    def getWidth(self):
        return self.width

    def isMovable(self):
        return False #le mur ne bouge pas

    def canBeCovered(self):
        return False # on ne peut pas placer le joueur ou une caisse sur un mur

    def xsbChar(self):
        return '#'

    def isFreePlace(self):
        return False #le mur n'est pas une case libre

"""
Box : Caisse à déplacer par le déménageur.
    Etant donné qu'une caisse doit être déplacé, le canvas et la matrice sont necessaires pour
    reconstruire l'image et mettre en oeuvre sont déplacement (dans le canvas et dans la matrice)
    Un Box est "movable", il est toujours déssiné au dessus des objets "static" :
        Le zOrder est assuré par le tag du create_image (tag='movable')
        et self.canvas.tag_raise("movable","static") dans Level
    Un Box est représenté differemment (image différente) suivant qu'il se situe sur un emplacement marqué par un Goal ou non.
 """
class Box(object):
    def __init__(self, canvas, wharehouse, position, onGoal):
        self.canvas = canvas
        self.wharehouse = wharehouse #matrice qui contient les éléments du niveau
        self.position = position
        # l'élément statique situé sous la caisse (Goal ou Floor)
        if onGoal:
            self.under = Goal(canvas, position)# la caisse est sur un objectif
        else:
            self.under = Floor() #la caisse est sur un sol
        self.imageBox = tk.PhotoImage(file="box.png")
        self.imageBoxOnTarget = tk.PhotoImage(file="boxontarget.png")

        if onGoal:
            self.image = self.imageBoxOnTarget
        else:
            self.image = self.imageBox

        self.width = self.image.width()
        self.height = self.image.height()
        p = position.asCanvasPositionIn(self) #convertir en pixels
        self.id = canvas.create_image(#permet de dessiner une image
            p.getX(), p.getY(), anchor=tk.NW, image=self.image, tags="movable"
        ) # on conserve dans id pour demander apres à tkinter de modifier par exemple les coordonnées de cette image grace a son id

    def getHeight(self):#hauteur de la caisse
        return self.height
    
    def getWidth(self):#largeur
        return self.width

    def isMovable(self):
        return True # oui elle bouge

    def canBeCovered(self):
        return False #aucun element peut se placer sur cette case

    def moveTowards(self, direction):
        nextPos = self.position.positionTowards(direction, 1)#prochaine position de la caisse
        
      
        self.wharehouse.atPut(self.position, self.under)#remettre à l'ancienne position l'element qui se trouvait sous la caisse
        self.under = self.wharehouse.at(nextPos)
        self.wharehouse.atPut(nextPos, self)
        self.position = nextPos
        
        if self.under.isFreePlace():
            self.image = self.imageBox
        else:
            self.image = self.imageBoxOnTarget
        self.canvas.itemconfig(self.id, image=self.image)
        p = self.position.asCanvasPositionIn(self)
        self.canvas.coords(self.id, p.getX(), p.getY())
        if not self.under.isFreePlace():
            self.startGoalCoveredAnimation()
 
    def xsbChar(self):
        if self.under.isFreePlace(): return '$'#caisse sur un sol
        else: return '*' #caisse sur objectif

    def isFreePlace(self):
        return False

    def startGoalCoveredAnimation(self):
        self.animStep = 0#compter les etapes de l'animation
        self.goalCoveredAnimation() # appeller la methode qui dessine l'animation
 
    def cleanUpAnimation(self):
        self.canvas.delete("anim") #on supprime l'ancien cercle
        self.goalCoveredAnimation() # on rappelle pour dessiner l'etape suivante
  
    def goalCoveredAnimation(self):
        if self.animStep >= 5: # arreter l'animation apres 5 etapes
            return #arrete immédiatemment la méthode
            
        p = self.position.asCanvasPositionIn(self) # on recupere les coordonnées graphiques de la caisse
        px = p.getX() + self.width // 2 # centre horizontale de la caisse
        py = p.getY() - (self.animStep * 4) # verticale
        radius = 5 + self.animStep * 4 #rayon du cercle
        self.canvas.create_oval(
            px - radius, py - radius,
            px + radius, py + radius,
            outline="yellow", width=2, tags="anim"
        )
        self.animStep += 1
        self.canvas.after(20, self.cleanUpAnimation)


"""
Mover : C'est  le déménageur.
    La classe Mover met en oeuvre la logique du jeu dans #canMove et #moveTowards.
    Etant donné qu'un Mover se déplace, le canvas et la matrice sont necessaires pour
    reconstruire l'image et mettre en oeuvre sont déplacement (dans le canvas et dans la matrice)
    Un Mover est "movable", il est toujours déssiné au dessus des objets "static" :
        Le zOrder est assuré par le tag du create_image (tag='movable')
        et self.canvas.tag_raise("movable","static") dans Level
    Un Box est représenté differemment (image différente) suivant la direction de déplacement (même si le dépplacement s'avère impossible).
"""
class Mover(object):
    def __init__(self, canvas, wharehouse, position, onGoal):  
        self.canvas = canvas
        self.wharehouse = wharehouse
        self.position = position
        self.direction = Direction.Down  
        if onGoal:
            self.under = Goal(canvas, position)# under : en dessous
        else:
            self.under = Floor()
        
        self.images = {} # dictionnaire vide permet de stocker clé et valeur : Ici, les clés seront les directions et les valeurs seront les images correspondantes.
        for d in Direction:
            self.images[d] = tk.PhotoImage(file="player" + d.name + ".png")
        self.image = self.images[Direction.Down]
        self.width = self.image.width()
        self.height = self.image.height()
        p = position.asCanvasPositionIn(self)
        self.id = canvas.create_image(
            p.getX(), p.getY(), anchor=tk.NW, image=self.image, tags="movable"
        )
    def getHeight(self):
        return self.height
    
    def getWidth(self):
        return self.width

    def isMoveable(self):
        return True

    def moveInCanvas(self, direction):
        p = self.position.asCanvasPositionIn(self)
        self.canvas.coords(self.id, p.getX(), p.getY()) # on déplace l'image du joueur su rla canvas

    """
        Retourne True si le Mover peut se déplacer dans la direction demandée.
        Le calcul necessite de voir l'élément adjacent mais aussi l'élément suivant (offset de 2)
    """
    def canMove(self, direction): # verifier si le joueur a le droit d'avancer dans une direction
        nextPos = self.position.positionTowards(direction, 1)
        if not nextPos.isValidInWharehouse(self.wharehouse): # verifier si la case devant le joueur existe
            return False
        nextElem = self.wharehouse.at(nextPos) # récupére l'élélment qui se trouve sur la case devant le joueur
        if nextElem.canBeCovered():
            return True
        if nextElem.isMovable():
            beyondPos = self.position.positionTowards(direction, 2)
            if not beyondPos.isValidInWharehouse(self.wharehouse):
                return False
            return self.wharehouse.at(beyondPos).canBeCovered()
        return False

    """
        Pour le déplacement, il faut penser à déplacer éventuellemnt le Box et ensuite déplacer le Mover
    """
    def moveTowards(self, direction):
        nextPos = self.position.positionTowards(direction, 1)
        nextElem = self.wharehouse.at(nextPos)
        if nextElem.isMovable():
            nextElem.moveTowards(direction)
        self.wharehouse.atPut(self.position, self.under)
        self.under = self.wharehouse.at(nextPos)
        self.wharehouse.atPut(nextPos, self)
        self.position = nextPos
        self.moveInCanvas(direction)

    """
        Le Mover est représenté differemment suivant la direction de déplacement
    """
    def setupImageForDirection(self, dir): # changer l'image du joueur selon la direction dans laquelle il veut aller
        self.direction = dir
        self.image = self.images[dir] # on recupere l'image correspondante à dir
        self.canvas.itemconfig(self.id, image=self.image) # on dessine l'image graphiquement

    """
        Pour le déplacement :
            - image changée en fonction de la direction
            - si on ne peut pas se déplacer dans cette direction -> abandon
            - sinon, bin le Mover est déplacé
    """
    def push(self, direction): # gere le deplacement du joueur lorsqu'il appuie sur une flèche du clavier
        self.setupImageForDirection(direction)
        if not self.canMove(direction):
            self.startImpossiblePushAnimation()
            return
        self.moveTowards(direction)

    def xsbChar(self):
        if self.under.isFreePlace(): return '@'
        else: return '+'

    def isFreePlace(self):
        return False

    def startImpossiblePushAnimation(self):
        self.animStep = 0
        # l'animation est affichée sur la case devant le déménageur
        self.animPosition = self.position.positionTowards(self.direction, 1)
        if not self.animPosition.isValidInWharehouse(self.wharehouse):# si le joueur se trouve sur la derniere case à droite du jeu il essaie encore d'aller à droite
            self.animPosition = self.position #on le place sur la position actuelle
        self.impossiblePushAnimation() # appelle methode pour dessiner premier cercle

    def cleanUpAnimation(self):
        self.canvas.delete("anim")
        self.impossiblePushAnimation()

    def impossiblePushAnimation(self):
        if self.animStep >= 5:
            return
        p = self.animPosition.asCanvasPositionIn(self)
        px = p.getX() + self.width // 2
        py = p.getY() - (self.animStep * 4)
        radius = 5 + self.animStep * 4
        self.canvas.create_oval(
            px - radius, py - radius,
            px + radius, py + radius,
            outline="yellow", width=2, tags="anim"
        )
        self.animStep += 1
        self.canvas.after(80, self.cleanUpAnimation)

"""
    Le jeux avec tout ce qu'il faut pour dessiner et stocker/gérer la matrice d'éléments
    
"""
class Level(object): #
    def __init__(self, root, xsbMatrix, on_win):
        self.root = root
        self.on_win = on_win
        self.wharehouse = WharehousePlan()
        self.won = False # pas encore gagné
        self.moves = 0  # Compteur de mouvements (score)

        # calcul des dimensions de la matrice
        nbrows = len(xsbMatrix)
        nbcolumns = 0

        for line in xsbMatrix: #parcourt toutes les lignes
            nbc = len(line) #longueur de chaque ligne
            if nbc > nbcolumns:
                nbcolumns = nbc # nouveau nombre de colonne (max)

        self.height = nbrows * 64  # 192px
        self.width = nbcolumns * 64 # 320px
 
        self.canvas = tk.Canvas(self.root, width=self.width, height=self.height, bg="gray")
        self.canvas.pack() #place la zone de dessin dans la fenetre

        self.initWharehouseFromXsb(xsbMatrix) # par exemple si elle rencontre "#####" elle crée 5 murs

        # Affichage du score de mouvements sur le Canvas
        self.score_text = self.canvas.create_text(
            70, 20,
            text="Mouvements : 0",
            fill="white",
            font=("Helvetica", 12, "bold")
        )

        self.root.bind("<Key>", self.keypressed) #bind assoscie deux evenements
                                                #key detecter l'appui sur une touche
                                                #self.keypressed : elle sera executé lorsqu'une touche sera pressée

    def initWharehouseFromXsb(self,xsbMatrix): #transformer la matrice de caracteres en veritables objets d u jeu
        # legend :
        #   '#' = wall,  '$' = box, '.' = goal, '*' = box on goal, '@' = mover, '+' = mover on goal, '-' = floor, ' ' = floor
        for y, line in enumerate(xsbMatrix): # y: numero de la ligne , line: contenu de la ligne
            row = []
            for x, c in enumerate(line):
                position = Position(x, y)
                if c == '#':
                    elem = Wall(self.canvas, position)
                elif c == '$':
                    elem = Box(self.canvas, self.wharehouse, position, False)
                elif c == '*':
                    elem = Box(self.canvas, self.wharehouse, position, True)
                elif c == '@':
                    self.mover = Mover(self.canvas, self.wharehouse, position, False)
                    elem = self.mover
                elif c == '+':
                    self.mover = Mover(self.canvas, self.wharehouse, position, True)
                    elem = self.mover
                elif c == '.':
                    elem = Goal(self.canvas, position)
                else:
                    elem = Floor()
                row.append(elem) #ajoute un element
            self.wharehouse.appendRow(row) # ajoute une ligne complète

        self.canvas.tag_raise("movable","static")

    def save_score(self):
        """Demande le nom du joueur et sauvegarde le score dans scores.txt"""
        nom = simpledialog.askstring("Victoire !", "Entrez votre nom pour enregistrer votre score :")
        if nom:
            with open("scores.txt", "a", encoding="utf-8") as f:
                f.write(f"Joueur: {nom} - Mouvements: {self.moves}\n")
            print("Score sauvegardé avec succès dans scores.txt !")

    def check_win(self):
        """Vérifie si toutes les caisses sont sur un objectif"""
        total_boxes = 0
        boxes_on_goals = 0

        for row in self.wharehouse.rawMatrix:#parcourt toutes les lignes de la matrice
            for elem in row: # parcourt les elements
                if isinstance(elem, Box): # isinstance() permet de vérifier si un objet appartient à une classe.
                    total_boxes += 1 # caisse trouvée
                    if not elem.under.isFreePlace():
                        boxes_on_goals += 1

        if total_boxes > 0 and boxes_on_goals == total_boxes:
            self.won = True

            # Affichage de l'ovale blanc et du texte de victoire au centre
            self.canvas.create_oval(
                self.width // 4, self.height // 2 - 40,
                3 * self.width // 4, self.height // 2 + 40,
                fill="white", outline="white", width=2
            )
            self.canvas.create_text(
                self.width // 2, self.height // 2,
                text="VICTOIRE !", fill="#2ecc71", font=("Helvetica", 22, "bold")
            )

            # Sauvegarde automatique du score dans le fichier
            self.save_score()
            self.root.after(1500, self.on_win)
        
    def keypressed(self, event):# methode qui gere les déplacements lorsque le joueur apuuie sur une touche
        if self.won:
            return

        # les noms des directions correspondent aux noms des touches (Up, Down, Left, Right)
        try:
            direction = Direction[event.keysym] # keysym est le nom de la touche pressée
        except KeyError:
            return # une fois gagné on ne veut plus que le personnage continue de xe deplacer

        oldPosition = self.mover.position
        self.mover.push(direction)

        # si le Mover a bougé, sa position est un nouvel objet Position
        if self.mover.position is not oldPosition:
            self.moves += 1
            self.canvas.itemconfig(self.score_text, text=f"Mouvements : {self.moves}")
            self.check_win()
class Sokoban(object):

    def __init__(self):
        self.root = tk.Tk() # crée la fenetre principale du jeu
        self.root.resizable(False, False) # elle empeche l'utilisateur de modifier la heuteur et largeur de la fenetre
        self.root.title("Sokoban")

        print('Sokoban: ' + str(len(SokobanXSBLevels)) + ' levels')

        self.numero_niveau = 0
        self.charger_niveau() # elle demande de charger le niveau correspondant au numero actuel

    def charger_niveau(self):
        self.level = Level(
            self.root,
            SokobanXSBLevels[self.numero_niveau], # aller chercher dans la liste le niveau qui correspond à l'indice
            self.niveau_suivant # donner à level un moyen de demander à sokoban de passer au niveau suivant c'est comme si on dit a level voici la méthode qui permet de passer au niveau suivant. Garde-la, et lorsque le joueur gagne, tu pourras l'utiliser.
        )

    def niveau_suivant(self):
        if self.numero_niveau < len(SokobanXSBLevels) - 1: # par exemple on a 3 niveau on affiche jusqu'à 2
            self.numero_niveau += 1 # passe au prochain niveau

            # Supprimer les anciens éléments graphiques
            for widget in self.root.winfo_children(): #for widget in : pour chaque element graphique effectue...,self.root.winfo_children(): Cette instruction récupère tous les éléments graphiques qui se trouvent directement dans la fenêtre root.
                widget.destroy() # detruit l'lelment graphiqur actuel

            # Charger le niveau suivant
            self.charger_niveau()
        else:
            print("Félicitations ! Tous les niveaux sont terminés.")

    def play(self):
        self.root.mainloop()


Sokoban().play()