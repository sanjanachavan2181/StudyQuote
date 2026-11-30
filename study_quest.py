"""Study Quest - a fun, class-wise learning game for kids. Run: python study_quest.py"""
import json, math, os, random, tkinter as tk
from tkinter import messagebox, simpledialog
from datetime import date

FILE = os.path.join(os.path.expanduser("~"), ".study_quest.json")
PARENT_PIN = "1234"  # change this!
BG, CARD, ACC = "#fff7e6", "#ffffff", "#ff7043"
FONT = ("Comic Sans MS", 14)
BIG = ("Comic Sans MS", 22, "bold")

CHEER = ["Boom! Genius alert! 🧠", "You're on fire! 🔥", "Superstar! ⭐", "Brain power! 💪", "Yay! Nailed it! 🎉"]
OOPS = ["Oops! Even robots slip. 🤖", "Almost! Try the next one! 🍀", "Not this time, champ! 🐢", "Whoops! Brain needs a snack 🍎"]

# ---------- Syllabus bank (parents can add more in Parent Zone) ----------
# grade -> list of (subject, question, options, answer)
BANK = {
    1: [("English", "Which letter comes after B?", ["A", "C", "D", "E"], "C"),
        ("English", "Which word starts with 'S'?", ["Apple", "Sun", "Ball", "Cat"], "Sun"),
        ("Science", "Which one can fly?", ["Fish", "Bird", "Dog", "Cow"], "Bird"),
        ("GK", "What colour is the sky on a sunny day?", ["Green", "Red", "Blue", "Pink"], "Blue")],
    2: [("English", "Plural of 'cat'?", ["cats", "cates", "cat's", "cati"], "cats"),
        ("Science", "What do plants need to grow?", ["Candy", "Sunlight", "Toys", "Sand"], "Sunlight"),
        ("GK", "How many days in a week?", ["5", "6", "7", "8"], "7"),
        ("English", "Opposite of 'hot'?", ["Warm", "Cold", "Big", "Fast"], "Cold")],
    3: [("English", "Which is a noun?", ["Run", "Happy", "Table", "Quickly"], "Table"),
        ("Science", "Which planet do we live on?", ["Mars", "Earth", "Venus", "Saturn"], "Earth"),
        ("GK", "Capital of India?", ["Mumbai", "Delhi", "Chennai", "Kolkata"], "Delhi"),
        ("Science", "Water freezes into?", ["Steam", "Ice", "Smoke", "Sand"], "Ice")],
    4: [("English", "Past tense of 'go'?", ["goed", "went", "gone", "going"], "went"),
        ("Science", "Which organ pumps blood?", ["Lungs", "Brain", "Heart", "Liver"], "Heart"),
        ("GK", "Largest ocean?", ["Atlantic", "Indian", "Arctic", "Pacific"], "Pacific"),
        ("Science", "Gas we breathe in?", ["Oxygen", "Helium", "Carbon dioxide", "Neon"], "Oxygen")],
    5: [("English", "Which is an adverb?", ["Slowly", "Slow", "Slower", "Sloth"], "Slowly"),
        ("Science", "Process plants use to make food?", ["Digestion", "Photosynthesis", "Evaporation", "Erosion"], "Photosynthesis"),
        ("GK", "Who was the first PM of India?", ["Nehru", "Gandhi", "Patel", "Bose"], "Nehru"),
        ("Science", "Force pulling things to Earth?", ["Magnetism", "Friction", "Gravity", "Wind"], "Gravity")],
}
WORDS = {1: ["CAT", "DOG", "SUN", "BALL"], 2: ["APPLE", "HOUSE", "TIGER", "WATER"],
         3: ["PLANET", "SCHOOL", "FRIEND", "ORANGE"], 4: ["ELEPHANT", "KITCHEN", "JOURNEY", "CAPTAIN"],
         5: ["ADVENTURE", "VOLCANO", "KNOWLEDGE", "TELESCOPE"]}


