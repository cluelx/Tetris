# 游戏主体

import pygame
from pygame.locals import *
import random
import sys
import timeit
import time
from yuyinTransfer import *
from game_ai import *
import numpy as np
import pygame.freetype as ft

class Button:  
    def __init__(self, font,text, x, y, width, height, action=None):  
        self.text = text  
        self.rect = pygame.Rect(x, y, width, height)  
        self.color = (73, 109, 137)
        self.inactive_color = (100, 101, 141)  
        self.action = action  
        self.font = font  
  
    def draw(self, screen):  
        pygame.draw.rect(screen, self.color if pygame.mouse.get_pressed()[0] and self.rect.collidepoint(pygame.mouse.get_pos()) else self.inactive_color, self.rect)  
        text_surface = self.font.render(self.text, True, 'white')  
        text_rect = text_surface.get_rect(center=self.rect.center)  
        screen.blit(text_surface, text_rect)  
  
    def is_clicked(self, event):  
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(pygame.mouse.get_pos()):  
            if self.action:  
                self.action()

    def check_hover(self, mouse_pos):
        # 检查鼠标是否悬停在按钮上
        if self.rect.collidepoint(mouse_pos):
            hover.play()  # 播放悬停音效

class Brick():
    def __init__(self, p_position, p_color):
        self.position = p_position
        self.color = p_color
        self.image = pygame.Surface([brick_width, brick_height])
        self.image.fill(self.color)
    
    def draw(self):
        screen.blit(self.image, (self.position[0] * brick_width, self.position[1] * brick_height))

class Block():
    def __init__(self, p_bricks_layout, p_direction, p_color):
        self.bricks_layout = p_bricks_layout
        self.direction = p_direction
        self.cur_layout = self.bricks_layout[self.direction]
        self.position = cur_block_init_position
        self.stopped = False
        self.move_interval = 800
        self.bricks = []
        for (x, y) in self.cur_layout:
            self.bricks.append(Brick(
                (self.position[0] + x, self.position[1] + y),
                p_color))

    def setPosition(self, position):
        self.position = position
        self.refresh_bircks()

    def draw(self):
        for brick in self.bricks:
            brick.draw()
        self.draw_grid()

    #加边框
    def draw_grid(self):
        for x in range (field_width) :
            for y in range (field_height):
                rect_pos = (x * 30, y * 30)
                rect = pygame.Rect(rect_pos, (30, 30))
                # 绘制矩形
                pygame.draw.rect(screen, (198,198,198), rect, 1)


    def isLegal(self, layout, position):
        (x0, y0) = position
        for (x, y) in layout:
            if x + x0 < 0 or y + y0 < 0 or x + x0 >= field_width or y + y0 >= field_height:
                return False
            if field_map[y + y0][x + x0] != 0:
                return False
        return True

    def left(self,n):
        for _ in range(n):
            new_position = (self.position[0] - 1, self.position[1])
            if self.isLegal(self.cur_layout, new_position):
                self.position = new_position
                self.refresh_bircks()

    def right(self,n):
        for _ in range(n):
            new_position = (self.position[0] + 1, self.position[1])
            if self.isLegal(self.cur_layout, new_position):
                self.position = new_position
                self.refresh_bircks()

    def down(self):
        (x, y) = (self.position[0], self.position[1] + 1)
        while self.isLegal(self.cur_layout, (x, y)):
            self.position = (x, y)
            self.refresh_bircks()
            y += 1

    def refresh_bircks(self):
        for (brick, (x, y)) in zip(self.bricks, self.cur_layout):
            brick.position = (self.position[0] + x, self.position[1] + y)

    def stop(self):
        global field_bricks
        global score
        self.stopped = True
        ys = []
        for brick in self.bricks:
            field_bricks.append(brick)
            (x, y) = brick.position
            if y not in ys:
                ys.append(y)
            field_map[y][x] = 1

        eliminate_count = 0
        ys.sort()
        for y in ys:
            if 0 in field_map[y]:
                continue
            eliminate_count += 1
            # for fy in xrange(y, 0, -1):
            for fy in range(y, 0, -1):
                field_map[fy] = field_map[fy - 1][:]
            # field_map[0] = [0 for i in xrange(field_width)]
            field_map[0] = [0 for i in range(field_width)]

            tmp_field_bricks = []
            for fb in field_bricks:
                (fx, fy) = fb.position
                if fy < y:
                    fb.position = (fx, fy + 1)
                    tmp_field_bricks.append(fb)
                elif fy > y:
                    tmp_field_bricks.append(fb)
            field_bricks = tmp_field_bricks
        if eliminate_count == 1:
            score += 1
        elif eliminate_count == 2:
            score += 2
        elif eliminate_count == 3:
            score += 4
        elif eliminate_count == 4:
            score += 6

    def update(self, time):
        global last_move
        self.draw()
        if last_move == -1 or time - last_move >= self.move_interval:
            new_position = (self.position[0], self.position[1] + 1)
            if self.isLegal(self.cur_layout, new_position):
                self.position = new_position
                self.refresh_bircks()
                last_move = time
            else:
                self.stop()

    def rotate(self,n):
        for _ in range(n):
            new_direction = (self.direction + 1) % len(self.bricks_layout)
            new_layout = self.bricks_layout[new_direction]
            if not self.isLegal(new_layout, self.position):
                return
            self.direction = new_direction
            self.cur_layout = new_layout
            for (brick, (x, y)) in zip(self.bricks, self.cur_layout):
                brick.position = (self.position[0] + x, self.position[1] + y)
        self.refresh_bircks()
        self.draw()
