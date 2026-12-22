// script.js
// The same data and the same maths as model.py, but in JavaScript,
// so visitors can try HeatFade in the browser.

// ---------- 1. THE DATA ----------
// Every row is one real cell: battery type, temperature (°C), discharge speed (C), life (cycles)
const CELLS = [
  ["LFP", 15, 1, 4336], ["LFP", 15, 1, 3549], ["LFP", 15, 2, 3614], ["LFP", 15, 2, 3485],
  ["LFP", 25, 0.5, 3047], ["LFP", 25, 1, 3515], ["LFP", 25, 1, 3544], ["LFP", 25, 1, 3032],
  ["LFP", 25, 1, 3026], ["LFP", 25, 2, 3538], ["LFP", 25, 3, 2326], ["LFP", 25, 3, 2147],
  ["LFP", 25, 3, 1581], ["LFP", 25, 3, 2175], ["LFP", 35, 1, 1898], ["LFP", 35, 1, 1833],
  ["LFP", 35, 1, 2326], ["LFP", 35, 2, 2326], ["LFP", 35, 2, 1804],
  ["NCA", 15, 1, 342], ["NCA", 15, 2, 312], ["NCA", 15, 2, 329], ["NCA", 25, 0.5, 383],
  ["NCA", 25, 0.5, 331], ["NCA", 25, 1, 493], ["NCA", 25, 1, 493], ["NCA", 25, 1, 378],
  ["NCA", 25, 1, 541], ["NCA", 25, 2, 455], ["NCA", 25, 2, 452], ["NCA", 35, 1, 449],
  ["NCA", 35, 1, 459], ["NCA", 35, 1, 647], ["NCA", 35, 2, 467], ["NCA", 35, 2, 422],
  ["NMC", 15, 1, 164], ["NMC", 15, 1, 214], ["NMC", 15, 2, 156], ["NMC", 15, 2, 151],
  ["NMC", 25, 0.5, 546], ["NMC", 25, 0.5, 569], ["NMC", 25, 1, 515], ["NMC", 25, 1, 779],
  ["NMC", 25, 1, 391], ["NMC", 25, 1, 467], ["NMC", 25, 2, 626], ["NMC", 25, 3, 723],
  ["NMC", 25, 3, 421], ["NMC", 25, 3, 692], ["NMC", 25, 3, 902], ["NMC", 35, 1, 657],
  ["NMC", 35, 1, 523], ["NMC", 35, 1, 778], ["NMC", 35, 1, 653], ["NMC", 35, 2, 660],
  ["NMC", 35, 2, 765],
];

const BATTERIES = ["LFP", "NCA", "NMC"];


// ---------- 2. THE AI (compare with model.py) ----------
function cellsOf(battery) {
  return CELLS.filter(cell => cell[0] === battery);
}

function average(numbers) {
  let total = 0;
  for (const number of numbers) total += number;
  return total / numbers.length;
}

function straightLine(training, temp, speed) {
  // Finds the best a, b and c for: life = a + b * temperature + c * speed
  const meanT = average(training.map(cell => cell[1]));
  const meanS = average(training.map(cell => cell[2]));
  const meanL = average(training.map(cell => cell[3]));

  let tt = 0, ss = 0, ts = 0, tl = 0, sl = 0;
  for (const cell of training) {
    const t = cell[1] - meanT;
    const s = cell[2] - meanS;
    const l = cell[3] - meanL;
    tt += t * t;  ss += s * s;  ts += t * s;  tl += t * l;  sl += s * l;
  }
  const b = (tl * ss - sl * ts) / (tt * ss - ts * ts);
  const c = (sl * tt - tl * ts) / (tt * ss - ts * ts);
  const life = meanL + b * (temp - meanT) + c * (speed - meanS);
  return Math.max(life, 0);
}