def math_question(g):
    if g <= 1: a, b, op = random.randint(1, 9), random.randint(1, 9), "+"
    elif g == 2: a, b, op = random.randint(5, 20), random.randint(1, 15), random.choice("+-")
    elif g == 3: a, b, op = random.randint(2, 12), random.randint(2, 10), random.choice("+-×")
    else: a, b, op = random.randint(6, 25), random.randint(2, 12), random.choice("+-×÷")
    if op == "-" and b > a: a, b = b, a
    if op == "÷": a = a * b
    ans = {"+": a + b, "-": a - b, "×": a * b, "÷": a // b}[op]
    opts = {ans}
    while len(opts) < 4: opts.add(max(0, ans + random.randint(-10, 10)))
    opts = [str(o) for o in opts]; random.shuffle(opts)
    return ("Math", f"{a} {op} {b} = ?", opts, str(ans))


def load():
    d = {"name": "", "grade": 1, "subjects": ["Math", "English", "Science", "GK"], "xp": 0, "streak": 0,
         "last_day": "", "custom_q": [], "parent_tasks": [], "today": {}}
    if os.path.exists(FILE):
        try: d.update(json.load(open(FILE)))
        except Exception: pass
    return d


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Study Quest 🚀"); self.geometry("660x720"); self.configure(bg=BG)
        self.d = load(); self.touch_day(); self.frame = None
        self.show_setup() if not self.d["name"] else self.home()

    # ---- helpers ----
    def save(self): json.dump(self.d, open(FILE, "w"), indent=1)

    def touch_day(self):
        t = str(date.today())
        if self.d["last_day"] != t:
            y = date.fromordinal(date.today().toordinal() - 1).isoformat()
            self.d["streak"] = self.d["streak"] + 1 if self.d["last_day"] == y else 1
            self.d["last_day"] = t
            self.d["today"] = {"quiz": 0, "math": 0, "words": 0, "done": [], "claimed": False}
            self.save()

    def screen(self):
        if self.frame: self.frame.destroy()
        self.frame = tk.Frame(self, bg=BG); self.frame.pack(fill="both", expand=True, padx=20, pady=15)
        return self.frame

    def label(self, f, text, font=FONT, **kw):
        l = tk.Label(f, text=text, font=font, bg=kw.pop("bg", BG), wraplength=580, **kw); l.pack(pady=6); return l

    def btn(self, f, text, cmd, color=ACC, **kw):
        b = tk.Button(f, text=text, command=cmd, font=FONT, bg=color, fg="white", relief="flat",
                      activebackground="#e64a19", padx=12, pady=6, **kw)
        b.pack(pady=5, fill="x", padx=60); return b

    def add_xp(self, n):
        self.d["xp"] += n; self.save()

    @property
    def level(self): return self.d["xp"] // 100 + 1

    # ---- screens ----
    def show_setup(self):
        f = self.screen(); self.label(f, "👋 Welcome to Study Quest!", BIG)
        self.label(f, "(Parent: set the child's name and class)")
        name = tk.Entry(f, font=FONT, justify="center"); name.pack(pady=5); name.insert(0, "Child name")
        g = tk.IntVar(value=1)
        row = tk.Frame(f, bg=BG); row.pack(pady=8)
        for i in range(1, 6): tk.Radiobutton(row, text=f"Class {i}", variable=g, value=i, bg=BG, font=FONT).pack(side="left")

        def go():
            self.d["name"], self.d["grade"] = name.get().strip() or "Champ", g.get(); self.save(); self.home()
        self.btn(f, "Let's go! 🚀", go)

    def banner(self, f):
        """Draws a colourful animated scene (sky, sun, clouds, hills, owl mascot, rocket) - no image files needed."""
        W, H = 600, 175
        c = tk.Canvas(f, width=W, height=H, highlightthickness=0, bg="#4fc3f7"); c.pack(pady=4)
        for i in range(H):  # sky gradient
            t = i / H
            c.create_line(0, i, W, i, fill="#%02x%02x%02x" % (int(79 + 146 * t), int(195 + 50 * t), int(247 + 7 * t)))
        c.create_oval(505, 12, 565, 72, fill="#ffeb3b", outline="#fbc02d", width=3)  # sun
        for _ in range(12):
            c.create_text(random.randint(10, W - 10), random.randint(6, 90), text="✦", fill="white",
                          font=("Arial", random.randint(8, 14)))
        for i, (x, y) in enumerate([(40, 25), (250, 15), (330, 70)]):  # clouds
            for dx, dy, w in [(0, 0, 50), (25, -10, 50), (50, 0, 50)]:
                c.create_oval(x + dx, y + dy, x + dx + w, y + dy + 26, fill="white", outline="", tags=("cloud", f"c{i}"))
        c.create_oval(-80, 125, 250, 265, fill="#66bb6a", outline="")  # hills
        c.create_oval(180, 140, 480, 285, fill="#43a047", outline="")
        c.create_oval(400, 120, 700, 265, fill="#81c784", outline="")
        # owl mascot wearing a graduation cap
        c.create_oval(62, 72, 128, 148, fill="#8d6e63", outline="#5d4037", width=2)
        c.create_oval(74, 98, 116, 144, fill="#d7ccc8", outline="")
        for ex in (74, 97):
            c.create_oval(ex, 82, ex + 20, 102, fill="white", outline="#5d4037")
            c.create_oval(ex + 6, 88, ex + 15, 98, fill="black")
        c.create_polygon(95, 100, 88, 111, 102, 111, fill="#ff9800", outline="#e65100")
        c.create_polygon(95, 50, 132, 63, 95, 74, 58, 63, fill="#263238")
        c.create_line(125, 64, 128, 88, fill="#ffca28", width=3)
        c.create_oval(122, 86, 133, 97, fill="#ffca28", outline="")
        c.create_polygon(78, 148, 84, 158, 90, 148, fill="#ff9800"); c.create_polygon(100, 148, 106, 158, 112, 148, fill="#ff9800")
        # rocket
        c.create_polygon(445, 25, 462, 58, 462, 108, 428, 108, 428, 58, fill="white", outline="#e53935", width=2, tags="rocket")
        c.create_polygon(445, 25, 462, 58, 428, 58, fill="#e53935", tags="rocket")
        c.create_oval(437, 68, 453, 84, fill="#4fc3f7", outline="#1565c0", width=2, tags="rocket")
        c.create_polygon(428, 88, 414, 114, 428, 108, fill="#e53935", tags="rocket")
        c.create_polygon(462, 88, 476, 114, 462, 108, fill="#e53935", tags="rocket")
        c.create_polygon(436, 108, 445, 138, 454, 108, fill="#ff9800", outline="#ffeb3b", tags="rocket")
        # title
        c.create_text(272, 52, text="Study Quest", font=("Comic Sans MS", 30, "bold"), fill="#37474f")
        c.create_text(270, 50, text="Study Quest", font=("Comic Sans MS", 30, "bold"), fill="white")
        ranks = ["Rookie", "Explorer", "Scholar", "Genius", "Legend"]
        c.create_text(270, 90, text=f"⭐ Level {self.level} {ranks[min(self.level - 1, 4)]} ⭐",
                      font=("Comic Sans MS", 14, "bold"), fill="#fffde7")

        def animate(t=0):
            try:
                if not c.winfo_exists(): return
                for i in range(3):
                    c.move(f"c{i}", 0.6, 0)
                    if c.bbox(f"c{i}")[0] > W: c.move(f"c{i}", -W - 160, 0)
                c.move("rocket", 0, math.sin(t / 8) * 1.3)
                c.after(50, lambda: animate(t + 1))
            except tk.TclError:
                pass
        animate()

    def home(self):
        f = self.screen()
        self.banner(f)
        self.label(f, f"Hi {self.d['name']}! 🌟", ("Comic Sans MS", 18, "bold"))
        self.label(f, f"Class {self.d['grade']}  •  Level {self.level}  •  ⭐ {self.d['xp']} XP  •  🔥 {self.d['streak']}-day streak")
        bar = tk.Canvas(f, width=400, height=16, bg="#ddd", highlightthickness=0); bar.pack(pady=4)
        bar.create_rectangle(0, 0, 4 * (self.d["xp"] % 100), 18, fill="#66bb6a", width=0)
        self.btn(f, "🧠 Quiz Quest (pick a subject)", self.pick_subject)
        self.btn(f, "⚡ Speed Math", lambda: self.quiz([math_question(self.d["grade"]) for _ in range(8)], "math"), "#42a5f5")
        self.btn(f, "🔤 Word Scramble", self.scramble, "#ab47bc")
        self.btn(f, "📋 Daily Missions", self.tasks, "#26a69a")
        self.btn(f, "🔒 Parent Zone", self.parent, "#78909c")

    def pick_subject(self):
        f = self.screen(); self.label(f, "Choose your adventure!", BIG)
        icons = {"Math": "🔢", "English": "📖", "Science": "🔬", "GK": "🌍"}
        colors = ["#ef5350", "#42a5f5", "#66bb6a", "#ab47bc", "#ffa726", "#26a69a"]
        for i, s in enumerate(self.d["subjects"]):
            self.btn(f, f"{icons.get(s, '🎯')}  {s}", lambda s=s: self.start_subject(s), colors[i % 6])
        self.btn(f, "⬅ Back", self.home, "#90a4ae")

    def pool(self, subject):
        g = self.d["grade"]
        qs = [q for q in BANK.get(g, []) if q[0] == subject]
        qs += [(c["subject"], c["q"], c["options"], c["answer"]) for c in self.d["custom_q"]
               if c["grade"] == g and c["subject"] == subject]
        return qs

    def start_subject(self, subject):
        if subject == "Math":
            return self.quiz([math_question(self.d["grade"]) for _ in range(6)], "math")
        qs = self.pool(subject)
        if not qs: return messagebox.showinfo("Oops", "No questions yet! Ask a parent to add some 😊")
        random.shuffle(qs); self.quiz(qs[:6], "quiz")

    def quiz(self, qs, kind):
        state = {"i": 0, "score": 0}

        def show():
            f = self.screen()
            if state["i"] >= len(qs):
                bonus = state["score"] * 10
                self.add_xp(bonus)
                self.label(f, f"🏆 You got {state['score']}/{len(qs)}!", BIG)
                self.label(f, f"+{bonus} XP  •  " + ("Legendary! 🦄" if state["score"] == len(qs) else "Keep practising! 🌱"))
                return self.btn(f, "Home 🏠", self.home)
            s, q, opts, ans = qs[state["i"]]
            self.label(f, f"Question {state['i'] + 1}/{len(qs)}  •  {s}", FONT)
            self.label(f, q, BIG, bg=CARD, pady=12)
            fb = self.label(f, "")
            btns = []

            def pick(o, b):
                for x in btns: x.config(state="disabled")
                if o == ans:
                    b.config(bg="#43a047"); state["score"] += 1; fb.config(text=random.choice(CHEER))
                    self.d["today"][kind] = self.d["today"].get(kind, 0) + 1
                else:
                    b.config(bg="#e53935"); fb.config(text=f"{random.choice(OOPS)}  Answer: {ans}")
                state["i"] += 1; self.save(); self.after(1400, show)
            for o in opts:
                b = self.btn(f, o, None, "#5c6bc0"); btns.append(b)
                b.config(command=lambda o=o, b=b: pick(o, b))
        show()

    def scramble(self):
        words = random.sample(WORDS[self.d["grade"]], min(3, len(WORDS[self.d["grade"]])))
        state = {"i": 0}

        def show():
            f = self.screen()
            if state["i"] >= len(words):
                self.label(f, "🎉 All words unscrambled!", BIG); return self.btn(f, "Home 🏠", self.home)
            w = words[state["i"]]; s = w
            while s == w and len(w) > 1: s = "".join(random.sample(w, len(w)))
            self.label(f, "Unscramble this word:", FONT); self.label(f, " ".join(s), BIG, bg=CARD, pady=14)
            e = tk.Entry(f, font=BIG, justify="center"); e.pack(pady=8); e.focus()
            fb = self.label(f, "")

            def check(_=None):
                if e.get().strip().upper() == w:
                    self.add_xp(15); self.d["today"]["words"] = self.d["today"].get("words", 0) + 1
                    state["i"] += 1; self.save(); show()
                else: fb.config(text="Hmm, try again! 🤔 (Hint: starts with " + w[0] + ")")
            e.bind("<Return>", check); self.btn(f, "Check ✅", check, "#ab47bc")
            self.btn(f, "⬅ Back", self.home, "#90a4ae")
        show()

    def tasks(self):
        f = self.screen(); t = self.d["today"]; self.label(f, "📋 Today's Missions", BIG)
        auto = [("Answer 5 quiz questions right", t.get("quiz", 0), 5), ("Solve 5 math problems", t.get("math", 0), 5),
                ("Unscramble 2 words", t.get("words", 0), 2)]
        all_done = True
        for name, have, need in auto:
            ok = have >= need; all_done &= ok
            self.label(f, f"{'✅' if ok else '⬜'} {name}  ({min(have, need)}/{need})")
        for i, pt in enumerate(self.d["parent_tasks"]):
            done = i in t.get("done", []); all_done &= done
            if done: self.label(f, f"✅ {pt} (from Mom/Dad)")
            else: self.btn(f, f"⬜ {pt}  — tap when done!", lambda i=i: self.tick(i), "#8d6e63")
        if all_done and not t.get("claimed"):
            t["claimed"] = True; self.add_xp(50); messagebox.showinfo("🎁 Reward!", "All missions done! +50 XP bonus!")
        self.btn(f, "⬅ Back", self.home, "#90a4ae")

    def tick(self, i):
        self.d["today"].setdefault("done", []).append(i); self.save(); self.tasks()

    # ---- parent zone ----
    def parent(self):
        if simpledialog.askstring("Parent Zone", "Enter parent PIN:", show="*") != PARENT_PIN:
            return messagebox.showwarning("Locked", "Wrong PIN")
        f = self.screen(); self.label(f, "🔒 Parent Zone", BIG)
        self.btn(f, "Change class / name", self.show_setup)
        self.btn(f, "➕ Add a syllabus question", self.add_question)
        self.btn(f, "📝 Assign a task (e.g. 'Read 1 page')", self.add_task)
        self.btn(f, "🗑 Clear parent tasks", lambda: (self.d.update(parent_tasks=[]), self.save(), self.parent()))
        self.btn(f, "⬅ Back", self.home, "#90a4ae")

    def add_question(self):
        s = simpledialog.askstring("Subject", "Subject (English / Science / GK / any):")
        q = simpledialog.askstring("Question", "Type the question:")
        o = simpledialog.askstring("Options", "4 options separated by commas:")
        a = simpledialog.askstring("Answer", "Correct answer (must match an option):")
        if s and q and o and a:
            opts = [x.strip() for x in o.split(",")]
            if a.strip() not in opts: return messagebox.showerror("Error", "Answer must be one of the options")
            self.d["custom_q"].append({"grade": self.d["grade"], "subject": s.strip(), "q": q, "options": opts, "answer": a.strip()})
            if s.strip() not in self.d["subjects"]: self.d["subjects"].append(s.strip())
            self.save(); messagebox.showinfo("Saved", "Question added! 🎉")

    def add_task(self):
        t = simpledialog.askstring("Task", "Task for your child today:")
        if t: self.d["parent_tasks"].append(t); self.save(); messagebox.showinfo("Saved", "Task assigned!")


if __name__ == "__main__":
    App().mainloop()