#窗口版面
def drawField():
    for brick in field_bricks:
        brick.draw()
#窗口信息
def drawInfoPanel():#右窗口
    screen.fill(color=(136,160,161),rect=(362,0,250,780))
    font = pygame.font.Font("resources/fonts/ying.TTF", 50)
    survivedtext1 = font.render('score  ' + str(score), True, (255, 255, 255))
    textRect1 = survivedtext1.get_rect()
    textRect1.topleft = ((field_width + 2) * brick_width-40, 30)
    screen.blit(survivedtext1, textRect1)

    used_time = round(timeit.default_timer()- start_time)
    survivedtext2 = font.render(' time  ' + str(used_time )  , True, (255, 255, 255))
    textRect2 = survivedtext2.get_rect()
    textRect2.topleft = ((field_width + 2) * brick_width-30, 100)
    screen.blit(survivedtext2, textRect2)

    font2 = pygame.font.Font("resources/fonts/manu.otf", 40)
    survivedtext3 = font2.render('下一块：', True, (254, 250, 173))
    textRect3= survivedtext3.get_rect()
    textRect3.topleft = ((field_width + 2) * brick_width - 55, 185)
    screen.blit(survivedtext3, textRect3)

    next_block.draw()
def drawButton(a,s,d,w):
    buttonw_x = ((field_width + 2) * brick_width+20+5)
    buttonw_y = 370
    # 创建一个按钮矩形
    buttonw_rect = pygame.Rect(buttonw_x, buttonw_y, 65, 65)
    if w:
        pygame.draw.rect(screen, (180,172,151), buttonw_rect)
    else:
        pygame.draw.rect(screen, (254, 250, 173), buttonw_rect)
    buttonw_font = pygame.font.Font("resources/fonts/MONACO.TTF", 16)
    buttonw_text = buttonw_font.render("turn", True, (0, 0, 0))
    buttonw_text_rect = buttonw_text.get_rect(center=buttonw_rect.center)
    screen.blit(buttonw_text, buttonw_text_rect)

    buttona_x = ((field_width + 2) * brick_width-15-30)
    buttona_y = 370+35
    # 创建一个按钮矩形
    buttona_rect = pygame.Rect(buttona_x, buttona_y, 65, 65)
    if a:
        pygame.draw.rect(screen, (180,172,151), buttona_rect)
    else:
        pygame.draw.rect(screen, (220, 210, 182), buttona_rect)
    buttona_font = pygame.font.Font("resources/fonts/MONACO.TTF", 16)
    buttona_text = buttona_font.render("left", True, (0, 0, 0))
    buttona_text_rect = buttona_text.get_rect(center=buttona_rect.center)
    screen.blit(buttona_text, buttona_text_rect)

    buttond_x = ((field_width + 2) * brick_width +25+70)
    buttond_y = 370+35
    # 创建一个按钮矩形
    buttond_rect = pygame.Rect(buttond_x, buttond_y, 65, 65)
    if d:
        pygame.draw.rect(screen, (180,172,151), buttond_rect)
    else:
        pygame.draw.rect(screen, (220, 210, 182), buttond_rect)
    buttond_font = pygame.font.Font("resources/fonts/MONACO.TTF", 16)
    buttond_text = buttond_font.render("right", True, (0,0,0))
    buttond_text_rect = buttond_text.get_rect(center=buttond_rect.center)
    screen.blit(buttond_text, buttond_text_rect)

    buttons_x = ((field_width + 2) * brick_width+25)
    buttons_y = 405+35
    # 创建一个按钮矩形
    buttons_rect = pygame.Rect(buttons_x, buttons_y, 65, 30)
    if s:
        pygame.draw.rect(screen, (180,172,151), buttons_rect)
    else:
        pygame.draw.rect(screen, (220, 210, 182), buttons_rect)
    buttons_font = pygame.font.Font("resources/fonts/MONACO.TTF", 16)
    buttons_text = buttons_font.render("down", True, (0,0,0))
    buttons_text_rect = buttons_text.get_rect(center=buttons_rect.center)
    screen.blit(buttons_text, buttons_text_rect)
    pygame.display.update()

