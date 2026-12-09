import pygame
import sys

# Inizializza Pygame
pygame.init()

# Configurazioni
LARGHEZZA = 800
ALTEZZA = 600
COLONNE = 10
RIGHE = 10
MARGINE = 5
DIM_CELLA = 50

# Colori
NERO = (0, 0, 0)
BIANCO = (255, 255, 255)
VERDE = (0, 255, 0)
ROSSO = (255, 0, 0)

# Crea la matrice (es. 1 = verde, 0 = bianco)
matrice = [
    [1, 1, 0, 0, 0, 0, 0, 0, 0, 0],
    [1, 1, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 1, 1, 0, 0, 0, 0, 0, 0],
    [0, 0, 1, 1, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
]

# Imposta schermo
schermo = pygame.display.set_mode((LARGHEZZA, ALTEZZA))
pygame.display.set_caption("Matrice Pygame")
orologio = pygame.time.Clock()

# Loop principale
fatto = False
while not fatto:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            fatto = True

    # Pulisci schermo
    schermo.fill(BIANCO)

    # Disegna la matrice
    for riga in range(RIGHE):
        for colonna in range(COLONNE):
            # Calcola posizione x e y
            x = colonna * (DIM_CELLA + MARGINE) + MARGINE
            y = riga * (DIM_CELLA + MARGINE) + MARGINE
            
            # Seleziona colore
            colore = VERDE if matrice[riga][colonna] == 1 else BIANCO
            
            # Disegna il rettangolo
            pygame.draw.rect(schermo, colore, [x, y, DIM_CELLA, DIM_CELLA])

    # Aggiorna display
    pygame.display.flip()
    orologio.tick(60)

pygame.quit()
sys.exit()   