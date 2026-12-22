# HeatFade

**Can an AI predict battery life in heat it has never seen?**

**Website and demo video:** https://workwithankurraghukulkarni-crypto.github.io/heatfade/

HeatFade is a small Python app that predicts how long electric-vehicle-type lithium-ion cells last. It then checks what happens when the AI has never seen hot weather.

*Capacity fade* is the technical term for a battery slowly losing its capacity. HeatFade studies that fade in heat.

## The question

If an AI learns only from batteries tested at 15 °C and 25 °C, can it still predict battery life at 35 °C?

## What I found

Average error on the 35 °C cells (lower is better):

| Battery | Method | Heat hidden from the AI | AI has seen other 35 °C cells |
|---|---|---|---|
| LFP | Straight line | 19% | 16% |
| LFP | Nearest match | **68%** | 19% |
| NCA | Straight line | 26% | 17% |
| NCA | Nearest match | 9% | 19% |
| NMC | Straight line | **51%** | 17% |
| NMC | Nearest match | 15% | 14% |

- With heat hidden, neither simple method worked well for all three battery types.
- Heat did not act the same way on every battery. From 15 to 35 °C, LFP cells lasted shorter and NMC cells lasted longer. Sandia's own paper reports the same directions.
- Some errors are close to each other, and the data is small, so this is a first result and not a final answer.

## The app

| Page | What it does |
|---|---|
| Predict | Choose a battery, temperature and discharge speed, and see the predicted life |
| Heat Test | Compares the AI with and without heat data |
| Battery Data | All 56 real cells |
| Limits | What the project cannot do |

## How to run it

**On a Mac or Windows computer**

1. Install Python 3 from [python.org/downloads](https://www.python.org/downloads/).
2. Open the `fonts` folder and install the fonts (double-click each one).
3. Open a terminal in this folder and run:

```bash
python3 -m pip install -r requirements.txt
python3 app.py
```

On Windows, type `python` instead of `python3`.

**On GitHub Codespaces**

1. Click **Code**, then **Codespaces**, then **Create codespace on main**. The first start takes a few minutes.
2. Open the **Ports** tab and click the globe icon next to port 6080. Click **Connect** and use the password `vscode`.
3. Run `python app.py` in the terminal, then look at that browser tab.

To print only the results, run `python model.py`.

## Project structure

| File | What it does |
|---|---|
| `app.py` | All the screens (Tkinter) |
| `model.py` | The prediction methods and the heat test |
| `battery_data.csv` | The 56 battery cells |
| `requirements.txt` | The two libraries needed |
| `setup.sh` | Installs the libraries and fonts on GitHub Codespaces |
| `.devcontainer/` | Gives the codespace a screen, so the app window can open |
| `docs/` | The project website |
| `fonts/` | Inter and Source Serif 4 (free, SIL Open Font License) |

## Limits

- Only 56 cells, with 3 to 11 cells for each battery type and temperature.
- Small single cells in a lab, not full car batteries.
- Tested only from 15 to 35 °C. Above that, the app just continues its line (shown dashed), so the number is only a guess. Other studies say NMC usually starts to wear faster above about 35 °C.
- LFP counts as worn out at 90% of its capacity, but NCA and NMC at 80%. LFP life should not be compared directly with the others.
- Some LFP cells at 25 °C may have been stopped early, so their real life may be longer than shown.
- The size of the errors depends on how "worn out" is defined. With another study's definition, the straight line was still worse on NCA and NMC when heat was hidden, but the good NCA and NMC results of the nearest match did not hold.

## Data credit

- **Battery tests:** Y. Preger et al., "Degradation of Commercial Lithium-ion Cells as a Function of Chemistry and Cycling Conditions", *Journal of The Electrochemical Society*, 2020, 167, 120532. Sandia National Laboratories, shared through Battery Archive (batteryarchive.org).
- **Cycle life numbers:** L. Sugiarto, Z. Huang and Y. Lu, "Battery lifetime prediction using surface temperature features from early cycle data", *Energy & Environmental Science*, 2025, 18, 2511–2523, Supplementary Information, DOI 10.1039/D4EE05179C (open access, Creative Commons BY). I put their numbers into one CSV table. All 56 rows were checked against the paper's table.

## Related work

S. K. Mulpuri, B. Sah and P. Kumar, "Beyond drive cycles: mapping the intricacies of electric vehicle battery health in diverse environments and driving conditions", *RSC Advances*, 2025, 15, 30980. This study used computer models to compare battery life across Indian climates and riding patterns, for electric two-wheelers. HeatFade asks a different question: can a simple AI be trusted in heat it has never seen?

## Credits

**Ankur Kulkarni**, Bachelor of Science in Computer Science, Illinois Institute of Technology. The code was written with help from an AI assistant.
