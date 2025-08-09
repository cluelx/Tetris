# AI游玩

import pygame  
import sys  
import random
import numpy as np
from dqn_agent_own import *
from time import sleep

# 初始化pygame和其他设置（步骤2和3）  
# ...  
class Tetris:

    '''Tetris game class'''

    # BOARD
    MAP_EMPTY = 0
    MAP_BLOCK = 1
    MAP_PLAYER = 2
    BOARD_WIDTH = 12
    BOARD_HEIGHT = 17

    TETROMINOS = {
        0: { # I
            0: [(0,0), (1,0), (2,0), (3,0)],
            90: [(1,0), (1,1), (1,2), (1,3)],
            180: [(3,0), (2,0), (1,0), (0,0)],
            270: [(1,3), (1,2), (1,1), (1,0)],
        },
        1: { # T
            0: [(1,0), (0,1), (1,1), (2,1)],
            90: [(0,1), (1,2), (1,1), (1,0)],
            180: [(1,2), (2,1), (1,1), (0,1)],
            270: [(2,1), (1,0), (1,1), (1,2)],
        },
        2: { # L
            0: [(1,0), (1,1), (1,2), (2,2)],
            90: [(0,1), (1,1), (2,1), (2,0)],
            180: [(1,2), (1,1), (1,0), (0,0)],
            270: [(2,1), (1,1), (0,1), (0,2)],
        },
        3: { # J
            0: [(1,0), (1,1), (1,2), (0,2)],
            90: [(0,1), (1,1), (2,1), (2,2)],
            180: [(1,2), (1,1), (1,0), (2,0)],
            270: [(2,1), (1,1), (0,1), (0,0)],
        },
        4: { # Z
            0: [(0,0), (1,0), (1,1), (2,1)],
            90: [(0,2), (0,1), (1,1), (1,0)],
            180: [(2,1), (1,1), (1,0), (0,0)],
            270: [(1,0), (1,1), (0,1), (0,2)],
        },
        5: { # S
            0: [(2,0), (1,0), (1,1), (0,1)],
            90: [(0,0), (0,1), (1,1), (1,2)],
            180: [(0,1), (1,1), (1,0), (2,0)],
            270: [(1,2), (1,1), (0,1), (0,0)],
        },
        6: { # O
            0: [(1,0), (2,0), (1,1), (2,1)],
            90: [(1,0), (2,0), (1,1), (2,1)],
            180: [(1,0), (2,0), (1,1), (2,1)],
            270: [(1,0), (2,0), (1,1), (2,1)],
        }
    }

    COLORS = {
        0: (255, 255, 255),
        1: (247, 64, 99),
        2: (0, 167, 247),
    }


    def __init__(self):
        self.reset()

    
    def reset(self):
        '''Resets the game, returning the current state'''
        self.board = [[0] * Tetris.BOARD_WIDTH for _ in range(Tetris.BOARD_HEIGHT)]
        self.game_over = False
        self.bag = list(range(len(Tetris.TETROMINOS)))
        random.shuffle(self.bag)
        self.next_piece = self.bag.pop()
        self._new_round()
        self.score = 0
        return self._get_board_props(self.board)


    def _get_rotated_piece(self):
        '''Returns the current piece, including rotation'''
        return Tetris.TETROMINOS[self.current_piece][self.current_rotation]


    def _get_complete_board(self):
        '''Returns the complete board, including the current piece'''
        piece = self._get_rotated_piece()
        piece = [np.add(x, self.current_pos) for x in piece]
        board = [x[:] for x in self.board]
        for x, y in piece:
            board[y][x] = Tetris.MAP_PLAYER
        return board


    def get_game_score(self):
        '''Returns the current game score.

        Each block placed counts as one.
        For lines cleared, it is used BOARD_WIDTH * lines_cleared ^ 2.
        '''
        return self.score
    

    def _new_round(self):
        '''Starts a new round (new piece)'''
        # Generate new bag with the pieces
        if len(self.bag) == 0:
            self.bag = list(range(len(Tetris.TETROMINOS)))
            random.shuffle(self.bag)
        
        self.current_piece = self.next_piece
        self.next_piece = self.bag.pop()
        self.current_pos = [3, 0]
        self.current_rotation = 0

        if self._check_collision(self._get_rotated_piece(), self.current_pos):
            self.game_over = True


    def _check_collision(self, piece, pos):
        '''Check if there is a collision between the current piece and the board'''
        for x, y in piece:
            x += pos[0]
            y += pos[1]
            if x < 0 or x >= Tetris.BOARD_WIDTH \
                    or y < 0 or y >= Tetris.BOARD_HEIGHT \
                    or self.board[y][x] == Tetris.MAP_BLOCK:
                return True
        return False


    def _rotate(self, angle):
        '''Change the current rotation'''
        r = self.current_rotation + angle

        if r == 360:
            r = 0
        if r < 0:
            r += 360
        elif r > 360:
            r -= 360

        self.current_rotation = r


    def _add_piece_to_board(self, piece, pos):
        '''Place a piece in the board, returning the resulting board'''        
        board = [x[:] for x in self.board]
        for x, y in piece:
            board[y + pos[1]][x + pos[0]] = Tetris.MAP_BLOCK
        return board


    def _clear_lines(self, board):
        '''Clears completed lines in a board'''
        # Check if lines can be cleared
        lines_to_clear = [index for index, row in enumerate(board) if sum(row) == Tetris.BOARD_WIDTH]
        if lines_to_clear:
            board = [row for index, row in enumerate(board) if index not in lines_to_clear]
            # Add new lines at the top
            for _ in lines_to_clear:
                board.insert(0, [0 for _ in range(Tetris.BOARD_WIDTH)])
        return len(lines_to_clear), board


    def _number_of_holes(self, board):
        '''Number of holes in the board (empty sqquare with at least one block above it)'''
        holes = 0

        for col in zip(*board):
            i = 0
            while i < Tetris.BOARD_HEIGHT and col[i] != Tetris.MAP_BLOCK:
                i += 1
            holes += len([x for x in col[i+1:] if x == Tetris.MAP_EMPTY])

        return holes


    def _bumpiness(self, board):
        '''Sum of the differences of heights between pair of columns'''
        total_bumpiness = 0
        max_bumpiness = 0
        min_ys = []

        for col in zip(*board):
            i = 0
            while i < Tetris.BOARD_HEIGHT and col[i] != Tetris.MAP_BLOCK:
                i += 1
            min_ys.append(i)
        
        for i in range(len(min_ys) - 1):
            bumpiness = abs(min_ys[i] - min_ys[i+1])
            max_bumpiness = max(bumpiness, max_bumpiness)
            total_bumpiness += abs(min_ys[i] - min_ys[i+1])

        return total_bumpiness, max_bumpiness


    def _height(self, board):
        '''Sum and maximum height of the board'''
        sum_height = 0
        max_height = 0
        min_height = Tetris.BOARD_HEIGHT

        for col in zip(*board):
            i = 0
            while i < Tetris.BOARD_HEIGHT and col[i] == Tetris.MAP_EMPTY:
                i += 1
            height = Tetris.BOARD_HEIGHT - i
            sum_height += height
            if height > max_height:
                max_height = height
            elif height < min_height:
                min_height = height

        return sum_height, max_height, min_height


    def _get_board_props(self, board):
        '''Get properties of the board'''
        lines, board = self._clear_lines(board)
        holes = self._number_of_holes(board)
        total_bumpiness, max_bumpiness = self._bumpiness(board)
        sum_height, max_height, min_height = self._height(board)
        return [lines, holes, total_bumpiness, sum_height]


    def get_next_states(self):
        '''Get all possible next states'''
        states = {}
        piece_id = self.current_piece
        
        if piece_id == 6: 
            rotations = [0]
        elif piece_id == 0:
            rotations = [0, 90]
        else:
            rotations = [0, 90, 180, 270]

        # For all rotations
        for rotation in rotations:
            piece = Tetris.TETROMINOS[piece_id][rotation]
            min_x = min([p[0] for p in piece])
            max_x = max([p[0] for p in piece])

            # For all positions
            for x in range(-min_x, Tetris.BOARD_WIDTH - max_x):
                pos = [x, 0]

                # Drop piece
                while not self._check_collision(piece, pos):
                    pos[1] += 1
                pos[1] -= 1

                # Valid move
                if pos[1] >= 0:
                    board = self._add_piece_to_board(piece, pos)
                    states[(x, rotation)] = self._get_board_props(board)

        return states


    def get_state_size(self):
        '''Size of the state'''
        return 4


    def play(self, x, rotation):
        # 不需要训练了，因此score直接返回消除的行数即可
        board_list = []
        self.current_pos = [x, 0]
        self.current_rotation = rotation

        # Drop piece
        while not self._check_collision(self._get_rotated_piece(), self.current_pos):
           
            board = self._get_complete_board()
            board_list.append(np.array(board))
            # print(np.array(board))
            self.current_pos[1] += 1
           
        self.current_pos[1] -= 1

        # Update board and calculate score        
        self.board = self._add_piece_to_board(self._get_rotated_piece(), self.current_pos)
        lines_cleared, self.board = self._clear_lines(self.board)
        # score = 1 + (lines_cleared ** 2) * Tetris.BOARD_WIDTH
        score_mapping = {1: 1, 2: 2, 3: 4, 4: 6}
        score = score_mapping.get(lines_cleared, lines_cleared)
        self.score += score

        # Start new round
        self._new_round()
        if self.game_over:
            score -= 2


        return score, self.game_over,board_list
    


