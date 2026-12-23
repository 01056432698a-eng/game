"""
몽글몽글 비치발리볼 (pygame)

설치:  pip install pygame
실행:  python monggle_volleyball.py

1P : A/D 이동, W 점프, S 아래 조준, SPACE 스파이크(공중) / 슬라이딩(땅)
2P : ←/→ 이동, ↑ 점프, ↓ 아래 조준, ENTER 스파이크 / 슬라이딩
공통: R 메뉴로, ESC 종료
"""
import random
import sys

import pygame

# ---------------- 설정 ----------------
WIDTH, HEIGHT = 800, 500
FPS = 60
GROUND = 440
NET = pygame.Rect(WIDTH // 2 - 5, 270, 10, GROUND - 270)

PLAYER_R = 38
PLAYER_SPEED = 6
JUMP_POWER = 14
PLAYER_GRAVITY = 0.7
SLIDE_SPEED = 11
SLIDE_TIME = 18

BALL_R = 24
BALL_GRAVITY = 0.35
BALL_MAX_SPEED = 16
WIN_SCORE = 15

SKY = (135, 206, 250)
SEA = (40, 130, 200)
SAND = (240, 214, 150)
WHITE = (255, 255, 255)
BLACK = (30, 30, 40)
RED = (235, 80, 80)
MINT = (80, 200, 170)
PURPLE = (160, 120, 220)
ORANGE = (255, 150, 60)


def clamp(value, low, high):
    return max(low, min(high, value))


class Player:
    def __init__(self, side, color, keys):
        self.side = side          # -1: 왼쪽, 1: 오른쪽
        self.color = color
        self.keys = keys          # (왼쪽, 오른쪽, 점프, 아래, 공격)
        self.reset()

    def reset(self):
        self.x = 150 if self.side < 0 else WIDTH - 150
        self.y = GROUND - PLAYER_R
        self.vx = self.vy = 0
        self.slide = 0            # 남은 슬라이딩 프레임
        self.spike = 0            # 남은 스파이크 판정 프레임
        self.cooldown = 0         # 연속 충돌 방지

    @property
    def on_ground(self):
        return self.y >= GROUND - PLAYER_R

    def read_keyboard(self, pressed):
        left, right, jump, down, attack = self.keys
        return {
            "move": int(pressed[right]) - int(pressed[left]),
            "jump": pressed[jump],
            "down": pressed[down],
            "attack": pressed[attack],
        }

    def update(self, cmd):
        if self.slide > 0:
            self.slide -= 1
        else:
            self.vx = cmd["move"] * PLAYER_SPEED
            if self.on_ground:
                if cmd["attack"] and cmd["move"]:
                    self.slide = SLIDE_TIME
                    self.vx = cmd["move"] * SLIDE_SPEED
                elif cmd["jump"]:
                    self.vy = -JUMP_POWER

        if cmd["attack"] and not self.on_ground:
            self.spike = 8
        elif self.spike > 0:
            self.spike -= 1

        self.vy += PLAYER_GRAVITY
        self.x += self.vx
        self.y += self.vy
        if self.y >= GROUND - PLAYER_R:
            self.y = GROUND - PLAYER_R
            self.vy = 0
            self.spike = 0

        if self.side < 0:
            self.x = clamp(self.x, PLAYER_R, NET.left - PLAYER_R)
        else:
            self.x = clamp(self.x, NET.right + PLAYER_R, WIDTH - PLAYER_R)

        if self.cooldown > 0:
            self.cooldown -= 1

    def draw(self, screen, ball):
        x, y, r = int(self.x), int(self.y), PLAYER_R
        if self.slide > 0:
            body = pygame.Rect(0, 0, r * 2 + 24, r + 14)
            body.midbottom = (x, GROUND)
            pygame.draw.ellipse(screen, self.color, body)
            eye_y = body.centery - 6
        else:
            pygame.draw.circle(screen, self.color, (x, y), r)
            # 머리 위 새싹
            pygame.draw.line(screen, (60, 140, 60), (x, y - r), (x, y - r - 12), 4)
            pygame.draw.ellipse(screen, (90, 190, 80), (x - 2, y - r - 18, 18, 10))
            eye_y = y - 8

        # 눈동자는 공을 바라본다
        look = clamp((ball.x - x) / 60, -3, 3)
        for dx in (-13, 13):
            pygame.draw.circle(screen, WHITE, (x + dx, eye_y), 9)
            pygame.draw.circle(screen, BLACK, (int(x + dx + look), eye_y), 5)
        pygame.draw.arc(screen, BLACK, (x - 9, eye_y + 6, 18, 14), 3.34, 6.08, 3)

        if self.spike > 0:
            pygame.draw.circle(screen, WHITE, (x, y), r + 6, 3)


class Ball:
    def __init__(self):
        self.reset(-1)

    def reset(self, side):
        """side 쪽 선수 머리 위에서 서브"""
        self.x = 150 if side < 0 else WIDTH - 150
        self.y = 100
        self.vx = self.vy = 0
        self.power = 0            # 스파이크 잔상 시간
        self.trail = []

    def update(self):
        """한 프레임 이동. 바닥에 닿으면 True"""
        self.vy += BALL_GRAVITY
        self.vx = clamp(self.vx, -BALL_MAX_SPEED, BALL_MAX_SPEED)
        self.vy = clamp(self.vy, -BALL_MAX_SPEED, BALL_MAX_SPEED)
        self.x += self.vx
        self.y += self.vy

        if self.x < BALL_R:
            self.x, self.vx = BALL_R, abs(self.vx)
        elif self.x > WIDTH - BALL_R:
            self.x, self.vx = WIDTH - BALL_R, -abs(self.vx)
        if self.y < BALL_R:
            self.y, self.vy = BALL_R, abs(self.vy)

        self.collide_net()

        if self.power > 0:
            self.power -= 1
            self.trail = (self.trail + [(int(self.x), int(self.y))])[-6:]
        else:
            self.trail = []

        if self.y >= GROUND - BALL_R:
            self.y = GROUND - BALL_R
            return True
        return False

    def collide_net(self):
        near_x = clamp(self.x, NET.left, NET.right)
        near_y = clamp(self.y, NET.top, NET.bottom)
        dx, dy = self.x - near_x, self.y - near_y
        dist = (dx * dx + dy * dy) ** 0.5
        if dist >= BALL_R:
            return
        if dist == 0:             # 공 중심이 네트 안에 들어간 경우
            nx, ny, dist = (-1 if self.vx > 0 else 1), 0, 0
            self.x = NET.centerx + nx * (NET.width / 2 + BALL_R)
        else:
            nx, ny = dx / dist, dy / dist
            self.x += nx * (BALL_R - dist)
            self.y += ny * (BALL_R - dist)
        dot = self.vx * nx + self.vy * ny
        if dot < 0:
            self.vx -= 1.9 * dot * nx
            self.vy -= 1.9 * dot * ny

    def collide_player(self, p, cmd):
        dx, dy = self.x - p.x, self.y - p.y
        dist = (dx * dx + dy * dy) ** 0.5
        reach = BALL_R + PLAYER_R
        if dist >= reach or p.cooldown > 0:
            return
        nx, ny = (dx / dist, dy / dist) if dist else (0, -1)
        self.x = p.x + nx * reach
        self.y = min(p.y + ny * reach, GROUND - BALL_R - 1)
        p.cooldown = 10

        if p.spike > 0:           # 스파이크!
            self.vx = -p.side * 14
            if cmd["jump"]:
                self.vy = -8
            elif cmd["down"]:
                self.vy = 9
            else:
                self.vy = -1
            self.power = 30
        else:                     # 일반 리시브
            self.vx = nx * 8 + p.vx * 0.3
            self.vy = min(ny * 8, -9)
            if abs(self.vx) < 1:
                self.vx = -p.side * 1.5
            self.power = 0

    def draw(self, screen):
        for i, pos in enumerate(self.trail):
            pygame.draw.circle(screen, ORANGE, pos, 6 + i * 3)
        x, y = int(self.x), int(self.y)
        pygame.draw.circle(screen, WHITE, (x, y), BALL_R)
        pygame.draw.circle(screen, RED, (x, y), BALL_R, 4)
        pygame.draw.line(screen, SEA, (x - BALL_R + 4, y), (x + BALL_R - 4, y), 4)
        pygame.draw.line(screen, ORANGE, (x, y - BALL_R + 4), (x, y + BALL_R - 4), 4)
        # 공이 높이 있어도 위치를 알 수 있는 그림자
        pygame.draw.ellipse(screen, (200, 175, 115), (x - 18, GROUND - 4, 36, 8))


def predict_landing(ball):
    """선수가 건드리지 않을 때 공이 떨어질 x좌표"""
    ghost = Ball()
    ghost.x, ghost.y, ghost.vx, ghost.vy = ball.x, ball.y, ball.vx, ball.vy
    for _ in range(300):
        if ghost.update():
            break
    return ghost.x


def computer_command(me, ball, error):
    cmd = {"move": 0, "jump": False, "down": False, "attack": False}
    landing = predict_landing(ball)
    if landing > NET.centerx:
        target = landing + 24 + error     # 공보다 약간 뒤에 서야 앞으로 넘어간다
    else:
        target = WIDTH - 200
    if abs(target - me.x) > 6:
        cmd["move"] = 1 if target > me.x else -1

    close = abs(ball.x - me.x) < 80
    if close and ball.x > NET.centerx and 150 < ball.y < 300 and ball.vy > 0:
        cmd["jump"] = me.on_ground
    if not me.on_ground and abs(ball.x - me.x) < 75 and abs(ball.y - me.y) < 85:
        cmd["attack"] = True
    return cmd


def draw_background(screen):
    screen.fill(SKY)
    pygame.draw.circle(screen, (255, 230, 90), (690, 80), 40)
    for cx, cy in ((130, 90), (380, 60), (560, 140)):
        for dx, dy, r in ((-30, 8, 22), (0, 0, 32), (32, 8, 24)):
            pygame.draw.circle(screen, WHITE, (cx + dx, cy + dy), r)
    pygame.draw.rect(screen, SEA, (0, 340, WIDTH, GROUND - 340))
    pygame.draw.rect(screen, SAND, (0, GROUND, WIDTH, HEIGHT - GROUND))
    pygame.draw.rect(screen, (120, 80, 50), NET)
    pygame.draw.circle(screen, RED, (NET.centerx, NET.top), 8)


def draw_text(screen, font, text, center, color=BLACK):
    image = font.render(text, True, color)
    screen.blit(image, image.get_rect(center=center))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("몽글몽글 비치발리볼")
    clock = pygame.time.Clock()

    korean = "malgungothic,applesdgothicneo,nanumgothic,notosanscjkkr"
    big = pygame.font.SysFont(korean, 52, bold=True)
    small = pygame.font.SysFont(korean, 24)

    p1 = Player(-1, MINT, (pygame.K_a, pygame.K_d, pygame.K_w,
                           pygame.K_s, pygame.K_SPACE))
    p2 = Player(1, PURPLE, (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP,
                            pygame.K_DOWN, pygame.K_RETURN))
    ball = Ball()
    score = [0, 0]
    state = "menu"                # menu / ready / play / point / over
    vs_computer = True
    timer = 0
    server = -1
    error = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_r:
                state = "menu"
            elif state == "menu" and event.key in (pygame.K_1, pygame.K_2):
                vs_computer = event.key == pygame.K_1
                score = [0, 0]
                server = -1
                p1.reset()
                p2.reset()
                ball.reset(server)
                state, timer = "ready", 60

        if state in ("ready", "play", "point"):
            pressed = pygame.key.get_pressed()
            cmd1 = p1.read_keyboard(pressed)
            if vs_computer:
                cmd2 = computer_command(p2, ball, error)
            else:
                cmd2 = p2.read_keyboard(pressed)
            p1.update(cmd1)
            p2.update(cmd2)

            if state == "ready":
                timer -= 1
                if timer <= 0:
                    state = "play"
            elif state == "play":
                before = p1.cooldown
                ball.collide_player(p1, cmd1)
                if p1.cooldown != before:      # 내가 칠 때마다 컴퓨터의 실수 폭 변경
                    error = random.randint(-35, 35)
                ball.collide_player(p2, cmd2)
                if ball.update():
                    winner = 1 if ball.x < NET.centerx else 0
                    score[winner] += 1
                    server = -1 if winner == 0 else 1
                    state, timer = "point", 70
                    if score[winner] >= WIN_SCORE:
                        state = "over"
            else:                              # point: 잠깐 멈춤
                timer -= 1
                if timer <= 0:
                    p1.reset()
                    p2.reset()
                    ball.reset(server)
                    state, timer = "ready", 45

        draw_background(screen)
        p1.draw(screen, ball)
        p2.draw(screen, ball)
        ball.draw(screen)

        if state == "menu":
            draw_text(screen, big, "몽글몽글 비치발리볼", (WIDTH // 2, 130))
            draw_text(screen, small, "1 : 컴퓨터와 대결    2 : 둘이서 대결", (WIDTH // 2, 200))
            draw_text(screen, small, "1P: A D W S + SPACE    2P: 방향키 + ENTER",
                      (WIDTH // 2, 240))
        else:
            draw_text(screen, big, str(score[0]), (80, 50))
            draw_text(screen, big, str(score[1]), (WIDTH - 80, 50))
            if state == "ready":
                draw_text(screen, small, "준비!", (WIDTH // 2, 180))
            elif state == "over":
                if score[0] > score[1]:
                    message = "1P 승리!"
                else:
                    message = "컴퓨터 승리!" if vs_computer else "2P 승리!"
                draw_text(screen, big, message, (WIDTH // 2, 150), RED)
                draw_text(screen, small, "R 키를 눌러 메뉴로", (WIDTH // 2, 210))

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