function nearestMatch(training, temp, speed) {
  // First the closest temperature, then the closest speed
  let gap = Math.min(...training.map(cell => Math.abs(cell[1] - temp)));
  const sameTemp = training.filter(cell => Math.abs(cell[1] - temp) === gap);
  gap = Math.min(...sameTemp.map(cell => Math.abs(cell[2] - speed)));
  const matches = sameTemp.filter(cell => Math.abs(cell[2] - speed) === gap);
  return average(matches.map(cell => cell[3]));
}

function predict(method, training, temp, speed) {
  if (method === "Straight line") return straightLine(training, temp, speed);
  if (method === "Nearest match") return nearestMatch(training, temp, speed);
  return average(training.map(cell => cell[3]));
}

function heatTest(battery, method) {
  // Predict every 35 °C cell twice: with heat hidden, and with heat seen
  const group = cellsOf(battery);
  const cool = group.filter(cell => cell[1] < 35);
  const hot = group.filter(cell => cell[1] === 35);
  const hidden = [], seen = [];
  for (const test of hot) {
    const others = group.filter(cell => cell !== test);
    const guess1 = predict(method, cool, test[1], test[2]);
    const guess2 = predict(method, others, test[1], test[2]);
    hidden.push(Math.abs(guess1 - test[3]) / test[3] * 100);
    seen.push(Math.abs(guess2 - test[3]) / test[3] * 100);
  }
  return [average(hidden), average(seen)];
}


// ---------- 3. SMALL HELPERS ----------
function find(id) {
  return document.getElementById(id);
}

function commas(number) {
  return Math.round(number).toLocaleString("en-US");
}


// ---------- 4. THE LIVE PREDICTOR ----------
const HOT_WARNING = {
  LFP: "LFP was already lasting shorter as it got hotter.",
  NCA: "The data does not show if NCA really lasts longer in more heat.",
  NMC: "Other studies say NMC usually starts to wear faster above about 35 °C, so the real life may be shorter.",
};

function drawPrediction() {
  const battery = find("battery").value;
  const speed = Number(find("speed").value);
  const method = find("method").value;
  const temp = Number(find("temp").value);
  const training = cellsOf(battery);
  const life = predict(method, training, temp, speed);

  find("tempText").textContent = temp + " °C";
  find("life").textContent = "about " + commas(Math.round(life / 10) * 10) + " cycles";
  find("worn").textContent = "until it holds " + (battery === "LFP" ? "90%" : "80%") + " of its first capacity";

  // Can we trust the answer?
  const similar = training.filter(cell => Math.abs(cell[1] - temp) <= 5 && cell[2] === speed).length;
  const note = find("note");
  if (temp > 35) {
    note.textContent = "Be careful: no cell was tested above 35 °C, so this number is only a guess. " + HOT_WARNING[battery];
  } else if (similar === 0) {
    note.textContent = "Be careful: no real cell was tested close to these settings.";
  } else {
    note.textContent = "Real cells tested close to these settings: " + similar + ". Now try moving the temperature above 35 °C.";
  }
  note.classList.toggle("warning", temp > 35 || similar === 0);

  drawChart(method, training, temp, speed, life);
}

