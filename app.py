# app.py
# HeatFade: can an AI predict battery life in heat it has never seen?
# This file only makes the screens. The AI part is in model.py.
#
# To start it: python app.py   (the README explains how to set it up)

import os
import sys
import tkinter as tk
from tkinter import font, ttk

import matplotlib
from matplotlib import font_manager
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import model

# ---------- colours ----------
PERIWINKLE = "#524F96"
STRIP = ["#D2557F", "#F2C230", "#3E9C7F", "#4069A6", "#7A5BC7"]
YELLOW = "#F2C230"
CREAM = "#FBFAF7"
INK = "#1E2430"
GREY = "#5B6472"
DARK_BLUE = "#2E4F86"
LIGHT_BLUE = "#DFE7F1"
WHITE = "#FFFFFF"

# yellow tip box and pink warning box
TIP_BACK = "#FBF2D7"
TIP_TEXT = "#5A4300"
WARN_BACK = "#FCE7EF"
WARN_EDGE = "#C2185B"
WARN_TEXT = "#7A1240"

# ---------- the window ----------
try:
    window = tk.Tk()
except tk.TclError:
    sys.exit("No screen found. The README explains how to open one on GitHub Codespaces.")

window.title("HeatFade")
# some screens are small, so don't make the window taller than the screen
height = min(800, window.winfo_screenheight() - 40)
window.geometry(f"1180x{height}+40+0")
window.configure(bg=CREAM)

# ---------- fonts ----------
FONT = "Inter"
THIN_FONT = "Inter Light"
SERIF_FONT = "Source Serif 4"
if FONT not in font.families():
    # setup.sh was not run, so use normal fonts
    FONT = "Helvetica"
    THIN_FONT = "Helvetica"
    SERIF_FONT = "Georgia"

# the charts need the font files too
for name in ["Inter-Regular.otf", "Inter-Bold.otf"]:
    font_manager.fontManager.addfont(os.path.join(model.FOLDER, "fonts", name))
matplotlib.rcParams["font.family"] = "Inter"

# ---------- styles for buttons and tables ----------
style = ttk.Style()
style.theme_use("clam")
style.configure("Menu.TButton", font=(FONT, 12), background=CREAM, foreground=INK,
                anchor="w", padding=(18, 11), borderwidth=0)
style.configure("Open.TButton", font=(FONT, 12, "bold"), background=LIGHT_BLUE, foreground=DARK_BLUE,
                anchor="w", padding=(18, 11), borderwidth=0)
style.map("Menu.TButton", background=[("active", LIGHT_BLUE)])
style.map("Open.TButton", background=[("active", LIGHT_BLUE)])
style.configure("Treeview", font=(FONT, 11), rowheight=24, foreground=INK)
style.configure("Treeview.Heading", font=(FONT, 11, "bold"), background=LIGHT_BLUE, foreground=INK,
                relief="flat")
style.map("TCombobox", fieldbackground=[("readonly", WHITE)])

# ---------- things the app remembers ----------
cells = model.load_cells()
menu_buttons = []

battery_choice = tk.StringVar(value="LFP")
speed_choice = tk.StringVar(value="1")
method_choice = tk.StringVar(value="Straight line")
temp_choice = tk.IntVar(value=35)
heat_method = tk.StringVar(value="Straight line")


# ---------- small helpers ----------

def clear(frame):
    # delete everything inside a frame so we can draw it again
    for widget in frame.winfo_children():
        widget.destroy()


def blue_bar(parent, text, size):
    tk.Label(parent, text=text, font=(FONT, size, "bold"), fg=WHITE, bg=DARK_BLUE,
             anchor="w", padx=14, pady=4).pack(fill="x", pady=(8, 0))


def start_page(name, title, subtitle):
    # every page starts the same way: empty the page, light up its button, show the title
    clear(content)
    for button in menu_buttons:
        if button.cget("text") == name:
            button.configure(style="Open.TButton")
        else:
            button.configure(style="Menu.TButton")

    blue_bar(content, title, 18)
    tk.Label(content, text=subtitle, font=(SERIF_FONT, 14, "italic"), fg=GREY, bg=CREAM,
             justify="left", wraplength=880).pack(anchor="w", pady=6)


