import pygame
import sys
import random
import math
import json
from sound_effects import load_sounds

# 初始化 Pygame
pygame.init()

# 游戏常量
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
PADDLE_WIDTH = 100
PADDLE_HEIGHT = 15
BALL_SIZE = 20
BRICK_WIDTH = 75
BRICK_HEIGHT = 30
BRICK_ROWS = 5
BRICK_COLS = 10
POWERUP_SIZE = 20  # 道具大小
POWERUP_FALL_SPEED = 3  # 道具下降速度
LEVEL_COUNT = 3  # 关卡总数
PARTICLE_COUNT = 10  # 砖块破碎时产生的粒子数量


class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.size = random.randint(2, 5)
        self.speed_x = random.uniform(-3, 3)
        self.speed_y = random.uniform(-3, 3)
        self.life = 30  # 粒子生命周期

    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.life -= 1
        self.size = max(0, self.size - 0.1)  # 粒子逐渐变小

    def draw(self, screen):
        if self.life > 0:
            alpha = min(255, self.life * 8)  # 随着生命周期减少透明度
            s = pygame.Surface((int(self.size*2), int(self.size*2)), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color[:3], alpha), (self.size, self.size), self.size)
            screen.blit(s, (int(self.x - self.size), int(self.y - self.size)))

    def is_alive(self):
        return self.life > 0

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)  # 道具颜色
CYAN = (0, 255, 255)    # 另一种道具颜色
PINK = (255, 192, 203)  # 另一种道具颜色

class Paddle:
    def __init__(self):
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - 50
        self.speed = 8

    def move(self, direction):
        if direction == 'left':
            self.x -= self.speed
            if self.x < 0:
                self.x = 0
        elif direction == 'right':
            self.x += self.speed
            if self.x > SCREEN_WIDTH - self.width:
                self.x = SCREEN_WIDTH - self.width

    def draw(self, screen):
        pygame.draw.rect(screen, BLUE, (self.x, self.y, self.width, self.height))

class Ball:
    def __init__(self):
        self.size = BALL_SIZE
        self.x = SCREEN_WIDTH // 2 - self.size // 2
        self.y = SCREEN_HEIGHT // 2 - self.size // 2
        self.dx = random.choice([-4, 4])
        self.dy = -4

    def move(self):
        self.x += self.dx
        self.y += self.dy

    def bounce_x(self):
        self.dx *= -1

    def bounce_y(self):
        self.dy *= -1

    def reset(self):
        self.x = SCREEN_WIDTH // 2 - self.size // 2
        self.y = SCREEN_HEIGHT // 2 - self.size // 2
        self.dx = random.choice([-4, 4])
        self.dy = -4

    def draw(self, screen):
        pygame.draw.ellipse(screen, WHITE, (self.x, self.y, self.size, self.size))

class Brick:
    def __init__(self, x, y, hits_required=1):
        self.x = x
        self.y = y
        self.width = BRICK_WIDTH
        self.height = BRICK_HEIGHT
        self.hits_required = hits_required  # 需要击打次数
        self.hits = 0  # 已击打次数
        # 根据需要击打次数设置颜色
        if hits_required == 1:
            self.color = RED
        elif hits_required == 2:
            self.color = GREEN
        elif hits_required == 3:
            self.color = BLUE
        else:
            self.color = YELLOW
        self.destroyed = False
        # 有几率掉落道具
        self.drop_powerup = random.random() < 0.3  # 30%几率掉落道具

    def hit(self):
        self.hits += 1
        if self.hits >= self.hits_required:
            self.destroyed = True
        # 根据剩余生命值改变颜色
        if self.hits == 1 and self.hits_required > 1:
            if self.hits_required == 2:
                self.color = RED  # 剩一次就碎的砖块变为红色
            elif self.hits_required == 3:
                self.color = YELLOW  # 剩两次的变为黄色
            elif self.hits_required == 4:
                self.color = ORANGE  # 剩三次的变为橙色

    def draw(self, screen):
        if not self.destroyed:
            pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
            pygame.draw.rect(screen, WHITE, (self.x, self.y, self.width, self.height), 2)