#窗口边框
def drawFrame():
    frame_color = pygame.Color(200, 200, 200)
    pygame.draw.line(screen, frame_color, (field_width * brick_width, field_height * brick_height), (field_width * brick_width, 0), 3)

def getBlock():
    block_type = random.randint(0, 6)
    if block_type == 0:
        return 0,Block(bricks_layout_0, random.randint(0, len(bricks_layout_0) - 1), colors_for_bricks[0])
    elif block_type == 1:
        return 6,Block(bricks_layout_1, random.randint(0, len(bricks_layout_1) - 1), colors_for_bricks[1])
    elif block_type == 2:
        return 1,Block(bricks_layout_2, random.randint(0, len(bricks_layout_2) - 1), colors_for_bricks[2])
    elif block_type == 3:
        return 5,Block(bricks_layout_3, random.randint(0, len(bricks_layout_3) - 1), colors_for_bricks[3])
    elif block_type == 4:
        return 4,Block(bricks_layout_4, random.randint(0, len(bricks_layout_4) - 1), colors_for_bricks[4])
    elif block_type == 5:
        return 2,Block(bricks_layout_5, random.randint(0, len(bricks_layout_5) - 1), colors_for_bricks[5])
    elif block_type == 6:
        return 3,Block(bricks_layout_6, random.randint(0, len(bricks_layout_6) - 1), colors_for_bricks[6])

agent = torch.load("net.pth",weights_only=False)
#形状
bricks_layout_0 = (
        ((0, 0), (0, 1), (0, 2), (0, 3)),
        ((0, 1), (1, 1), (2, 1), (3, 1)))
bricks_layout_1 = (
        ((1, 0), (2, 0), (1, 1), (2, 1)),
        )
bricks_layout_2 = (
        ((1, 0), (0, 1), (1, 1), (2, 1)),
        ((0, 1), (1, 0), (1, 1), (1, 2)),
        ((1, 2), (0, 1), (1, 1), (2, 1)),
        ((2, 1), (1, 0), (1, 1), (1, 2)),
        )
bricks_layout_3 = (
        ((0, 1), (1, 1), (1, 0), (2, 0)),
        ((0, 0), (0, 1), (1, 1), (1, 2)),
        )
bricks_layout_4 = (
        ((0, 0), (1, 0), (1, 1), (2, 1)),
        ((1, 0), (1, 1), (0, 1), (0, 2)),
        )
bricks_layout_5 = (
        ((0, 0), (1, 0), (1, 1), (1, 2)),
        ((0, 2), (0, 1), (1, 1), (2, 1)),
        ((1, 0), (1, 1), (1, 2), (2, 2)),
        ((2, 0), (2, 1), (1, 1), (0, 1)),
        )
bricks_layout_6 = (
        ((2, 0), (1, 0), (1, 1), (1, 2)),
        ((0, 0), (0, 1), (1, 1), (2, 1)),
        ((0, 2), (1, 2), (1, 1), (1, 0)),
        ((2, 2), (2, 1), (1, 1), (0, 1)),
        )
colors_for_bricks = (
    pygame.Color(168, 132, 132),  # 棕褐
    pygame.Color(255,137,215),  # 桃红
    pygame.Color(110, 185, 131),  # 绿
    pygame.Color(119, 84, 170),  # 灰紫
    pygame.Color(182,153,255),  # 淡紫
    pygame.Color(119, 140, 204),  # 蓝
    pygame.Color(179, 179, 29)   # 黄
)
YELLOW = (255, 255, 255,255) 
###开始加载页面
field_width, field_height = 12, 17
cur_block_init_position = (4, 0)
info_panel_width = 8
next_block_init_position = (field_width + 3, 8)
field_map = [[0 for i in range(field_width)] for i in range(field_height)]

game_over_img = pygame.image.load("resources/images/game_over.gif")

running = True
score = 0
brick_width, brick_height = 30, 30
field_bricks = []

next_block = None
last_move = -1