function drawChart(method, training, temp, speed, life) {
  const svg = find("chart");
  const width = svg.clientWidth, height = svg.clientHeight;
  const left = 46, right = width - 12, top = 12, bottom = height - 40;

  // The biggest number on the chart, and a neat step for the grid lines
  let biggest = Math.max(...training.map(cell => cell[3]));
  for (let t = 15; t <= 45; t++) biggest = Math.max(biggest, predict(method, training, t, speed));
  const step = biggest > 2000 ? 1000 : biggest > 700 ? 250 : 200;
  const highest = biggest * 1.08;

  const x = t => left + (t - 14) / 32 * (right - left);
  const y = value => bottom - value / highest * (bottom - top);

  // Pink area: never tested
  let drawing = `<rect x="${x(35.7)}" y="${top}" width="${right - x(35.7)}" height="${bottom - top}" fill="#FCE7EF"/>`;
  drawing += `<text x="${(x(35.7) + right) / 2}" y="${bottom - 10}" text-anchor="middle" fill="#7A1240">never tested</text>`;

  // Grid lines and numbers
  for (let value = 0; value <= highest; value += step) {
    drawing += `<line x1="${left}" x2="${right}" y1="${y(value)}" y2="${y(value)}" stroke="${value === 0 ? "#5B6472" : "#DFE7F1"}"/>`;
    drawing += `<text x="${left - 8}" y="${y(value) + 4}" text-anchor="end" fill="#5B6472">${commas(value)}</text>`;
  }
  for (const t of [15, 25, 35, 45]) {
    drawing += `<text x="${x(t)}" y="${bottom + 18}" text-anchor="middle" fill="#5B6472">${t} °C</text>`;
  }
  drawing += `<text x="${left}" y="${height - 4}" fill="#5B6472">Life in cycles. Grey dots are real cells.</text>`;

  // Solid line where we have data, dashed line where we don't
  const path = (from, to) => {
    let points = "";
    for (let t = from; t <= to; t++) points += x(t) + "," + y(predict(method, training, t, speed)) + " ";
    return points;
  };
  drawing += `<polyline points="${path(15, 35)}" fill="none" stroke="#2E4F86" stroke-width="2.5"/>`;
  drawing += `<polyline points="${path(35, 45)}" fill="none" stroke="#2E4F86" stroke-width="2.5" stroke-dasharray="7 5"/>`;

  // Real cells, then the visitor's choice
  for (const cell of training) {
    drawing += `<circle cx="${x(cell[1])}" cy="${y(cell[3])}" r="5" fill="#8C95A3" stroke="#fff" stroke-width="1.5"><title>${cell[0]}, ${cell[1]} °C, ${cell[2]}C: ${commas(cell[3])} cycles</title></circle>`;
  }
  drawing += `<circle cx="${x(temp)}" cy="${y(life)}" r="9" fill="#F2C230" stroke="#1E2430" stroke-width="2"/>`;
  svg.innerHTML = drawing;
}

for (const id of ["battery", "speed", "method", "temp"]) {
  find(id).addEventListener("input", drawPrediction);
}
window.addEventListener("resize", drawPrediction);


// ---------- 5. THE TEST: 56 DOTS ----------
function drawCells() {
  let html = "";
  for (const temp of [15, 25, 35]) {
    const count = CELLS.filter(cell => cell[1] === temp).length;
    const hidden = temp === 35;
    html += `<div class="group ${hidden ? "hidden" : ""}">
      <h3>${temp} °C</h3>
      <p>${count} cells, ${hidden ? "hidden from the AI" : "the AI learns"}</p>
      <div class="dots">${"<i></i>".repeat(count)}</div>
    </div>`;
  }
  find("cells").innerHTML = html;
}


// ---------- 6. RESULTS ----------
const MEANINGS = {
  "Straight line": "NMC life jumps a lot between 15 and 25 °C, then almost stops rising. The line never saw that, so it kept going up and guessed far too high.",
  "Nearest match": "This method copies the closest cells it knows, the 25 °C ones. But LFP wears out much faster at 35 °C, so the copy was far too high.",
  "Average guess": "This is not AI. It always answers with the average life. A useful AI should beat it, but for NCA the straight line did not.",
};

function drawResults(method) {
  let html = "";
  for (const battery of BATTERIES) {
    const [hidden, seen] = heatTest(battery, method);
    html += `<div class="row"><strong>${battery}</strong><div>
      <div class="track"><i class="yellow" style="width:${hidden * 1.2}%"></i>${Math.round(hidden)}%</div>
      <div class="track"><i class="blue" style="width:${seen * 1.2}%"></i>${Math.round(seen)}%</div>
    </div></div>`;
  }
  find("bars").innerHTML = html;
  find("meaning").textContent = MEANINGS[method];
  for (const button of document.querySelectorAll(".switch button")) {
    button.setAttribute("aria-pressed", button.dataset.method === method);
  }
}

