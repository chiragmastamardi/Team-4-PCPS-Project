import wx
import random
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WIN_LIMIT = 3

class RPSFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title="Rock Paper Scissors", size=(720, 520))
        self.panel = wx.Panel(self)
        self.panel.SetBackgroundColour(wx.Colour(235, 245, 255))

        self.player_score = 0
        self.computer_score = 0
        self.game_over = False

        self.shuffle_timer = wx.Timer(self)
        self.shuffle_step = 0
        self.shuffle_delay = 60  # starts fast

        self.main_sizer = wx.BoxSizer(wx.VERTICAL)
        self.build_game_ui()

        self.Bind(wx.EVT_TIMER, self.shuffle_images, self.shuffle_timer)

        self.Centre()
        self.Show()

    # ---------- UI ----------
    def build_game_ui(self):
        title = wx.StaticText(self.panel, label="⚔ ROCK  PAPER  SCISSORS ⚔")
        title.SetFont(wx.Font(24, wx.FONTFAMILY_DECORATIVE,
                              wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        self.main_sizer.Add(title, 0, wx.ALIGN_CENTER | wx.TOP, 20)

        # Buttons
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.buttons = {}

        for choice in ["Rock", "Paper", "Scissors"]:
            btn = wx.Button(self.panel, label=choice, size=(160, 45))
            btn.SetFont(wx.Font(12, wx.FONTFAMILY_ROMAN,
                                wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
            btn.Bind(wx.EVT_BUTTON, lambda e, c=choice: self.start_round(c))
            self.buttons[choice] = btn
            btn_sizer.Add(btn, 0, wx.ALL, 10)

        self.main_sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER | wx.TOP, 10)

        # -------- IMAGES (CENTERED FIX) --------
        img_sizer = wx.BoxSizer(wx.HORIZONTAL)

        self.player_img = wx.StaticBitmap(
            self.panel, bitmap=self.load_image("rock")
        )
        self.comp_img = wx.StaticBitmap(
            self.panel, bitmap=self.load_image("rock")
        )

        img_sizer.Add(self.player_img, 0, wx.ALL, 20)
        img_sizer.AddSpacer(40)
        img_sizer.Add(self.comp_img, 0, wx.ALL, 20)

        self.main_sizer.Add(img_sizer, 0, wx.ALIGN_CENTER)

        # Result
        self.result_text = wx.StaticText(self.panel, label="Make your move!")
        self.result_text.SetFont(wx.Font(18, wx.FONTFAMILY_DECORATIVE,
                                         wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        self.main_sizer.Add(self.result_text, 0, wx.ALIGN_CENTER | wx.TOP, 10)

        # Score
        self.score_text = wx.StaticText(
            self.panel,
            label="Score  —  You: 0   Computer: 0"
        )
        self.score_text.SetFont(wx.Font(14, wx.FONTFAMILY_SWISS,
                                        wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        self.main_sizer.Add(self.score_text, 0, wx.ALIGN_CENTER | wx.TOP, 10)

        self.panel.SetSizer(self.main_sizer)

    # ---------- IMAGE LOADER ----------
    def load_image(self, keyword):
        for f in os.listdir(BASE_DIR):
            if f.lower().startswith(keyword) and f.lower().endswith((".jpg", ".png", ".jpeg")):
                img = wx.Image(os.path.join(BASE_DIR, f))
                img = img.Scale(200, 200, wx.IMAGE_QUALITY_HIGH)
                return wx.Bitmap(img)
        return wx.Bitmap(200, 200)

    # ---------- ROUND START ----------
    def start_round(self, player_choice):
        if self.game_over:
            return

        self.player_choice = player_choice
        self.player_img.SetBitmap(self.load_image(player_choice.lower()))

        self.shuffle_step = 0
        self.shuffle_delay = 60
        self.shuffle_timer.Start(self.shuffle_delay)

    # ---------- SMOOTH SHUFFLE ----------
    def shuffle_images(self, event):
        choices = ["rock", "paper", "scissors"]
        self.comp_img.SetBitmap(self.load_image(random.choice(choices)))

        self.shuffle_step += 1
        self.shuffle_delay += 25  # slow down gradually

        self.shuffle_timer.Start(self.shuffle_delay)

        if self.shuffle_step >= 8:
            self.shuffle_timer.Stop()
            self.finish_round()

    # ---------- ROUND RESULT ----------
    def finish_round(self):
        computer_choice = random.choice(["Rock", "Paper", "Scissors"])
        self.comp_img.SetBitmap(self.load_image(computer_choice.lower()))

        p = self.player_choice
        c = computer_choice

        if p == c:
            result = "DRAW!"
            color = wx.Colour(70, 70, 200)
        elif (p == "Rock" and c == "Scissors") or \
             (p == "Paper" and c == "Rock") or \
             (p == "Scissors" and c == "Paper"):
            result = "YOU WIN!"
            self.player_score += 1
            color = wx.Colour(0, 160, 0)
        else:
            result = "YOU LOSE!"
            self.computer_score += 1
            color = wx.RED

        self.result_text.SetLabel(result)
        self.result_text.SetForegroundColour(color)

        self.score_text.SetLabel(
            f"Score  —  You: {self.player_score}   Computer: {self.computer_score}"
        )

        if self.player_score == WIN_LIMIT or self.computer_score == WIN_LIMIT:
            self.show_end_screen()

    # ---------- FULL SCREEN END ----------
    def show_end_screen(self):
        self.game_over = True
        self.panel.DestroyChildren()
        self.main_sizer.Clear(True)

        if self.player_score > self.computer_score:
            msg = "🎉 YOU WIN 🎉"
            color = wx.Colour(0, 160, 0)
        else:
            msg = "😢 YOU LOSE 😢"
            color = wx.RED

        end_text = wx.StaticText(self.panel, label=msg)
        end_text.SetFont(wx.Font(42, wx.FONTFAMILY_DECORATIVE,
                                 wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        end_text.SetForegroundColour(color)

        retry_btn = wx.Button(self.panel, label="TRY AGAIN", size=(240, 60))
        retry_btn.SetFont(wx.Font(14, wx.FONTFAMILY_SWISS,
                                  wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        retry_btn.Bind(wx.EVT_BUTTON, self.reset_game)

        self.main_sizer.AddStretchSpacer()
        self.main_sizer.Add(end_text, 0, wx.ALIGN_CENTER)
        self.main_sizer.Add(retry_btn, 0, wx.ALIGN_CENTER | wx.TOP, 30)
        self.main_sizer.AddStretchSpacer()

        self.panel.SetSizer(self.main_sizer)
        self.panel.Layout()

    # ---------- RESET ----------
    def reset_game(self, event):
        self.player_score = 0
        self.computer_score = 0
        self.game_over = False

        self.panel.DestroyChildren()
        self.main_sizer.Clear(True)
        self.build_game_ui()
        self.panel.Layout()


# ---------- RUN ----------
if __name__ == "__main__":
    app = wx.App(False)
    RPSFrame()
    app.MainLoop()