USEREVENT_RESTORE_COLOR = pygame.USEREVENT + 1 #按钮定时器

# 开启语音线程
thread_it(run,)


#初始化 正式开始
pygame.init()
screen = pygame.display.set_mode(((field_width + info_panel_width) * brick_width, field_height * brick_height), 0, 32)
pygame.display.set_caption('声韵方块')
point=1
clock = pygame.time.Clock()  # 创建一个时钟对象来控制帧率
button_clicked = False  # 标志位，表示按钮是否被点击
click_duration = 0.3  # 点击后颜色改变持续的时间（秒）
click_start_time = 0  # 记录点击开始的时间
# 背景
background_image0 = pygame.image.load('resources/images/bg.png')
background_image = pygame.transform.scale(background_image0, (742,646))
background_image1 = pygame.image.load('resources/images/bg2.png')
background_image2 = pygame.transform.scale(background_image1, (742,646))
background_rect = background_image.get_rect(topleft=(0, 0))
# 音乐
pygame.mixer.init()
pygame.mixer.music.load("resources/sounds/music.ogg")
pygame.mixer.music.set_volume(0.3)
pygame.mixer.music.play(loops=-1)
hover = pygame.mixer.Sound('resources/sounds/hoven.wav')
hover.set_volume(0.2)
#鼠标拖尾
start_color = (255,251,178)
end_color = (136,160,161)
trail = []
l_= 20

cur_id = None
next_id = None
# 提示是否可见
hint_visible = False
# 后停止提示倒数轮数
count = 0


state = 'start menu'
def switch_state(st):
    global state
    state = st

# 显示文字
font_name = pygame.font.match_font('fangsong')
font = pygame.font.Font(font_name, 20)
print("____________")
# 按钮
start_game_button = Button(font,"开始游戏", 300, 200, 200, 50, action=lambda:switch_state("game"))
ai_demo_button = Button(font,"AI游玩展示", 300, 300, 200, 50, action=lambda:switch_state("auto"))