def choose_best_state(agent,states,epsilon=0.1):
    '''Returns the best state for a given collection of states'''
    # max_value = None
    best_state = None

    if random.random() <= epsilon:
        return random.choice(list(states))
    else:
        # for state in states:
        #     value = self.predict_value(np.reshape(state, [1, self.state_size]))
        #     if not max_value or value > max_value:
        #         max_value = value
        #         best_state = state

        q_temp = np.empty((0,))
        # print(len(states))

        for state in states:
 
            input_data = [state[0],state[1],state[2],state[3]]
            input_data = np.array(input_data)
            input_tensor = torch.tensor(input_data,dtype=torch.float32)
            value = agent(input_tensor)
            value = value.item()
            q_temp= np.append(q_temp,value)
            # actions.append(action)
            # sts.append(state)
    # print(q_temp)

    best_state = list(states)[np.argmax(q_temp)]
    # print(best_state)
    return best_state

def auto_play(agent):
    pygame.init()
    # 设置窗口的宽度和高度 
    field_width, field_height = 12, 17 
    cell_size = 30  
    # 设置颜色  
    WHITE = (255, 255, 255)  
    RED = (255, 0, 0)  
    GREEN = (0, 255, 0)

   
    # 设置窗口  
    # (360, 510)
    screen = pygame.display.set_mode((field_width  * cell_size, field_height * cell_size), 0, 32)
    pygame.display.set_caption("AI")  
    # 背景
    background_image0 = pygame.image.load('resources/images/bg2.png')
    background_image = pygame.transform.scale(background_image0, (742,646))
    background_rect = background_image.get_rect(topleft=(0, 0))
    # 加载字体并设置大小  
    font = pygame.font.Font(None, 50)  # 使用默认字体，大小为50  
    # 或者使用自定义字体文件，例如：font = pygame.font.Font('path/to/your/font.ttf', 50)  
    # AI游戏设置
    env = Tetris() 
    board  = np.array(env.board)
    score = 0
    # agent = torch.load("net.pth")
    epsilon = 0
    # 初始化游戏元素和变量  
  
    done = False  
    # t小于list长度，内循环；大于，外循环
    t = 10000
    board_list = []
    len_board_list = 0
    while not done:
        # 这里更新游戏状态，例如移动物体，检测碰撞等。  
        # ...  
        screen.fill(0)  
        screen.blit(background_image, background_rect)

        # 不过这里落下前就会显示得分了
        text_surface = font.render("score:"+str(score), True, WHITE) 
        screen.blit(text_surface, (50, 100))  # 在(50, 100)位置绘制文本    

        if t>=len_board_list:
            next_states = env.get_next_states()   
            best_state = choose_best_state(agent,next_states.values(),epsilon)           
            best_action = None
            for action, state in next_states.items():
                if state == best_state:
                    best_action = action
                    break      
            reward, done, board_list  = env.play(best_action[0], best_action[1])
            score+=reward
            # 该进入内循环了
            len_board_list = len(board_list)
            t = 0
            pygame.time.wait(500) 
            
            continue     
        elif t<len_board_list:
            board = board_list[t]
            # print(board)
            for i in range(len(board)):  
                for j in range(len(board[0])):  
                    if board[i][j] == 1:  
                        pygame.draw.rect(screen, RED, (j * cell_size, i * cell_size, cell_size, cell_size)) 
                    elif board[i][j] == 2:
                        pygame.draw.rect(screen, GREEN, (j * cell_size, i * cell_size, cell_size, cell_size))
            t+=1
        # pygame.time.wait(500)          
        pygame.display.flip()  
        for event in pygame.event.get():  
            if event.type == pygame.QUIT:  
                done = True   
        
        
    # 退出游戏前，确保释放所有资源。  
    pygame.quit()  
    sys.exit()
    


def hint(agent,id,board):
    env = Tetris()
    env.board = board
    env.current_piece = id
    # 使用代理和 epsilon-greedy 策略来选择最佳动作  
    next_states = env.get_next_states()   
    best_state = choose_best_state(agent,next_states.values(),epsilon=0)           
    best_action = None
    for action, state in next_states.items():
        if state == best_state:
            best_action = action
            break      
    reward, done, board_list  = env.play(best_action[0], best_action[1])
    # 假设 board_list 是一个包含每一步棋盘的列表，我们需要找到下一个棋盘  
    # 通常，我们只需要最新的棋盘，但这里为了保持一致性，我们假设它是列表中的最后一个  
    if board_list:  
        next_board = board_list[-1]  # 获取列表中的最后一个棋盘  
     
  
    return next_board


if __name__ == "__main__":
    agent = torch.load("net.pth",weights_only=False)
    auto_play(agent)


