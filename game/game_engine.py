import pygame
import os
from .paddle import Paddle
from .ball import Ball

# Game Engine

WHITE = (255, 255, 255)

class GameEngine:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.paddle_width = 10
        self.paddle_height = 100

        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ball = Ball(width // 2, height // 2, 7, 7, width, height)

        self.player_score = 0
        self.ai_score = 0
        self.font = pygame.font.SysFont("Arial", 30)
        self.winning_score = 5  

        sounds_path = os.path.join(os.path.dirname(__file__), "sounds")
        self.paddle_sound = pygame.mixer.Sound(os.path.join(sounds_path, "paddle_hit.wav"))
        self.wall_sound = pygame.mixer.Sound(os.path.join(sounds_path, "wall_bounce.wav"))
        self.score_sound = pygame.mixer.Sound(os.path.join(sounds_path, "score.wav"))


    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.player.move(-10, self.height)
        if keys[pygame.K_s]:
            self.player.move(10, self.height)

    def check_game_over(self, screen):
        if self.player_score >= self.winning_score or self.ai_score >= self.winning_score:
            # Determine winner
            if self.player_score >= self.winning_score:
                message = "Player Wins!"
            else:
                message = "AI Wins!"

            # Render winner message
            screen.fill((0, 0, 0))
            text_surface = self.font.render(message, True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=(self.width // 2, self.height // 2 - 50))
            screen.blit(text_surface, text_rect)

            # Render replay options
            options = [
                "Press 3 for Best of 3",
                "Press 5 for Best of 5",
                "Press 7 for Best of 7",
                "Press ESC to Exit"
            ]
            for i, option in enumerate(options):
                opt_surface = self.font.render(option, True, (255, 255, 255))
                opt_rect = opt_surface.get_rect(center=(self.width // 2, self.height // 2 + i*40))
                screen.blit(opt_surface, opt_rect)

            pygame.display.flip()

            # Wait for user input
            waiting = True
            while waiting:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        exit()
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_3:
                            self.winning_score = 2  # Best of 3 → first to 2
                            waiting = False
                        elif event.key == pygame.K_5:
                            self.winning_score = 3  # Best of 5 → first to 3
                            waiting = False
                        elif event.key == pygame.K_7:
                            self.winning_score = 4  # Best of 7 → first to 4
                            waiting = False
                        elif event.key == pygame.K_ESCAPE:
                            pygame.quit()
                            exit()

            # Reset game for replay
            self.player_score = 0
            self.ai_score = 0
            self.ball.reset()



    def update(self, screen):
        self.ball.move()
        self.ball.check_collision(self.player, self.ai,engine =self)

        if self.ball.x <= 0:
                self.ai_score += 1
                self.ball.reset()
                self.score_sound.play()
        elif self.ball.x >= self.width:
                self.player_score += 1
                self.ball.reset()
                self.score_sound.play()


        self.ai.auto_track(self.ball, self.height)

        if screen:  # Only show message if screen is provided
            self.check_game_over(screen)

    

    def render(self, screen):
        # Draw paddles and ball
        pygame.draw.rect(screen, WHITE, self.player.rect())
        pygame.draw.rect(screen, WHITE, self.ai.rect())
        pygame.draw.ellipse(screen, WHITE, self.ball.rect())
        pygame.draw.aaline(screen, WHITE, (self.width//2, 0), (self.width//2, self.height))

        # Draw score
        player_text = self.font.render(str(self.player_score), True, WHITE)
        ai_text = self.font.render(str(self.ai_score), True, WHITE)
        screen.blit(player_text, (self.width//4, 20))
        screen.blit(ai_text, (self.width * 3//4, 20))