while True:
    while running:
        while state=='start menu':  # 阻止窗口关闭
            for event in pygame.event.get():
                mouse_pos = pygame.mouse.get_pos()
                if event.type == pygame.QUIT:
                    pygame.mixer.music.stop()
                    pygame.quit()
                    sys.exit()
                start_game_button.check_hover(mouse_pos)
                ai_demo_button.check_hover(mouse_pos)
                start_game_button.is_clicked(event)
                ai_demo_button.is_clicked(event)
                # 填充屏幕
            screen.blit(background_image, background_rect)

            # 绘制文字
            font0 = pygame.font.Font("resources/fonts/manu.otf", 110)
            text_surface = font0.render('声韵方块', False, (136,160,161))
            screen.blit(text_surface, (50, 65))

            # 绘制按钮
            start_game_button.draw(screen)
            ai_demo_button.draw(screen)

            # 刷新屏幕
            pygame.display.flip()
            start_time = timeit.default_timer()

            # 鼠标拖尾
            trail.append(pygame.mouse.get_pos())
            if len(trail) > l_:
                trail.pop(0)
            gradient_index = 0
            for i in range(1, len(trail)):
                start_point = trail[i - 1]
                end_point = trail[i]
                gradient_ratio = i / len(trail)
                gradient_color = [
                    int(start_color[j] * (1 - gradient_ratio) + end_color[j] * gradient_ratio)
                    for j in range(3)
                ]
                pygame.draw.line(screen, gradient_color, start_point, end_point, 5)
            pygame.display.flip()
            clock.tick(120)


            # # 延迟以保持帧率
            # pygame.time.delay(10)

        if state == 'auto':
            auto_play(agent)
        if next_block == None:
            id,cur_block = getBlock()
            cur_id = id
        else:
            cur_block = next_block
            cur_id = next_id
            cur_block.setPosition(cur_block_init_position)
        id,next_block = getBlock()
        next_id = id
        next_board = hint(agent,cur_id,field_map)

        print(next_board)
        next_block.setPosition(next_block_init_position)
        if not cur_block.isLegal(cur_block.cur_layout, cur_block.position):
            cur_block.draw()
            running = False
            continue
        while not cur_block.stopped:
            if count >0:
                count -= 1
            elif count==0 and hint_visible == True:
                hint_visible = False
            screen.blit(background_image, background_rect)
            drawFrame()
            time0 = pygame.time.get_ticks()
            cur_block.update(time0)
            drawField()
            if hint_visible == True:
                for row in range(len(next_board)):
                    for col in range(len(next_board[0])):
                        if next_board[row][col] == 2:

                            image = pygame.Surface([brick_width, brick_height],pygame.SRCALPHA)
                            image.fill(YELLOW)
                            screen.blit(image, ((col * brick_width, row * brick_height)))
                            # pygame.draw.rect(screen, YELLOW, (col * brick_width, row * brick_height, brick_width, brick_height), 2)
            #绘制右窗口
            drawInfoPanel()
            drawButton(0,0,0,0)
            pygame.display.flip()
            pygame.display.update()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit(0)
                if event.type == pygame.KEYDOWN:
                    if event.key == K_w or event.key == K_UP:
                        cur_block.rotate(1)
                        last_move = time0
                    elif event.key == K_a or event.key == K_LEFT:
                        cur_block.left(1)
                    elif event.key == K_d or event.key == K_RIGHT:
                        cur_block.right(1)
                    elif event.key == K_s or event.key == K_DOWN:
                        cur_block.down()
                        last_move = time0 - 500
            file_path = "trans.txt"
            with open(file_path, 'r') as file:
                content = file.read()
                if content:
                    print(content)
                    if content == "左转":
                        drawButton(0, 0, 0, 1)
                        time.sleep(0.15)
                        cur_block.rotate(1)
                        last_move = time0
                    elif content == "右转":
                        drawButton(0, 0, 0, 1)
                        time.sleep(0.15)
                        cur_block.rotate(3)
                        last_move = time0
                    elif content == "向左":
                        drawButton(1, 0, 0, 0)
                        time.sleep(0.15)
                        cur_block.left(1)
                    elif content == "向右":
                        drawButton(0, 0, 1, 0)
                        time.sleep(0.15)
                        cur_block.right(1)
                    elif content == "向下":
                        drawButton(0, 1, 0, 0)
                        time.sleep(0.15)
                        cur_block.down()
                        last_move = time0 - 500
                    elif content == "提示":
                        hint_visible = True
                        # 100个循环后停止提示
                        count = 100
                    elif content == "向左一格":
                        drawButton(1, 0, 0, 0)
                        time.sleep(0.15)
                        cur_block.left(1)
                    elif content == "向右一格":
                        drawButton(0, 0, 1, 0)
                        time.sleep(0.15)
                        cur_block.right(1)
                    elif content == "向左两格":
                        drawButton(1, 0, 0, 0)
                        time.sleep(0.15)
                        cur_block.left(2)
                    elif content == "向右两格":
                        drawButton(0, 0, 1, 0)
                        time.sleep(0.15)
                        cur_block.right(2)
                    elif content == "向左三格":
                        drawButton(1, 0, 0, 0)
                        time.sleep(0.15)
                        cur_block.left(3)
                    elif content == "向右三格":
                        drawButton(0, 0, 1, 0)
                        time.sleep(0.15)
                        cur_block.right(3)
                    elif content == "向左四格":
                        drawButton(1, 0, 0, 0)
                        time.sleep(0.15)
                        cur_block.left(4)
                    elif content == "向右四格":
                        drawButton(0, 0, 1, 0)
                        time.sleep(0.15)
                        cur_block.right(4)
                    elif content == "向左五格":
                        drawButton(1, 0, 0, 0)
                        time.sleep(0.15)
                        cur_block.left(5)
                    elif content == "向右五格":
                        drawButton(0, 0, 1, 0)
                        time.sleep(0.15)
                        cur_block.right(5)
                    elif content == "向左六格":
                        drawButton(1, 0, 0, 0)
                        time.sleep(0.15)
                        cur_block.left(6)
                    elif content == "向右六格":
                        drawButton(0, 0, 1, 0)
                        time.sleep(0.15)
                        cur_block.right(6)
                    elif content == "向左七格":
                        drawButton(1, 0, 0, 0)
                        time.sleep(0.15)
                        cur_block.left(7)
                    elif content == "向右七格":
                        drawButton(0, 0, 1, 0)
                        time.sleep(0.15)
                        cur_block.right(7)
                    elif content == "向左八格":
                        drawButton(1, 0, 0, 0)
                        time.sleep(0.15)
                        cur_block.left(8)
                    elif content == "向右八格":
                        drawButton(0, 0, 1, 0)
                        time.sleep(0.15)
                        cur_block.right(8)
            with open(file_path, 'w') as file:
                file.write("")
    screen.blit(game_over_img, (field_width / 2 * brick_width, (field_height / 2 - 2) * brick_height))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit(0)
    pygame.display.flip()
    pygame.display.update()
    time.sleep(3)
    running=True
    state = 'start menu'
