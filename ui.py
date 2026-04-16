import pygame
import threading
import time
from bot import ChatBot
from bidi.algorithm import get_display
import arabic_reshaper

pygame.init()

WIDTH, HEIGHT     = 820, 700
HEADER_H          = 75
INPUT_H           = 65
CHAT_PADDING      = 16
BUBBLE_MAX_WIDTH  = int(WIDTH * 0.68)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Safe Space 💙")
clock  = pygame.time.Clock()

try:
    font       = pygame.font.Font("Arial.ttf", 19)
    font_bold  = pygame.font.Font("Arial.ttf", 22)
    font_small = pygame.font.Font("Arial.ttf", 14)
except FileNotFoundError:
    font       = pygame.font.SysFont("arial", 19)
    font_bold  = pygame.font.SysFont("arial", 22)
    font_small = pygame.font.SysFont("arial", 14)


BG            = (15, 17, 30)
HEADER_BG     = (22, 25, 48)
HEADER_BORDER = (50, 60, 120)
USER_BG       = (37, 99, 235)
BOT_BG        = (30, 38, 68)
TEXT_WHITE    = (240, 242, 255)
TEXT_GRAY     = (140, 150, 180)
INPUT_BG      = (22, 25, 48)
INPUT_BORDER  = (60, 70, 130)
INPUT_ACTIVE  = (80, 120, 255)
CRISIS_BG     = (90, 20, 20)
CRISIS_BORDER = (220, 60, 60)
PLACEHOLDER   = (70, 80, 110)
THINKING_DOT  = (80, 120, 255)

bot          = ChatBot()
input_text   = ""
chat_history = []
bot_thinking = False
scroll_y     = 0
input_active = True

def fix_rtl(text: str) -> str:
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)

def is_rtl(text: str) -> bool:
    return any('\u0590' <= c <= '\u05FF' or '\u0600' <= c <= '\u06FF' for c in text)

def wrap_text(text: str, max_w: int, fnt=None) -> list[str]:
    if fnt is None:
        fnt = font
    words  = text.split(" ")
    lines  = []
    cur    = ""
    for word in words:
        test = cur + word + " "
        if fnt.size(fix_rtl(test))[0] > max_w and cur:
            lines.append(cur.rstrip())
            cur = word + " "
        else:
            cur = test
    if cur.strip():
        lines.append(cur.rstrip())
    return lines if lines else [""]

def bubble_height(text: str, max_w: int) -> int:
    lines = wrap_text(text, max_w - 32)
    return len(lines) * 26 + 20

def total_chat_height() -> int:
    h = CHAT_PADDING
    for msg in chat_history:
        bw = BUBBLE_MAX_WIDTH
        h += bubble_height(msg["text"], bw) + 10
    return h


def draw_rounded_rect(surf, color, rect, radius=14, border_color=None, border_w=2):
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    if border_color:
        pygame.draw.rect(surf, border_color, rect, border_w, border_radius=radius)