def make_card(parent, back=WHITE, edge=LIGHT_BLUE):
    # a box with a thin border
    return tk.Frame(parent, bg=back, highlightbackground=edge, highlightcolor=edge,
                    highlightthickness=1, padx=14, pady=8)


def message(parent, text, back, edge, text_colour):
    card = make_card(parent, back, edge)
    card.pack(fill="x", pady=(8, 0))
    tk.Label(card, text=text, font=(FONT, 12), fg=text_colour, bg=back,
             justify="left", wraplength=850).pack(anchor="w")


def dropdown(parent, label, variable, options, command):
    tk.Label(parent, text=label, font=(FONT, 11, "bold"), fg=INK, bg=CREAM).pack(side="left")
    box = ttk.Combobox(parent, textvariable=variable, values=options, state="readonly",
                       width=14, font=(FONT, 11))
    box.pack(side="left", padx=(6, 22), pady=4)
    box.bind("<<ComboboxSelected>>", command)


def make_table(parent, columns, rows):
    table = ttk.Treeview(parent, columns=columns, show="headings", height=rows)
    for name in columns:
        table.heading(name, text=name, anchor="w")
        table.column(name, width=150, anchor="w")
    return table


def new_chart(chart_height):
    figure = Figure(figsize=(8.6, chart_height), dpi=100, layout="constrained")
    chart = figure.add_subplot()
    chart.spines[["top", "right", "left"]].set_visible(False)
    chart.tick_params(colors=GREY, length=0)
    chart.grid(axis="y", color=LIGHT_BLUE)
    chart.set_axisbelow(True)
    return figure, chart


def show_chart(figure, parent):
    # matplotlib gives us a canvas that works inside tkinter
    canvas = FigureCanvasTkAgg(figure, master=parent)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)


# ---------- page 1: predict ----------

def predict_page():
    global result
    start_page("Predict", "Predict battery life",
               "Choose a battery and how it is used. The AI predicts how many full charges it lasts.")

    row = tk.Frame(content, bg=CREAM)
    row.pack(fill="x")
    dropdown(row, "Battery", battery_choice, model.BATTERY_TYPES, draw_prediction)
    dropdown(row, "Discharge speed (C)", speed_choice, ["0.5", "1", "2", "3"], draw_prediction)
    dropdown(row, "Method", method_choice, ["Straight line", "Nearest match"], draw_prediction)

    row = tk.Frame(content, bg=CREAM)
    row.pack(fill="x", pady=4)
    tk.Label(row, text="Temperature (°C)", font=(FONT, 11, "bold"), fg=INK, bg=CREAM).pack(side="left")
    tk.Scale(row, from_=15, to=45, orient="horizontal", variable=temp_choice, length=420,
             bg=CREAM, fg=INK, troughcolor=LIGHT_BLUE, highlightthickness=0, bd=0,
             font=(FONT, 11), command=draw_prediction).pack(side="left", padx=12)

    result = tk.Frame(content, bg=CREAM)
    result.pack(fill="both", expand=True)
    draw_prediction()


def draw_prediction(event=None):
    # tkinter sends an "event" when a dropdown or the slider moves. We don't need it.
    clear(result)
    battery = battery_choice.get()
    speed = float(speed_choice.get())
    method = method_choice.get()
    temp = temp_choice.get()

    training = model.cells_of(cells, battery)
    life = model.predict(method, training, temp, speed)

    # the answer
    if battery == "LFP":
        worn_out = "90%"
    else:
        worn_out = "80%"
    card = make_card(result)
    card.pack(fill="x", pady=(4, 0))
    tk.Label(card, text=f"about {round(life, -1):,.0f} cycles", font=(FONT, 24, "bold"),
             fg=DARK_BLUE, bg=WHITE).pack(side="left")
    tk.Label(card, text="1 cycle = one full charge and one full use.\n"
                        f"{battery} cells count as worn out here at {worn_out} of their capacity.",
             font=(FONT, 11), fg=GREY, bg=WHITE, justify="left").pack(side="left", padx=18)

    # can we trust the answer?
    similar = model.count_similar(cells, battery, temp, speed)
    if temp > 35:
        message(result, too_hot_warning(battery), WARN_BACK, WARN_EDGE, WARN_TEXT)
    elif similar == 0:
        message(result, "Be careful: no real cell was tested close to these settings.",
                WARN_BACK, WARN_EDGE, WARN_TEXT)
    else:
        message(result, f"Real cells tested close to these settings: {similar}", TIP_BACK, YELLOW, TIP_TEXT)

    draw_life_chart(battery, method, training, temp, speed, life)


