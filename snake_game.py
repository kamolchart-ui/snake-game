import random
import sys

import pygame

# -------------------------------
# ค่าคงที่สำหรับตั้งค่าเกม
# -------------------------------
CELL_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 20
SCREEN_WIDTH = GRID_WIDTH * CELL_SIZE
SCREEN_HEIGHT = GRID_HEIGHT * CELL_SIZE

FPS_START = 8          # ความเร็วเริ่มต้นของงู
FPS_INCREASE = 1       # ความเร็วที่เพิ่มขึ้นทุกครั้งที่กินอาหาร
MAX_FPS = 25           # จำกัดความเร็วสูงสุดเพื่อไม่ให้เร็วเกินไป

# กำหนดสีที่ใช้ในเกม
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (34, 177, 76)
DARK_GREEN = (0, 100, 0)
RED = (220, 20, 60)
GRAY = (40, 40, 40)


def random_food_position(snake):
    """สุ่มตำแหน่งอาหารใหม่ โดยไม่ให้ซ้อนกับตัวงู"""
    while True:
        pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
        if pos not in snake:
            return pos


def draw_grid(surface):
    """วาดเส้นกริดเพื่อช่วยให้มองตำแหน่งในเกมชัดขึ้น"""
    for x in range(0, SCREEN_WIDTH, CELL_SIZE):
        pygame.draw.line(surface, GRAY, (x, 0), (x, SCREEN_HEIGHT))
    for y in range(0, SCREEN_HEIGHT, CELL_SIZE):
        pygame.draw.line(surface, GRAY, (0, y), (SCREEN_WIDTH, y))


def draw_snake(surface, snake):
    """วาดงู โดยให้หัวมีสีต่างจากลำตัว"""
    for i, (x, y) in enumerate(snake):
        rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        color = DARK_GREEN if i == 0 else GREEN
        pygame.draw.rect(surface, color, rect)
        pygame.draw.rect(surface, BLACK, rect, 1)


def draw_food(surface, food):
    """วาดอาหารเป็นสี่เหลี่ยมสีแดง"""
    x, y = food
    rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    pygame.draw.rect(surface, RED, rect)
    pygame.draw.rect(surface, BLACK, rect, 1)


def draw_score(surface, score, speed, font):
    """แสดงคะแนนและความเร็วปัจจุบัน"""
    score_text = font.render(f"Score: {score}", True, WHITE)
    speed_text = font.render(f"Speed: {speed}", True, WHITE)
    surface.blit(score_text, (10, 8))
    surface.blit(speed_text, (SCREEN_WIDTH - 120, 8))


def show_game_over(surface, score, font_big, font_small):
    """แสดงหน้าจอ Game Over เมื่อจบเกม"""
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    surface.blit(overlay, (0, 0))

    game_over_text = font_big.render("Game Over", True, WHITE)
    final_score_text = font_small.render(f"คะแนนสุดท้าย: {score}", True, WHITE)
    restart_text = font_small.render("กด R เพื่อเริ่มใหม่ หรือกด Q เพื่อออก", True, WHITE)

    surface.blit(
        game_over_text,
        (
            (SCREEN_WIDTH - game_over_text.get_width()) // 2,
            SCREEN_HEIGHT // 2 - 70,
        ),
    )
    surface.blit(
        final_score_text,
        (
            (SCREEN_WIDTH - final_score_text.get_width()) // 2,
            SCREEN_HEIGHT // 2 - 15,
        ),
    )
    surface.blit(
        restart_text,
        (
            (SCREEN_WIDTH - restart_text.get_width()) // 2,
            SCREEN_HEIGHT // 2 + 25,
        ),
    )


def reset_game():
    """สร้างสถานะเริ่มต้นของเกมใหม่"""
    snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
    direction = (1, 0)
    food = random_food_position(snake)
    score = 0
    speed = FPS_START
    game_over = False
    return snake, direction, food, score, speed, game_over


def main():
    pygame.init()
    pygame.display.set_caption("Snake Game (Pygame)")

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 24)
    font_small = pygame.font.SysFont("consolas", 30)
    font_big = pygame.font.SysFont("consolas", 64, bold=True)

    snake, direction, food, score, speed, game_over = reset_game()

    running = True
    while running:
        # รับเหตุการณ์จากผู้ใช้ เช่น กดปุ่ม, ปิดหน้าต่าง
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                # เมื่อเกมจบ ให้รองรับปุ่มเริ่มใหม่หรือออกเกม
                if game_over:
                    if event.key == pygame.K_r:
                        snake, direction, food, score, speed, game_over = reset_game()
                    elif event.key == pygame.K_q:
                        running = False
                    continue

                # ป้องกันไม่ให้งูกลับทิศ 180 องศาทันที
                if event.key in (pygame.K_UP, pygame.K_w) and direction != (0, 1):
                    direction = (0, -1)
                elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -1):
                    direction = (0, 1)
                elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (1, 0):
                    direction = (-1, 0)
                elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0):
                    direction = (1, 0)

        # อัปเดตตำแหน่งงูเฉพาะตอนที่เกมยังไม่จบ
        if not game_over:
            head_x, head_y = snake[0]
            dx, dy = direction
            new_head = (head_x + dx, head_y + dy)

            # เงื่อนไขแพ้: ชนกำแพง
            hit_wall = (
                new_head[0] < 0
                or new_head[0] >= GRID_WIDTH
                or new_head[1] < 0
                or new_head[1] >= GRID_HEIGHT
            )

            # เงื่อนไขแพ้: ชนตัวเอง
            hit_self = new_head in snake

            if hit_wall or hit_self:
                game_over = True
            else:
                snake.insert(0, new_head)

                # ถ้ากินอาหาร: เพิ่มคะแนน, เพิ่มความเร็ว, และสุ่มอาหารใหม่
                if new_head == food:
                    score += 1
                    speed = min(MAX_FPS, speed + FPS_INCREASE)
                    food = random_food_position(snake)
                else:
                    # ถ้าไม่กินอาหาร ให้ตัดหางออกเพื่อคงความยาวเดิม
                    snake.pop()

        # วาดทุกองค์ประกอบลงหน้าจอ
        screen.fill(BLACK)
        draw_grid(screen)
        draw_snake(screen, snake)
        draw_food(screen, food)
        draw_score(screen, score, speed, font)

        if game_over:
            show_game_over(screen, score, font_big, font_small)

        pygame.display.flip()
        clock.tick(speed)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