for (const button of document.querySelectorAll(".switch button")) {
  button.addEventListener("click", () => drawResults(button.dataset.method));
}

function drawLifeTable() {
  const effect = { LFP: "Shorter", NCA: "Somewhat longer", NMC: "Longer" };
  let html = "";
  for (const battery of BATTERIES) {
    html += `<tr><td><b>${battery}</b></td>`;
    for (const temp of [15, 25, 35]) {
      const lives = cellsOf(battery).filter(cell => cell[1] === temp).map(cell => cell[3]);
      html += `<td>${commas(average(lives))}</td>`;
    }
    html += `<td>${effect[battery]}</td></tr>`;
  }
  find("lifeTable").innerHTML = html;
}


// ---------- 7. INDIA ----------
const PLACES = [
  { name: "Kaza, Spiti", low: -29, high: -20, open: true, label: "below −20 °C",
    verdict: "No, it is far too cold",
    text: "Winter in Kaza goes below −20 °C. Range drops a lot in cold like this, and charging a freezing battery can harm it for good. None of the 56 cells was tested anywhere near this." },
  { name: "Delhi", low: 7.5, high: 39.9, label: "7.5 to 39.9 °C",
    verdict: "Only partly",
    text: "A normal January night is 7.5 °C and a normal May day is 39.9 °C. One car faces both cold and heat every year, and both ends are outside the tested range." },
  { name: "Mumbai", low: 16.4, high: 34.5, label: "16.4 to 34.5 °C",
    verdict: "Mostly yes",
    text: "From a normal January night to a late-May day, Mumbai stays inside the tested range. Salty air, floods and traffic are bigger worries here, and this data says nothing about them." },
  { name: "Chennai", low: 37, high: 39, label: "about 38 °C in May",
    verdict: "Not on hot days",
    text: "A normal late-May day is about 38 °C, already past the last tested temperature. The record is 45 °C, from 2003." },
  { name: "Phalodi, Rajasthan", low: 50, high: 52, label: "record 51 °C",
    verdict: "No, it is far too hot",
    text: "Phalodi reached 51 °C in 2016. That is 16 degrees hotter than any cell in this data, so a prediction here would be pure guessing." },
];

function percent(temp) {
  return (temp + 30) / 90 * 100;   // the scale goes from -30 to 60 °C
}

function drawPlaces(chosen) {
  let html = "";
  PLACES.forEach((place, i) => {
    html += `<button type="button" class="place" data-i="${i}" aria-pressed="${i === chosen}">
      <span><b>${place.name}</b>${place.label}</span>
      <div class="lane"><div class="band"></div>
        <div class="range ${place.open ? "open" : ""}" style="left:${percent(place.low)}%;width:${percent(place.high) - percent(place.low)}%"></div>
      </div></button>`;
  });
  html += `<div class="axis"><span></span><div>` +
    [-20, 0, 15, 35, 50].map(t => `<b style="left:${percent(t)}%">${String(t).replace("-", "−")}°</b>`).join("") + `</div></div>`;
  find("places").innerHTML = html;

  const place = PLACES[chosen];
  find("placeInfo").innerHTML = `<h3>${place.name}</h3><p class="verdict">Can this data help? ${place.verdict}.</p><p>${place.text}</p>`;

  for (const button of document.querySelectorAll(".place")) {
    button.addEventListener("click", () => {
      drawPlaces(Number(button.dataset.i));
      document.querySelector(".place[aria-pressed=true]").focus();
    });
  }
}


// ---------- 8. START ----------
drawPrediction();
drawCells();
drawResults("Straight line");
drawLifeTable();
drawPlaces(1);
