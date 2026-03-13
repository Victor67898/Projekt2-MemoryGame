import tkinter as tk
import random
import colorsys
import json
import os
from datetime import datetime

# ----- Inställningar -----
ROWS = 4
COLS = 4

# ----- Spelklass -----
class MemoryGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Memory Spel")
        # Sätt ett större fönster vid start, storleken skalar med antalet rader/kolumner
        win_width = max(400, COLS * 120)
        win_height = max(400, ROWS * 120 + 80)
        self.root.geometry(f"{win_width}x{win_height}")

        # Sätt en trevlig bakgrundsfärg för fönstret
        self.root.configure(bg="#f0f4f8")

        self.moves = 0
        self.first_card = None
        self.second_card = None
        self.locked = False

        self.create_board()

        self.info_label = tk.Label(root, text="Drag: 0")
        self.info_label.grid(row=ROWS, column=0, columnspan=COLS)

        restart_btn = tk.Button(root, text="Starta om", command=self.restart_game)
        restart_btn.grid(row=ROWS+1, column=0, columnspan=COLS)

        # Highscore: ladda och visa
        self.highscores = self.load_highscores()
        self.highscore_label = tk.Label(root, text=self.highscores_text(), justify="left", bg="#f0f4f8")
        self.highscore_label.grid(row=ROWS+2, column=0, columnspan=COLS, pady=(6,0))

    def create_board(self):
        numbers = list(range(1, (ROWS*COLS)//2 + 1)) * 2
        random.shuffle(numbers)

        # 2D-lista med kortvärden
        self.board = []
        self.buttons = []
        self.labels = []
        # Skapa en färgkarta så varje siffra får en unik färg
        unique_vals = list(range(1, (ROWS*COLS)//2 + 1))
        num_colors = len(unique_vals)
        self.value_colors = {}
        for i, val in enumerate(unique_vals):
            # jämnt fördelade nyanser i HSV -> RGB
            h = i / max(1, num_colors)
            r, g, b = colorsys.hsv_to_rgb(h, 0.6, 0.9)
            hex_color = '#%02x%02x%02x' % (int(r*255), int(g*255), int(b*255))
            self.value_colors[val] = hex_color

        # Skapa också en palett för knappbakgrunder (mjuka pasteller)
        self.bg_colors = {}
        for i, val in enumerate(unique_vals):
            h = i / max(1, num_colors)
            r, g, b = colorsys.hsv_to_rgb(h, 0.35, 0.98)
            hex_bg = '#%02x%02x%02x' % (int(r*255), int(g*255), int(b*255))
            self.bg_colors[val] = hex_bg

        index = 0
        for r in range(ROWS):
            row = []
            button_row = []
            label_row = []

            for c in range(COLS):
                value = numbers[index]
                row.append(value)

                # gör alla knappbakgrunder svarta så siffror syns tydligt
                bg_color = "#000000"
                # Placera knappen i en ram så vi kan ha en label under för siffran
                frame = tk.Frame(self.root, bg=bg_color)
                frame.grid(row=r, column=c, padx=4, pady=4)

                btn = tk.Button(frame, text="?", width=6, height=2,
                                font=("Helvetica", 14, "bold"),
                                fg="white",
                                bg=bg_color,
                                activebackground=bg_color,
                                command=lambda r=r, c=c: self.click_card(r, c))
                btn.pack(fill='both', expand=True)

                # Label som visar siffran när kortet öppnas (frågetecknet på knappen förblir)
                lbl = tk.Label(frame, text="", font=("Helvetica", 14, "bold"), bg=bg_color)
                lbl.pack()

                button_row.append(btn)
                label_row.append(lbl)
                index += 1

            self.board.append(row)
            self.buttons.append(button_row)
            self.labels.append(label_row)

    def click_card(self, r, c):
        if self.locked:
            return

        button = self.buttons[r][c]
        value = self.board[r][c]

        # Om knappen redan visat ett nummer (matchad), gör inget
        if button["text"] != "?":
            return

        # Om siffran redan visas i labelen (redan uppvänt), gör inget
        if self.labels[r][c]["text"] != "":
            return

        # Visa värdet i labelen (frågetecknet på knappen förblir)
        color = self.value_colors.get(value, "white")
        self.labels[r][c]["text"] = value
        self.labels[r][c]["fg"] = color

        if self.first_card is None:
            self.first_card = (r, c)

        elif self.second_card is None:
            self.second_card = (r, c)
            self.root.after(500, self.check_match)

    def check_match(self):
        r1, c1 = self.first_card
        r2, c2 = self.second_card

        val1 = self.board[r1][c1]
        val2 = self.board[r2][c2]

        if val1 != val2:
            # dölj siffrorna i labelen (frågetecknet på knappen syns fortfarande)
            self.labels[r1][c1]["text"] = ""
            self.labels[r2][c2]["text"] = ""
            # säkerställ att knapparna ser ut som innan
            self.buttons[r1][c1]["text"] = "?"
            self.buttons[r1][c1]["fg"] = "white"
            self.buttons[r2][c2]["text"] = "?"
            self.buttons[r2][c2]["fg"] = "white"
        else:
            # match: visa siffran på knapparna (ta bort frågetecknet) och lås dem
            color1 = self.value_colors.get(val1, "white")
            self.buttons[r1][c1]["text"] = val1
            self.buttons[r1][c1].config(state="disabled", fg=color1, disabledforeground=color1)
            self.buttons[r2][c2]["text"] = val2
            self.buttons[r2][c2].config(state="disabled", fg=color1, disabledforeground=color1)
            # ta bort labelen eftersom siffran nu visas på knappen
            self.labels[r1][c1]["text"] = ""
            self.labels[r2][c2]["text"] = ""

        self.moves += 1
        self.info_label.config(text=f"Drag: {self.moves}")

        # Kontrollera om alla knappar är matchade (alla disabled)
        won = True
        for rr in range(ROWS):
            for cc in range(COLS):
                # Om någon knapp fortfarande är aktiv (inte disabled), är spelet inte slut
                if self.buttons[rr][cc]["state"] != "disabled":
                    won = False
                    break
            if not won:
                break

        if won:
            # visa vinstmeddelande med antal drag och spara highscore
            self.info_label.config(text=f"Du vann på {self.moves} drag!")
            self.record_highscore(self.moves)
            self.highscores = self.load_highscores()
            self.highscore_label.config(text=self.highscores_text())

        # ingen maxgräns för antal drag längre

        self.first_card = None
        self.second_card = None

    # ----- Highscore-funktioner -----
    def highscores_file(self):
        # spara i samma mapp som skriptet
        base = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base, 'highscores.json')

    def load_highscores(self):
        path = self.highscores_file()
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Stöd för äldre format (lista av scores): konvertera till single best
                    if isinstance(data, dict) and 'moves' in data:
                        return data
                    if isinstance(data, list) and data:
                        # hitta bästa (lägst moves)
                        best = min(data, key=lambda e: e.get('moves', 9999))
                        return {'moves': best.get('moves', None), 'time': best.get('time', '')}
            except Exception:
                return []
        return None
    
    def save_highscores(self, scores):
        path = self.highscores_file()
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(scores if scores is not None else {}, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def record_highscore(self, moves):
        cur = self.load_highscores()
        entry = {'moves': moves, 'time': datetime.now().isoformat()}
        # Om ingen highscore finns, spara ny
        if not cur:
            self.save_highscores(entry)
            return True
        # Om ny poäng är bättre (färre drag), skriv över
        try:
            cur_moves = int(cur.get('moves')) if cur.get('moves') is not None else None
        except Exception:
            cur_moves = None
        if cur_moves is None or moves < cur_moves:
            self.save_highscores(entry)
            return True
        return False

    def highscores_text(self):
        best = self.highscores if hasattr(self, 'highscores') and self.highscores else self.load_highscores()
        if not best:
            return 'Highscore:\n(Inga highscore ännu)'
        t = best.get('time', '')
        try:
            t = datetime.fromisoformat(t).strftime('%Y-%m-%d %H:%M')
        except Exception:
            pass
        return f"Highscore:\n1. {best.get('moves', '?')} drag - {t}"

    def check_game_over(self):
        # kontrollera vinst
        won = True
        for r in range(ROWS):
            for c in range(COLS):
                if self.buttons[r][c]["text"] == "?":
                    won = False

        if won:
            self.info_label.config(text=f"Du vann på {self.moves} drag!")

        # ingen maxgräns för antal drag längre

    def restart_game(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        self.__init__(self.root)

# ----- Starta spelet -----
root = tk.Tk()
game = MemoryGame(root)
root.mainloop()
