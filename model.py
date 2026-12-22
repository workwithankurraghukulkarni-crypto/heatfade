# model.py
# The data, the AI and the heat test. No screens in here.
# To see only the results, run:  python model.py

import csv
import os

from sklearn.linear_model import LinearRegression

# find the csv file, it is in the same folder as this file
FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(FOLDER, "battery_data.csv")

BATTERY_TYPES = ["LFP", "NCA", "NMC"]
METHODS = ["Straight line", "Nearest match", "Average guess"]


# ---------- reading the data ----------

def load_cells():
    # every row in the csv is one real battery cell
    cells = []
    with open(DATA_FILE, encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cell = {
                "type": row["battery_type"],
                "temp": float(row["temperature_c"]),
                "speed": float(row["discharge_speed_c"]),
                "cell": row["cell"],
                "life": int(row["cycle_life"]),
            }
            cells.append(cell)
    return cells


def cells_of(cells, battery_type):
    # keep only one battery type, for example only LFP
    return [cell for cell in cells if cell["type"] == battery_type]


def average(numbers):
    return sum(numbers) / len(numbers)


# ---------- three ways to predict battery life ----------

def straight_line(training, temp, speed):
    # linear regression, the same fit() and predict() idea as in CS50 AI
    x = []
    y = []
    for cell in training:
        x.append([cell["temp"], cell["speed"]])
        y.append(cell["life"])

    line = LinearRegression()
    line.fit(x, y)
    answer = line.predict([[temp, speed]])[0]

    # a battery can't last less than 0 cycles
    if answer < 0:
        answer = 0
    return answer


def nearest_match(training, temp, speed):
    # step 1: keep the cells with the closest temperature
    smallest_gap = min([abs(cell["temp"] - temp) for cell in training])
    same_temp = [cell for cell in training if abs(cell["temp"] - temp) == smallest_gap]

    # step 2: from those, keep the cells with the closest speed
    smallest_gap = min([abs(cell["speed"] - speed) for cell in same_temp])
    matches = [cell for cell in same_temp if abs(cell["speed"] - speed) == smallest_gap]

    return average([cell["life"] for cell in matches])


def average_guess(training):
    # not AI, just the average. A good method should beat this one.
    return average([cell["life"] for cell in training])


def predict(method, training, temp, speed):
    # calls the method the user picked
    if method == "Straight line":
        return straight_line(training, temp, speed)
    elif method == "Nearest match":
        return nearest_match(training, temp, speed)
    else:
        return average_guess(training)


# ---------- the heat test (the main question) ----------

def percent_error(guess, real):
    return abs(guess - real) / real * 100


def heat_test(cells, battery_type, method):
    # Predict every 35 °C cell two times:
    #   hidden = the AI only saw 15 and 25 °C cells
    #   seen   = the AI also saw the other 35 °C cells
    group = cells_of(cells, battery_type)
    cool_cells = [cell for cell in group if cell["temp"] < 35]
    hot_cells = [cell for cell in group if cell["temp"] == 35]

    hidden_errors = []
    seen_errors = []

    for test_cell in hot_cells:
        guess = predict(method, cool_cells, test_cell["temp"], test_cell["speed"])
        hidden_errors.append(percent_error(guess, test_cell["life"]))

        # leave out the cell we are testing, or the AI would already know the answer
        other_cells = [cell for cell in group if cell != test_cell]
        guess = predict(method, other_cells, test_cell["temp"], test_cell["speed"])
        seen_errors.append(percent_error(guess, test_cell["life"]))

    return average(hidden_errors), average(seen_errors)


# ---------- small helpers for the app ----------

def average_life(cells, battery_type, temp):
    group = [cell for cell in cells_of(cells, battery_type) if cell["temp"] == temp]
    return average([cell["life"] for cell in group])


def count_similar(cells, battery_type, temp, speed):
    # how many real cells were tested close to what the user picked?
    count = 0
    for cell in cells_of(cells, battery_type):
        if abs(cell["temp"] - temp) <= 5 and cell["speed"] == speed:
            count += 1
    return count


# ---------- print the results ----------

if __name__ == "__main__":
    cells = load_cells()
    print("Cells loaded:", len(cells))

    print("\nAverage real life in cycles")
    for battery in BATTERY_TYPES:
        for temp in [15, 25, 35]:
            print(f"{battery} at {temp} °C: {average_life(cells, battery, temp):.0f}")

    print("\nAverage error on the 35 °C cells")
    for battery in BATTERY_TYPES:
        for method in METHODS:
            hidden, seen = heat_test(cells, battery, method)
            print(f"{battery}, {method}: heat hidden {hidden:.0f}%, heat seen {seen:.0f}%")