def draw_header():
    pygame.draw.rect(screen, HEADER_BG, (0, 0, WIDTH, HEADER_H))
    pygame.draw.line(screen, HEADER_BORDER, (0, HEADER_H), (WIDTH, HEADER_H), 2)

    pygame.draw.circle(screen, (50, 220, 120), (24, HEADER_H // 2), 7)

    title = font_bold.render(fix_rtl("חבר שתמיד כאן"), True, TEXT_WHITE)
    sub   = font_small.render(fix_rtl("מרחב בטוח – אתה לא לבד"), True, TEXT_GRAY)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 12))
    screen.blit(sub,   (WIDTH // 2 - sub.get_width()   // 2, 44))

def draw_bubble(msg: dict, y: int) -> int:
    text     = msg["text"]
    is_user  = msg["sender"] == "user"
    crisis   = msg.get("crisis", False)

    bw       = BUBBLE_MAX_WIDTH
    lines    = wrap_text(text, bw - 32)
    bh       = len(lines) * 26 + 20

    if is_user:
        bx = WIDTH - bw - CHAT_PADDING
        bg = USER_BG
        bc = None
    else:
        bx = CHAT_PADDING
        bg = CRISIS_BG   if crisis else BOT_BG
        bc = CRISIS_BORDER if crisis else None

    rect = pygame.Rect(bx, y, bw, bh)
    draw_rounded_rect(screen, bg, rect, radius=16, border_color=bc, border_w=2 if bc else 0)

    for i, line in enumerate(lines):
        fixed  = fix_rtl(line)
        rtl    = is_rtl(line)
        surf   = font.render(fixed, True, TEXT_WHITE)
        if rtl:
            tx = bx + bw - surf.get_width() - 16
        else:
            tx = bx + 16
        screen.blit(surf, (tx, y + 10 + i * 26))

    return bh

def draw_chat():
    chat_area_top = HEADER_H
    chat_area_bot = HEIGHT - INPUT_H

    clip_rect = pygame.Rect(0, chat_area_top, WIDTH, chat_area_bot - chat_area_top)
    screen.set_clip(clip_rect)

    y = chat_area_top + CHAT_PADDING + scroll_y
    for msg in chat_history:
        bh = draw_bubble(msg, y)
        y += bh + 10

    screen.set_clip(None)

def draw_thinking_indicator():
    if not bot_thinking:
        return
    t     = time.time()
    base_x = CHAT_PADDING + 14
    base_y = HEIGHT - INPUT_H - 28
    for i in range(3):
        alpha = 0.5 + 0.5 * abs(((t * 2 + i * 0.4) % 2) - 1)
        r, g, b = THINKING_DOT
        c = (int(r * alpha), int(g * alpha), int(b * alpha))
        pygame.draw.circle(screen, c, (base_x + i * 14, base_y), 5)

def draw_input():
    pygame.draw.rect(screen, INPUT_BG, (0, HEIGHT - INPUT_H, WIDTH, INPUT_H))
    border_col = INPUT_ACTIVE if input_active else INPUT_BORDER
    pygame.draw.line(screen, border_col, (0, HEIGHT - INPUT_H), (WIDTH, HEIGHT - INPUT_H), 2)

    field_rect = pygame.Rect(14, HEIGHT - INPUT_H + 12, WIDTH - 28, 40)
    draw_rounded_rect(screen, (28, 32, 58), field_rect, radius=12,
                      border_color=border_col, border_w=2)

    display = input_text if input_text else ""
    if not input_text:
        ph = font.render(fix_rtl("כתוב משהו..."), True, PLACEHOLDER)
        screen.blit(ph, (field_rect.right - ph.get_width() - 12, field_rect.y + 10))
    else:
        fixed = fix_rtl(display)
        surf  = font.render(fixed, True, TEXT_WHITE)
        max_w = field_rect.width - 24
        x = field_rect.right - min(surf.get_width(), max_w) - 12
        screen.set_clip(field_rect)
        screen.blit(surf, (x, field_rect.y + 10))
        screen.set_clip(None)

    if input_active and int(time.time() * 2) % 2 == 0:
        fixed  = fix_rtl(input_text)
        tw     = font.size(fixed)[0]
        cur_x  = field_rect.right - min(tw, field_rect.width - 24) - 12 - 2
        pygame.draw.line(screen, INPUT_ACTIVE,
                         (cur_x, field_rect.y + 8),
                         (cur_x, field_rect.y + 32), 2)

def draw():
    screen.fill(BG)
    draw_header()
    draw_chat()
    draw_thinking_indicator()
    draw_input()
    pygame.display.flip()

def scroll_to_bottom():
    global scroll_y
    total = total_chat_height()
    chat_h = HEIGHT - HEADER_H - INPUT_H
    scroll_y = min(0, chat_h - total - CHAT_PADDING)

def get_bot_response(user_text: str):
    global bot_thinking, scroll_y
    bot_thinking = True
    time.sleep(0.6)

    response = bot.get_response(user_text)
    is_crisis = "1201" in response or "sahar.org.il" in response

    chat_history.append({"sender": "bot", "text": "", "crisis": is_crisis})
    bot_thinking = False

    displayed = ""
    for char in response:
        displayed += char
        chat_history[-1]["text"] = displayed
        scroll_to_bottom()
        time.sleep(0.018)

    scroll_to_bottom()

def send_message():
    global input_text
    text = input_text.strip()
    if not text:
        return
    chat_history.append({"sender": "user", "text": text})
    scroll_to_bottom()
    input_text = ""
    threading.Thread(target=get_bot_response, args=(text,), daemon=True).start()

def show_welcome():
    welcome = "היי, אני כאן בשבילך. איך אתה מרגיש היום?"
    chat_history.append({"sender": "bot", "text": "", "crisis": False})
    for char in welcome:
        chat_history[-1]["text"] += char
        time.sleep(0.02)

threading.Thread(target=show_welcome, daemon=True).start()

running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEWHEEL:
            scroll_y = min(0, scroll_y + event.y * 25)

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                if not bot_thinking:
                    send_message()

            elif event.key == pygame.K_BACKSPACE:
                if pygame.key.get_mods() & pygame.KMOD_CTRL:
                    parts = input_text.rstrip().rsplit(" ", 1)
                    input_text = parts[0] + " " if len(parts) > 1 else ""
                else:
                    input_text = input_text[:-1]

            else:
                if event.unicode and event.unicode.isprintable():
                    input_text += event.unicode

    draw()

pygame.quit()