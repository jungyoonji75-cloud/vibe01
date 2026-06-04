import pygame
import sys

# 게임 초기화
pygame.init()

WIDTH, HEIGHT = 800, 600
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("블럭 깨기 게임")

# 색 정의
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 150, 255)
RED = (255, 80, 80)
GREEN = (80, 220, 120)
YELLOW = (255, 220, 80)

# 패들
PADDLE_WIDTH = 120
PADDLE_HEIGHT = 20
paddle_x = (WIDTH - PADDLE_WIDTH) // 2
paddle_y = HEIGHT - 40
paddle_speed = 8

# 공
BALL_RADIUS = 10
ball_x = WIDTH // 2
ball_y = HEIGHT // 2
ball_speed_x = 5
ball_speed_y = -5

# 벽돌
BRICK_ROWS = 5
BRICK_COLS = 10
BRICK_WIDTH = 70
BRICK_HEIGHT = 25
BRICK_PADDING = 10
BRICK_OFFSET_TOP = 60
BRICK_OFFSET_LEFT = 35

bricks = []
for row in range(BRICK_ROWS):
    brick_row = []
    for col in range(BRICK_COLS):
        brick_x = BRICK_OFFSET_LEFT + col * (BRICK_WIDTH + BRICK_PADDING)
        brick_y = BRICK_OFFSET_TOP + row * (BRICK_HEIGHT + BRICK_PADDING)
        brick_row.append(pygame.Rect(brick_x, brick_y, BRICK_WIDTH, BRICK_HEIGHT))
    bricks.append(brick_row)

font = pygame.font.SysFont(None, 36)
clock = pygame.time.Clock()

score = 0
lives = 3
running = True

def draw_text(text, x, y, color=WHITE):
    rendered = font.render(text, True, color)
    SCREEN.blit(rendered, (x, y))

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and paddle_x > 0:
        paddle_x -= paddle_speed
    if keys[pygame.K_RIGHT] and paddle_x < WIDTH - PADDLE_WIDTH:
        paddle_x += paddle_speed

    ball_x += ball_speed_x
    ball_y += ball_speed_y

    # 벽 충돌
    if ball_x - BALL_RADIUS <= 0 or ball_x + BALL_RADIUS >= WIDTH:
        ball_speed_x *= -1
    if ball_y - BALL_RADIUS <= 0:
        ball_speed_y *= -1

    # 패들 충돌
    paddle_rect = pygame.Rect(paddle_x, paddle_y, PADDLE_WIDTH, PADDLE_HEIGHT)
    ball_rect = pygame.Rect(ball_x - BALL_RADIUS, ball_y - BALL_RADIUS, BALL_RADIUS * 2, BALL_RADIUS * 2)
    if ball_rect.colliderect(paddle_rect) and ball_speed_y > 0:
        ball_speed_y *= -1
        distance = (ball_x - (paddle_x + PADDLE_WIDTH / 2)) / (PADDLE_WIDTH / 2)
        ball_speed_x = distance * 6

    # 벽돌 충돌
    for row in bricks:
        for brick in row:
            if brick and ball_rect.colliderect(brick):
                row[row.index(brick)] = None
                ball_speed_y *= -1
                score += 10
                break

    # 공이 바닥에 닿으면 목숨 감소
    if ball_y - BALL_RADIUS > HEIGHT:
        lives -= 1
        ball_x, ball_y = WIDTH // 2, HEIGHT // 2
        ball_speed_x, ball_speed_y = 5, -5
        paddle_x = (WIDTH - PADDLE_WIDTH) // 2
        if lives <= 0:
            running = False

    SCREEN.fill(BLACK)
    pygame.draw.rect(SCREEN, BLUE, paddle_rect)
    pygame.draw.circle(SCREEN, YELLOW, (int(ball_x), int(ball_y)), BALL_RADIUS)

    for row_index, row in enumerate(bricks):
        for brick_index, brick in enumerate(row):
            if brick:
                color = RED if row_index % 2 == 0 else GREEN
                pygame.draw.rect(SCREEN, color, brick)
                pygame.draw.rect(SCREEN, WHITE, brick, 2)

    draw_text(f"점수: {score}", 20, 10)
    draw_text(f"목숨: {lives}", WIDTH - 140, 10)

    if all(brick is None for row in bricks for brick in row):
        draw_text("축하합니다! 모든 블럭을 깼습니다.", WIDTH // 2 - 230, HEIGHT // 2 - 20, YELLOW)
        pygame.display.flip()
        pygame.time.wait(3000)
        running = False

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()


