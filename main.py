#\`\`\`python

import pygame
import sys
import random
import lang
from lang import t

# --- Инициализация Pygame и создание окна
pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((600, 600))
pygame.display.set_caption("Змейка")
icon = pygame.image.load("assets\images\icon.png")
pygame.display.set_icon(icon)

# --- Переменные состояния ---
gameState = "menu"
inPause = False

# --- Случайный газон ---
def createGrassBackground():
    bg = pygame.Surface((600, 600))
    bg.fill((34, 139, 34))
    for _ in range(3000):
        x = random.randint(0, 599)
        y = random.randint(0, 599)
        shade = random.randint(-40, 60)
        r = max(0, min(255, 34 + shade))
        g = max(0, min(255, 139 + shade // 2))
        b = max(0, min(255, 34 + shade // 3))
        bg.set_at((x, y), (r, g, b))
    return bg

# --- Постоянные переменные ---
grassBg = createGrassBackground()
CELL_SIZE = 40
GRID_SIZE = 600 // CELL_SIZE
GRID_COLOR = (50, 150, 50)
font = pygame.font.Font(r"assets\font\Tiny5-Regular.ttf", 24)
font_2 = pygame.font.Font(r"assets\font\Tiny5-Regular.ttf", 60)
titleBg = pygame.Rect(150, 60, 300, 100)
clock = pygame.time.Clock()

# --- Загрузка музыки и звуков ---
pygame.mixer.music.load("assets\sounds\main_menu_theme.mp3")
pygame.mixer.music.set_volume(0.2)
pygame.mixer.music.play(-1)
eatSound = pygame.mixer.Sound(r"assets\sounds\apple_crunch_eat_sound.mp3")
eatSound.set_volume(1)
victorySound = pygame.mixer.Sound(r"assets\sounds\victory_sound.wav")
victorySound.set_volume(1)
gameOverSound = pygame.mixer.Sound(r"assets\sounds\game_over_sound.wav")
gameOverSound.set_volume(1)

# --- Загрузка и подготовка спрайтов ---
headImg = pygame.image.load("assets/images/head.png")
bodyStrightImg = pygame.image.load("assets/images/body_stright.png")
bodyBendImg = pygame.image.load("assets/images/body_bend.png")
tailImg = pygame.image.load("assets/images/tail.png")
foodImg = pygame.image.load("assets/images/food.png")
menuBg = pygame.image.load("assets/images/menu_bg.png")

headImg = pygame.transform.scale(headImg, (CELL_SIZE, CELL_SIZE))
bodyStrightImg = pygame.transform.scale(bodyStrightImg, (CELL_SIZE, CELL_SIZE))
bodyBendImg = pygame.transform.scale(bodyBendImg, (CELL_SIZE, CELL_SIZE))
tailImg = pygame.transform.scale(tailImg, (CELL_SIZE, CELL_SIZE))
foodImg = pygame.transform.scale(foodImg, (CELL_SIZE, CELL_SIZE))
menuBg = pygame.transform.scale(menuBg, (600, 600))

# --- Листочки для меню ---
leaves = []
for _ in range(15):
    leaf = {
        "x": random.randint(0, 600),
        "y": random.randint(0, 300),
        "speed": random.uniform(0.5, 1.5),
        "size": random.randint(4, 8),
        "color": random.choice([(80, 160, 40), (100, 180, 50), (60, 140, 30)])
    }
    leaves.append(leaf)

# --- Декоративные змейка и яблоки для меню ---
decoSnake = [
    pygame.Rect(300, 500, CELL_SIZE - 2, CELL_SIZE - 2),
    pygame.Rect(300 - CELL_SIZE, 500, CELL_SIZE - 2, CELL_SIZE - 2),
    pygame.Rect(300 - 2*CELL_SIZE, 500, CELL_SIZE - 2, CELL_SIZE - 2),
    pygame.Rect(300 - 3*CELL_SIZE, 500, CELL_SIZE - 2, CELL_SIZE - 2)
]
decoApples = [
    pygame.Rect(100, 480, CELL_SIZE - 2, CELL_SIZE - 2),
    pygame.Rect(500, 520, CELL_SIZE - 2, CELL_SIZE - 2),
    pygame.Rect(200, 540, CELL_SIZE - 2, CELL_SIZE - 2)
]

# --- Кнопки ---
menuButtons = [
    {"rect": pygame.Rect(200, 280, 200 ,60), "color": (20, 60, 20), "text": t("play")}, 
    {"rect": pygame.Rect(200, 360, 200, 60), "color": (20, 60, 20), "text": t("exit")}
]
gameOverButtons = [
    {"rect": pygame.Rect(200, 360, 200, 60), "color": (20, 60, 20), "text": t("to_menu")}
]
playingButtons = []

# --- Расчет стартовой позиции ---
startX = (GRID_SIZE // 2) * 40
startY = (GRID_SIZE // 2) * 40

# --- Тело змейки ---
snake = []

# --- Еда ---
score = 0
foodRect = pygame.Rect(0, 0, CELL_SIZE - 2, CELL_SIZE - 2)

# --- Мерцание паузы ---
pauseAlpha = 255
pauseAlphaDirection = -1

# --- Параметры движения и сложность ---
direction = "right"
directionQueue = []
difficulty = "normal"
MOVE_DELAY = 200
lastMove = pygame.time.get_ticks()

# --- Сброс игры ---
def resetGame():
    global snake, direction, directionQueue, score, foodRect, lastMove, MOVE_DELAY
    snake = [
        pygame.Rect(startX + 1, startY + 1, CELL_SIZE - 2, CELL_SIZE - 2),
        pygame.Rect(startX - CELL_SIZE + 1, startY + 1, CELL_SIZE - 2, CELL_SIZE - 2),
        pygame.Rect(startX - 2*CELL_SIZE + 1, startY + 1, CELL_SIZE - 2, CELL_SIZE - 2)
    ]
    if difficulty == "easy":
        MOVE_DELAY = 300
    elif difficulty == "normal":
        MOVE_DELAY = 200
    elif difficulty == "hard":
        MOVE_DELAY = 130
    elif difficulty == "extreme":
        MOVE_DELAY = 80
    direction = "right"
    directionQueue = []
    score = 0
    lastMove = pygame.time.get_ticks()
    while True:
        foodX = random.randint(0, GRID_SIZE - 1) * CELL_SIZE
        foodY = random.randint(0, GRID_SIZE - 1) * CELL_SIZE
        foodRect = pygame.Rect(foodX + 1, foodY + 1, CELL_SIZE - 2, CELL_SIZE - 2)
        if foodRect.collidelist(snake) == -1:
            break

# --- Поворот головы ---
def getRotatedHead():
    if len(snake) < 2:
        return headImg
    head = snake[0]
    neck = snake[1]
    dx = head.x - neck.x
    dy = head.y - neck.y
    if dx > 0:
        return headImg
    elif dx < 0:
        return pygame.transform.rotate(headImg, 180)
    elif dy < 0:
        return pygame.transform.rotate(headImg, 90)
    elif dy > 0:
        return pygame.transform.rotate(headImg, -90)
    return headImg

# --- Поворот хвоста ---
def getRotatedTail():
    if len(snake) < 2:
        return tailImg
    prev = snake[-2]
    tail = snake[-1]
    dx = tail.x - prev.x
    dy = tail.y - prev.y
    if dx < 0:
        return tailImg
    if dx > 0:
        return pygame.transform.rotate(tailImg, 180)
    if dy > 0:
        return pygame.transform.rotate(tailImg, 90)
    if dy < 0:
        return pygame.transform.rotate(tailImg, -90)
    return tailImg

# --- Функции отрисовки ---
# Главное меню
def drawMenu():
    screen.blit(menuBg, (0, 0))

    # Листочки
    for leaf in leaves:
        leaf["x"] += leaf["speed"]
        if leaf["x"] > 610:
            leaf["x"] = -10
            leaf["y"] = random.randint(0, 300)
        pygame.draw.ellipse(screen, leaf["color"], (leaf["x"], leaf["y"], leaf["size"], leaf["size"] // 2))

    # Декоративная змейка и яблоки
    for i, segment in enumerate(decoSnake):
        if i == 0:
            screen.blit(headImg, segment)
        elif i == len(decoSnake) - 1:
            screen.blit(tailImg, segment)
        else:
            screen.blit(bodyStrightImg, segment)
    for apple in decoApples:
        screen.blit(foodImg, apple)
    
    # Плашка с названием
    pygame.draw.rect(screen, (15, 40, 15), titleBg, border_radius=15)
    pygame.draw.rect(screen, (60, 140, 60), titleBg, 3, border_radius=15)
    textName = font_2.render(t("title"), True, (255, 255, 255))
    textNameRect = textName.get_rect(center=titleBg.center)
    screen.blit(textName, textNameRect)

    # Рекорд и сложность
    highScoreText = font.render(f"{t("record")}: {highScore}", True, (255, 255, 255))
    diffText = font.render(f"{t("difficulty")}: {difficulty} (1/2/3/4)", True, (255, 255, 255))
    screen.blit(diffText, (280, 10))
    screen.blit(highScoreText, (10, 10))

    # Переключение языка
    langHint = font.render("L - язык/language", True, (255, 255, 255))
    screen.blit(langHint, (10, 570))

    # Кнопки
    for button in activeButtons:
        pygame.draw.rect(screen, button["color"], button["rect"], border_radius=10)
        text = font.render(button["text"], True, (255, 255, 255))
        textRect = text.get_rect(center=button["rect"].center)
        screen.blit(text, textRect)

# Игра
def drawGame():
    screen.blit(grassBg, (0, 0))

    # Сетка
    for i in range(GRID_SIZE + 1):
        pos = i * CELL_SIZE
        pygame.draw.line(screen, GRID_COLOR, (pos, 0), (pos, 600))
        pygame.draw.line(screen, GRID_COLOR, (0, pos), (600, pos))
    
    # Змейка
    for i, segment in enumerate(snake):
        if i == 0:
            rotatedHead = getRotatedHead()
            screen.blit(rotatedHead, segment)
        elif i == len(snake) - 1:
            rotatedTail = getRotatedTail()
            screen.blit(rotatedTail, segment)
        else:
            prevSegment = snake[i - 1]
            nextSegment = snake[i + 1]
            dxIn = segment.x - prevSegment.x
            dyIn = segment.y - prevSegment.y
            dxOut = nextSegment.x - segment.x
            dyOut = nextSegment.y - segment.y
            if (dxIn != dxOut) or (dyIn != dyOut):
                if (dxIn < 0 and dyOut > 0) or (dyIn < 0 and dxOut > 0):
                    screen.blit(bodyBendImg, segment)
                elif (dyIn > 0 and dxOut > 0) or (dxIn < 0 and dyOut < 0): 
                    screen.blit(pygame.transform.rotate(bodyBendImg, 90), segment)
                elif (dxIn > 0 and dyOut < 0) or (dyIn > 0 and dxOut < 0):
                    screen.blit(pygame.transform.rotate(bodyBendImg, 180), segment)
                elif (dyIn < 0 and dxOut < 0) or (dxIn > 0 and dyOut > 0):
                    screen.blit(pygame.transform.rotate(bodyBendImg, -90), segment)
                else:
                    screen.blit(bodyBendImg, segment)
            else:
                if dxIn != 0:
                    screen.blit(bodyStrightImg, segment)
                else:
                    screen.blit(pygame.transform.rotate(bodyStrightImg, 90), segment)
    
    # Яблоко и счёт
    screen.blit(foodImg, foodRect)
    text = font.render(f"{t("score")}: {score}", True, (255, 255, 255))
    screen.blit(text, (10, 10))

# Game Over/Victory
def drawOverlay(title, color):
    dark = pygame.Surface((600, 600))
    dark.set_alpha(180)
    dark.fill((0, 0, 0))
    screen.blit(dark, (0, 0))

    # Текст Game Over/Victory
    titleText = font_2.render(title, True, color)
    titleRect = titleText.get_rect(center=(300, 200))
    screen.blit(titleText, titleRect)

    # Счёт
    scoreText = font.render(f"{t("score")}: {score} {t("points")}.", True, (255, 255, 255))
    scoreRect = scoreText.get_rect(center=(300, 270))
    screen.blit(scoreText, scoreRect)

    # Кнопки
    for button in activeButtons:
        pygame.draw.rect(screen, button["color"], button["rect"], border_radius=10)
        text = font.render(button["text"], True, (255, 255, 255))
        textRect = text.get_rect(center=button["rect"].center)
        screen.blit(text, textRect)

# --- Загрузка рекорда ---
try:
    with open("highscore.txt", "r") as file:
        highScore = int(file.read())
except FileNotFoundError:
    highScore = 0

# --- Основной игровой цикл ---
running = True
while running:
    # Выбор активных кнопок
    if gameState == "menu":
        activeButtons = menuButtons
    elif gameState == "gameOver" or gameState == "victory":
        activeButtons = gameOverButtons
    else:
        activeButtons = playingButtons

    # Обработка событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                for button in activeButtons:
                    if button["rect"].collidepoint(event.pos):
                        if button["text"] == t("play"):
                            gameState = "playing"
                            resetGame()
                            pygame.mixer.music.load("assets\sounds\playing_music.mp3")
                            pygame.mixer.music.play(-1)
                        if button["text"] == t("exit"):
                            running = False
                        if button["text"] == t("to_menu"):
                            gameState = "menu"
                            resetGame()
                            pygame.mixer.music.load("assets\sounds\main_menu_theme.mp3")
                            pygame.mixer.music.play(-1)
        if event.type == pygame.KEYDOWN:
            if gameState == "menu":
                if event.key == pygame.K_1:
                    difficulty = "easy"
                if event.key == pygame.K_2:
                    difficulty = "normal"
                if event.key == pygame.K_3:
                    difficulty = "hard"
                if event.key == pygame.K_4:
                    difficulty = "extreme"
                if event.key == pygame.K_l:
                    lang.LANG = "en" if lang.LANG == "ru" else "ru"
            elif gameState == "playing":
                if event.key == pygame.K_ESCAPE:
                    if inPause == False:
                        inPause = True
                    else:
                        inPause = False
                if not inPause:
                    if event.key == pygame.K_LEFT and direction != "right":
                        if not directionQueue or directionQueue[-1] != "left":
                            directionQueue.append("left")
                    elif event.key == pygame.K_RIGHT and direction != "left":
                        if not directionQueue or directionQueue[-1] != "right":
                            directionQueue.append("right")
                    elif event.key == pygame.K_UP and direction != "down":
                        if not directionQueue or directionQueue[-1] != "up":
                            directionQueue.append("up")
                    elif event.key == pygame.K_DOWN and direction != "up":
                        if not directionQueue or directionQueue[-1] != "down":
                            directionQueue.append("down")
    
    # Анимация кнопок
    mousePos = pygame.mouse.get_pos()
    mousePressed = pygame.mouse.get_pressed()[0]
    for button in activeButtons:
        if button["rect"].collidepoint(mousePos):
            if mousePressed:
                button["color"] = (10, 30, 10)
            else:
                button["color"] = (40, 100, 40)
        else:
            button["color"] = (20, 60, 20)

    # Движение и рост змейки
    if pygame.time.get_ticks() - lastMove >= MOVE_DELAY and gameState == "playing" and not inPause:
        head = snake[0].copy()
        if directionQueue:
            direction = directionQueue.pop(0)
        if direction == "left":
            head.x -= CELL_SIZE
        if direction == "right":
            head.x += CELL_SIZE
        if direction == "up":
            head.y -= CELL_SIZE
        if direction == "down":
            head.y += CELL_SIZE
        
        # Проверка столкновений
        if head.left < 0 or head.right > 600 or head.top < 0 or head.bottom > 600:
            gameState = "gameOver"
            pygame.mixer.music.stop()
            gameOverSound.play()
        if head.collidelist(snake[1:-1]) != -1:
            gameState = "gameOver"
            pygame.mixer.music.stop()
            gameOverSound.play()
        
        # Поедание и рост
        if head.colliderect(foodRect):
            score += 1
            eatSound.play()
            snake.insert(0, head.copy())
            while True:
                foodX = random.randint(0, GRID_SIZE - 1) * CELL_SIZE
                foodY = random.randint(0, GRID_SIZE - 1) * CELL_SIZE
                foodRect = pygame.Rect(foodX + 1, foodY + 1, CELL_SIZE - 2, CELL_SIZE - 2)
                if foodRect.collidelist(snake) == -1:
                    break
            if len(snake) == GRID_SIZE * GRID_SIZE:
                gameState = "victory"
                pygame.mixer.music.stop()
                victorySound.play()
        else:
            snake.insert(0, head)
            snake.pop()
        
        lastMove = pygame.time.get_ticks()
    
    # Обновление текста кнопок при смене языка
    menuButtons[0]["text"] = t("play")
    menuButtons[1]["text"] = t("exit")
    gameOverButtons[0]["text"] = t("to_menu")

    # Отрисовка
    if gameState == "menu":
        drawMenu()
        pygame.display.flip()
        clock.tick(60)
    elif gameState == "playing" or gameState == "gameOver" or gameState == "victory":
        drawGame()
        if inPause == True:
            pauseAlpha += pauseAlphaDirection * 5
            if pauseAlpha <= 100 or pauseAlpha >= 255:
                pauseAlphaDirection *= -1
            pauseSurface = font.render(t("pause"), True, (255, 255, 255))
            pauseSurface.set_alpha(pauseAlpha)
            screen.blit(pauseSurface, (520, 10))
        if gameState == "gameOver":
            if score > highScore:
                highScore = score
                with open("highscore.txt", "w") as file:
                    file.write(str(highScore))
            drawOverlay("Game Over", (255, 80, 80))
        if gameState == "victory":
            drawOverlay("Victory", (80, 255, 80))
        pygame.display.flip()
        clock.tick(60)

# --- Завершение программы ---
pygame.quit()
sys.exit()

#\`\`\`