def too_hot_warning(battery):
    text = "Be careful: no cell was tested above 35 °C, so this number is only a guess. "
    if battery == "LFP":
        text += "LFP was already lasting shorter as it got hotter."
    elif battery == "NCA":
        text += "The data does not show if NCA really lasts longer in more heat."
    else:
        text += "Other studies say NMC usually starts to wear faster above about 35 °C, so the real life may be shorter."
    return text


def draw_life_chart(battery, method, training, temp, speed, life):
    card = make_card(result)
    card.pack(fill="both", expand=True, pady=(8, 0))
    figure, chart = new_chart(3)

    # solid line where we have data, dashed line where we don't
    tested = list(range(15, 36))
    not_tested = list(range(35, 46))
    tested_life = [model.predict(method, training, t, speed) for t in tested]
    not_tested_life = [model.predict(method, training, t, speed) for t in not_tested]
    chart.plot(tested, tested_life, color=DARK_BLUE, linewidth=2, label=f"AI prediction at {speed:g}C")
    chart.plot(not_tested, not_tested_life, color=DARK_BLUE, linewidth=2, linestyle="--", label="Only a guess")

    # grey dots = real cells, yellow dot = what the user picked
    real_temps = [cell["temp"] for cell in training]
    real_lives = [cell["life"] for cell in training]
    chart.scatter(real_temps, real_lives, color="#8C95A3", edgecolor=WHITE, s=44, zorder=3,
                  label="Real cells (all speeds)")
    chart.scatter([temp], [life], color=YELLOW, edgecolor=INK, s=130, zorder=4, label="Your choice")

    top = max(real_lives + tested_life + not_tested_life) * 1.2
    chart.axvspan(35.7, 45.6, color=WARN_BACK)
    chart.text(40.6, top * 0.06, "never tested", ha="center", color=WARN_TEXT)
    chart.set_xlim(14, 45.6)
    chart.set_ylim(0, top)
    chart.set_xlabel("Temperature (°C)")
    chart.set_ylabel("Life (cycles)")
    chart.set_title(f"{battery} battery", loc="left", fontsize=12, fontweight="bold", color=DARK_BLUE)
    figure.legend(loc="upper right", frameon=False, fontsize=9, ncols=4)
    show_chart(figure, card)


# ---------- page 2: heat test ----------

def heat_page():
    global result
    start_page("Heat Test", "Heat test",
               "The question: if the AI learns only from 15 and 25 °C, can it still predict life at 35 °C?")

    row = tk.Frame(content, bg=CREAM)
    row.pack(fill="x")
    dropdown(row, "Method", heat_method, model.METHODS, draw_heat_test)

    result = tk.Frame(content, bg=CREAM)
    result.pack(fill="both", expand=True)
    draw_heat_test()


def draw_heat_test(event=None):
    clear(result)
    method = heat_method.get()

    # the bar chart
    card = make_card(result)
    card.pack(fill="both", expand=True, pady=(4, 0))
    figure, chart = new_chart(1.8)

    hidden_bars = []
    seen_bars = []
    for battery in model.BATTERY_TYPES:
        hidden, seen = model.heat_test(cells, battery, method)
        hidden_bars.append(hidden)
        seen_bars.append(seen)

    # move the bars a little left and right so they sit side by side
    left = chart.bar([-0.17, 0.83, 1.83], hidden_bars, width=0.3, color=YELLOW, label="Heat hidden from the AI")
    right = chart.bar([0.17, 1.17, 2.17], seen_bars, width=0.3, color=DARK_BLUE, label="AI has seen other 35 °C cells")
    chart.bar_label(left, fmt="%.0f%%", padding=2, fontweight="bold")
    chart.bar_label(right, fmt="%.0f%%", padding=2, fontweight="bold")
    chart.set_xticks([0, 1, 2], model.BATTERY_TYPES, fontsize=12, color=INK)
    chart.set_ylim(0, 80)
    chart.set_ylabel("Error (%)")
    chart.set_title("Error at 35 °C (lower is better)", loc="left", fontsize=12, fontweight="bold", color=DARK_BLUE)
    figure.legend(loc="upper right", frameon=False, fontsize=9, ncols=2)
    show_chart(figure, card)

    # what the chart means
    if method == "Straight line":
        meaning = ("What this means: the line works best for LFP, because LFP life falls steadily. "
                   "NMC life rises a lot at first and then slows down, but the line keeps rising. "
                   "So it guesses too high.")
    elif method == "Nearest match":
        meaning = ("What this means: without heat data, this method just copies the 25 °C cells. "
                   "LFP wears out much faster at 35 °C, so the guess is far too high.")
    else:
        meaning = ("What this means: this is not AI, only the average. We use it to check "
                   "if the two real methods are worth using.")
    message(result, meaning, TIP_BACK, YELLOW, TIP_TEXT)

    # the table under it
    blue_bar(result, "Average real life (cycles)", 13)
    table = make_table(result, ["Battery", "15 °C", "25 °C", "35 °C", "What heat did"], 4)
    heat_effect = {"LFP": "Shorter life", "NCA": "Somewhat longer life", "NMC": "Longer life"}
    for battery in model.BATTERY_TYPES:
        row = [battery]
        for temp in [15, 25, 35]:
            row.append(f"{model.average_life(cells, battery, temp):,.0f}")
        row.append(heat_effect[battery])
        table.insert("", "end", values=row)
    table.pack(fill="x")