class PowerUp:
    def __init__(self, x, y, powerup_type):
        self.x = x
        self.y = y
        self.size = POWERUP_SIZE
        self.fall_speed = POWERUP_FALL_SPEED
        self.type = powerup_type  # 'expand': 扩大挡板, 'shrink': 缩小挡板, 'multi_ball': 多球
        self.active = True
        
        # 根据类型设置颜色
        if powerup_type == 'expand':
            self.color = CYAN
        elif powerup_type == 'shrink':
            self.color = PINK
        elif powerup_type == 'multi_ball':
            self.color = PURPLE
        else:
            self.color = WHITE

    def fall(self):
        self.y += self.fall_speed
        if self.y > SCREEN_HEIGHT:
            self.active = False

    def draw(self, screen):
        if self.active:
            pygame.draw.rect(screen, self.color, (self.x, self.y, self.size, self.size))

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("打砖块游戏")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        
        self.paddle = Paddle()
        self.ball = Ball()
        self.bricks = []
        self.powerups = []  # 道具列表
        self.particles = []  # 粒子列表
        self.score = 0
        self.lives = 3
        self.current_level = 1  # 当前关卡
        self.high_score = self.load_high_score()  # 加载最高分
        
        # 加载音效
        self.sounds = load_sounds()
        
        # 创建当前关卡的砖块
        self.create_bricks()

    def load_high_score(self):
        """从文件加载最高分"""
        try:
            with open('high_score.json', 'r') as f:
                data = json.load(f)
                return data.get('high_score', 0)
        except FileNotFoundError:
            return 0

    def save_high_score(self):
        """保存最高分到文件"""
        with open('high_score.json', 'w') as f:
            json.dump({'high_score': self.high_score}, f)

    def create_bricks(self):
        """根据当前关卡创建不同布局的砖块"""
        self.bricks = []
        
        if self.current_level == 1:
            # 第一关：简单布局
            for row in range(BRICK_ROWS):
                for col in range(BRICK_COLS):
                    brick_x = col * (BRICK_WIDTH + 5) + 35
                    brick_y = row * (BRICK_HEIGHT + 5) + 50
                    # 为不同行设置不同生命值的砖块
                    if row == 0:
                        hits_required = 3  # 第一行砖块需要击打3次
                    elif row == 1:
                        hits_required = 2  # 第二行砖块需要击打2次
                    else:
                        hits_required = 1  # 其他行砖块只需击打1次
                    self.bricks.append(Brick(brick_x, brick_y, hits_required))
        
        elif self.current_level == 2:
            # 第二关：菱形布局
            center_x = SCREEN_WIDTH // 2 - (BRICK_COLS // 2) * (BRICK_WIDTH + 5)
            for row in range(BRICK_ROWS):
                offset = abs(BRICK_ROWS // 2 - row) * (BRICK_WIDTH + 5) // 2
                cols_in_row = BRICK_COLS - 2 * (row if row < BRICK_ROWS // 2 else BRICK_ROWS - 1 - row)
                start_col = (BRICK_COLS - cols_in_row) // 2
                
                for col in range(cols_in_row):
                    brick_x = center_x + (start_col + col) * (BRICK_WIDTH + 5) + offset
                    brick_y = row * (BRICK_HEIGHT + 5) + 50
                    
                    # 随机分配生命值
                    hits_required = random.randint(1, 2)
                    self.bricks.append(Brick(brick_x, brick_y, hits_required))
        
        elif self.current_level == 3:
            # 第三关：弧形布局
            center_x = SCREEN_WIDTH // 2
            center_y = SCREEN_HEIGHT // 3
            radius_x = 200
            radius_y = 80
            
            angle_step = 3.14159 / BRICK_COLS  # 半圆分布
            
            for row in range(BRICK_ROWS):
                for col in range(BRICK_COLS):
                    angle = col * angle_step
                    brick_x = int(center_x + radius_x * math.cos(angle) - BRICK_WIDTH // 2)
                    brick_y = int(center_y + radius_y * math.sin(angle) + row * (BRICK_HEIGHT + 5))
                    
                    # 确保砖块在屏幕范围内
                    if 10 <= brick_x <= SCREEN_WIDTH - BRICK_WIDTH - 10:
                        # 随机分配生命值
                        hits_required = random.randint(1, 3)
                        self.bricks.append(Brick(brick_x, brick_y, hits_required))

    def handle_collisions(self):
        # 检测球与墙壁碰撞
        wall_bounced = False
        if self.ball.x <= 0 or self.ball.x >= SCREEN_WIDTH - self.ball.size:
            self.ball.bounce_x()
            self.sounds['wall_hit'].play()  # 播放墙壁碰撞音效
            wall_bounced = True
        if self.ball.y <= 0:
            self.ball.bounce_y()
            self.sounds['wall_hit'].play()  # 播放墙壁碰撞音效
            wall_bounced = True
        
        # 检测球与挡板碰撞
        if (self.ball.y + self.ball.size >= self.paddle.y and 
            self.ball.x + self.ball.size >= self.paddle.x and 
            self.ball.x <= self.paddle.x + self.paddle.width and
            not wall_bounced):  # 避免重复播放音效
            self.ball.bounce_y()
            self.sounds['paddle_hit'].play()  # 播放挡板碰撞音效
        
        # 检测球与砖块碰撞
        brick_hit = False
        for brick in self.bricks:
            if not brick.destroyed:
                if (self.ball.x + self.ball.size >= brick.x and 
                    self.ball.x <= brick.x + brick.width and 
                    self.ball.y + self.ball.size >= brick.y and 
                    self.ball.y <= brick.y + brick.height):
                    brick.hit()  # 调用hit方法而不是直接设置destroyed
                    self.ball.bounce_y()
                    self.score += 10
                    
                    # 如果砖块被摧毁，则生成粒子效果
                    if brick.destroyed:
                        self.create_brick_particles(brick.x + brick.width//2, 
                                                   brick.y + brick.height//2, 
                                                   brick.color)
                        
                        # 如果砖块有几率掉落道具，则生成道具
                        if brick.drop_powerup:
                            # 随机选择道具类型
                            powerup_type = random.choice(['expand', 'shrink', 'multi_ball'])
                            powerup = PowerUp(brick.x + brick.width//2 - POWERUP_SIZE//2, 
                                             brick.y + brick.height//2 - POWERUP_SIZE//2, 
                                             powerup_type)
                            self.powerups.append(powerup)
                    
                    self.sounds['brick_hit'].play()  # 播放砖块碰撞音效
                    self.sounds['score_up'].play()   # 播做得分音效
                    brick_hit = True
                    break  # 避免一次碰撞触发多个砖块

        # 检测球是否掉出屏幕底部
        if self.ball.y > SCREEN_HEIGHT:
            self.lives -= 1
            if self.lives > 0:
                self.ball.reset()
            else:
                self.game_over()

    def game_over(self):
        # 更新最高分
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()
            print(f"新纪录！最终得分: {self.score}")
        else:
            print(f"游戏结束！最终得分: {self.score}")
        pygame.quit()
        sys.exit()

    def update(self):
        self.ball.move()
        self.handle_collisions()
        
        # 更新所有道具
        for powerup in self.powerups[:]:  # 使用副本避免在迭代时修改列表
            powerup.fall()
            # 检测道具与挡板的碰撞
            if (powerup.active and
                powerup.y + powerup.size >= self.paddle.y and
                powerup.x + powerup.size >= self.paddle.x and
                powerup.x <= self.paddle.x + self.paddle.width):
                
                # 应用道具效果
                self.apply_powerup(powerup.type)
                powerup.active = False  # 设置道具失效
                self.powerups.remove(powerup)  # 移除道具

        # 更新所有粒子
        for particle in self.particles[:]:
            particle.update()
            if not particle.is_alive():
                self.particles.remove(particle)

        # 移除不在屏幕上的道具
        self.powerups = [p for p in self.powerups if p.active]

        # 检查是否所有砖块都被消除
        all_destroyed = all(brick.destroyed for brick in self.bricks)
        if all_destroyed:
            if self.current_level < LEVEL_COUNT:
                # 进入下一关
                self.current_level += 1
                self.ball.reset()  # 重置球的位置
                self.create_bricks()  # 创建新关卡的砖块
                # 重置挡板大小为默认大小
                self.paddle.width = PADDLE_WIDTH
                print(f"进入第 {self.current_level} 关！")
            else:
                # 更新最高分
                if self.score > self.high_score:
                    self.high_score = self.score
                    self.save_high_score()
                    print(f"恭喜通关！新纪录: {self.score}")
                else:
                    print(f"恭喜通关！最终得分: {self.score}")
                pygame.quit()
                sys.exit()

    def apply_powerup(self, powerup_type):
        """应用道具效果"""
        if powerup_type == 'expand':
            # 扩大挡板
            self.paddle.width = min(self.paddle.width + 30, 200)  # 限制最大宽度
            self.sounds['score_up'].play()  # 播放道具音效
        elif powerup_type == 'shrink':
            # 缩小挡板
            self.paddle.width = max(self.paddle.width - 30, 50)   # 限制最小宽度
            self.sounds['wall_hit'].play()  # 播放道具音效
        elif powerup_type == 'multi_ball':
            # 多球模式（简化版 - 增加分数）
            self.score += 50
            self.sounds['paddle_hit'].play()  # 播放道具音效

    def create_brick_particles(self, x, y, color):
        """创建砖块破碎时的粒子效果"""
        for _ in range(PARTICLE_COUNT):
            particle = Particle(x, y, color)
            self.particles.append(particle)

    def draw(self):
        self.screen.fill(BLACK)
        
        # 绘制游戏元素
        self.paddle.draw(self.screen)
        self.ball.draw(self.screen)
        
        for brick in self.bricks:
            brick.draw(self.screen)
        
        # 绘制道具
        for powerup in self.powerups:
            powerup.draw(self.screen)
        
        # 绘制粒子
        for particle in self.particles:
            particle.draw(self.screen)
        
        # 绘制分数、生命值、关卡和最高分
        score_text = self.font.render(f"分数: {self.score}", True, WHITE)
        lives_text = self.font.render(f"生命: {self.lives}", True, WHITE)
        level_text = self.font.render(f"关卡: {self.current_level}/{LEVEL_COUNT}", True, WHITE)
        high_score_text = self.font.render(f"最高分: {self.high_score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(lives_text, (SCREEN_WIDTH - 120, 10))
        self.screen.blit(level_text, (SCREEN_WIDTH // 2 - 60, 10))
        self.screen.blit(high_score_text, (10, 50))  # 在分数下方显示最高分
        
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                self.paddle.move('left')
            if keys[pygame.K_RIGHT]:
                self.paddle.move('right')

            self.update()
            self.draw()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()