# ---------- page 3: the data ----------

def data_page():
    start_page("Battery Data", "Battery data",
               "56 real battery cells, tested by Sandia National Laboratories (USA). "
               "All were charged at 0.5C and used from 100% down to 0%.")

    box = tk.Frame(content, bg=CREAM)
    box.pack(fill="both", expand=True)
    table = make_table(box, ["Battery", "Temperature (°C)", "Discharge speed (C)", "Cell", "Life (cycles)"], 10)
    for cell in cells:
        table.insert("", "end", values=[cell["type"], f"{cell['temp']:g}", f"{cell['speed']:g}",
                                        cell["cell"], f"{cell['life']:,}"])

    scrollbar = ttk.Scrollbar(box, command=table.yview)
    table.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    table.pack(side="left", fill="both", expand=True)


# ---------- page 4: limits ----------

def limits_page():
    start_page("Limits", "What this project cannot do",
               "Honest limits, so nobody trusts the numbers too much.")

    limits = [
        "Small data: only 56 cells, and 3 to 11 cells for each battery type and temperature.",
        "Single small cells in a lab, not full car batteries. Real cars have cooling systems.",
        "Tested only from 15 to 35 °C. Indian summers can be hotter than this.",
        "Above 35 °C the AI just continues its line. A real battery may do something very different.",
        "LFP counts as worn out at 90% capacity, but NCA and NMC at 80%. So don't compare LFP with the others.",
        "Some LFP cells at 25 °C may have been stopped early, so their real life may be longer.",
        "The AI uses only temperature and discharge speed. Real battery wear depends on much more.",
    ]
    for limit in limits:
        message(content, limit, WHITE, LIGHT_BLUE, INK)


# ---------- header, menu and start ----------

# five small coloured pieces at the very top
strip = tk.Frame(window)
strip.pack(fill="x")
for colour in STRIP:
    tk.Frame(strip, bg=colour, height=6).pack(side="left", fill="x", expand=True)

header = tk.Frame(window, bg=PERIWINKLE)
header.pack(fill="x")
tk.Label(header, text="HeatFade", font=(THIN_FONT, 32), fg=CREAM, bg=PERIWINKLE).pack(side="left", padx=20, pady=4)
tk.Label(header, text="Can an AI predict battery life in heat it has never seen?",
         font=(SERIF_FONT, 20, "italic"), fg=YELLOW, bg=PERIWINKLE).pack(side="left")
tk.Frame(window, bg=YELLOW, height=5).pack(fill="x")

menu = tk.Frame(window, bg=CREAM)
menu.pack(side="left", fill="y", pady=20)
content = tk.Frame(window, bg=CREAM)
content.pack(side="left", fill="both", expand=True, padx=26, pady=(4, 10))

pages = {"Predict": predict_page, "Heat Test": heat_page, "Battery Data": data_page, "Limits": limits_page}
for name in pages:
    button = ttk.Button(menu, text=name, style="Menu.TButton", width=16, command=pages[name])
    button.pack(fill="x")
    menu_buttons.append(button)

predict_page()
window.mainloop()
