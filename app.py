from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from flask import Flask, request

app = Flask(__name__)


@dataclass(frozen=True)
class Material:
    name: str
    density: float
    price_per_kg: float


MATERIALS: Dict[str, Material] = {
    "PLA": Material(name="PLA", density=1.24, price_per_kg=22.0),
    "PETG": Material(name="PETG", density=1.27, price_per_kg=26.0),
    "ABS": Material(name="ABS", density=1.04, price_per_kg=24.0),
}


@app.route("/", methods=["GET", "POST"])
def index() -> str:
    defaults = {
        "filament_weight": 120.0,
        "print_hours": 3,
        "print_minutes": 30,
        "material_type": "PLA",
        "electricity_cost": 0.18,
        "filament_cost": MATERIALS["PLA"].price_per_kg,
        "printer_power": 120,
        "density": MATERIALS["PLA"].density,
    }

    values = defaults.copy()
    results = None

    if request.method == "POST":
        values["filament_weight"] = float(request.form.get("filament_weight", 0) or 0)
        values["print_hours"] = int(request.form.get("print_hours", 0) or 0)
        values["print_minutes"] = int(request.form.get("print_minutes", 0) or 0)
        values["material_type"] = request.form.get("material_type", "PLA")
        values["electricity_cost"] = float(request.form.get("electricity_cost", 0) or 0)
        values["filament_cost"] = float(request.form.get("filament_cost", 0) or 0)
        values["printer_power"] = float(request.form.get("printer_power", 0) or 0)
        values["density"] = float(request.form.get("density", 0) or 0)

        total_hours = values["print_hours"] + values["print_minutes"] / 60
        material_cost = (values["filament_weight"] / 1000) * values["filament_cost"]
        electricity_cost = (values["printer_power"] / 1000) * total_hours * values["electricity_cost"]
        total_cost = material_cost + electricity_cost
        suggested_price = total_cost * 1.35

        results = {
            "total_hours": total_hours,
            "material_cost": material_cost,
            "electricity_cost": electricity_cost,
            "total_cost": total_cost,
            "suggested_price": suggested_price,
        }

    material_options = "".join(
        (
            f"<option value=\"{key}\""
            f" {'selected' if values['material_type'] == key else ''}"
            f" data-density=\"{material.density}\""
            f" data-price=\"{material.price_per_kg}\">"
            f"{material.name}</option>"
        )
        for key, material in MATERIALS.items()
    )

    if results:
        results_block = """
        <div class=\"results\">
          <div class=\"result-item\">
            <span>Total Print Time</span>
            <strong>{total_hours:.2f} hrs</strong>
          </div>
          <div class=\"result-item\">
            <span>Material Cost</span>
            <strong>${material_cost:.2f}</strong>
          </div>
          <div class=\"result-item\">
            <span>Electricity Cost</span>
            <strong>${electricity_cost:.2f}</strong>
          </div>
          <div class=\"result-item\">
            <span>Total Cost</span>
            <strong>${total_cost:.2f}</strong>
          </div>
          <div class=\"result-item highlight\">
            <span>Suggested Selling Price</span>
            <strong>${suggested_price:.2f}</strong>
          </div>
        </div>
        """.format(**results)
    else:
        results_block = "<p>Enter your print details to see a full cost breakdown.</p>"

    replacements = {
        "FILAMENT_WEIGHT": f"{values['filament_weight']}",
        "PRINT_HOURS": f"{values['print_hours']}",
        "PRINT_MINUTES": f"{values['print_minutes']}",
        "DENSITY": f"{values['density']}",
        "FILAMENT_COST": f"{values['filament_cost']}",
        "ELECTRICITY_COST": f"{values['electricity_cost']}",
        "PRINTER_POWER": f"{values['printer_power']}",
        "MATERIAL_OPTIONS": material_options,
        "RESULTS_BLOCK": results_block,
    }

    html = TEMPLATE
    for key, value in replacements.items():
        html = html.replace(f"[[{key}]]", value)

    return html


TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Green3D Cost Calculator</title>
    <link
      href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap"
      rel="stylesheet"
    />
    <style>
      :root {
        --bg: #f8f9fa;
        --primary: #a8e6cf;
        --secondary: #dcedc1;
        --text: #2b3a32;
        --accent: #ffaaa5;
        --shadow: 0 20px 40px rgba(43, 58, 50, 0.1);
      }

      * {
        box-sizing: border-box;
        font-family: "Poppins", sans-serif;
      }

      body {
        margin: 0;
        background: var(--bg);
        color: var(--text);
      }

      .page {
        max-width: 1200px;
        margin: 0 auto;
        padding: 48px 24px 64px;
      }

      .hero {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 32px;
        flex-wrap: wrap;
      }

      .hero-text {
        max-width: 560px;
      }

      .hero h1 {
        font-size: 2.8rem;
        margin-bottom: 12px;
      }

      .hero p {
        font-size: 1.1rem;
        opacity: 0.8;
      }

      .badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 16px;
        background: var(--secondary);
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.9rem;
      }

      .layout {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
        gap: 24px;
        margin-top: 36px;
      }

      .card {
        background: white;
        border-radius: 24px;
        padding: 24px;
        box-shadow: var(--shadow);
      }

      .card h2 {
        margin-top: 0;
      }

      label {
        display: block;
        font-weight: 500;
        margin-top: 16px;
        margin-bottom: 8px;
      }

      input,
      select {
        width: 100%;
        padding: 12px 14px;
        border-radius: 14px;
        border: 1px solid #e3e8eb;
        background: #fdfdfd;
        font-size: 0.95rem;
      }

      .grid-2 {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 16px;
      }

      .button {
        margin-top: 24px;
        width: 100%;
        padding: 14px;
        border: none;
        border-radius: 16px;
        background: var(--primary);
        font-weight: 600;
        font-size: 1rem;
        color: var(--text);
        cursor: pointer;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        box-shadow: 0 12px 20px rgba(168, 230, 207, 0.5);
      }

      .button:hover {
        transform: translateY(-2px);
      }

      .results {
        display: grid;
        gap: 16px;
      }

      .result-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 16px;
        background: var(--bg);
        border-radius: 16px;
      }

      .highlight {
        background: var(--accent);
        color: #2b3a32;
        font-weight: 600;
      }

      .note {
        font-size: 0.85rem;
        opacity: 0.7;
        margin-top: 16px;
      }

      @media (max-width: 720px) {
        .hero {
          flex-direction: column;
          align-items: flex-start;
        }

        .hero h1 {
          font-size: 2.2rem;
        }
      }
    </style>
  </head>
  <body>
    <div class="page">
      <div class="hero">
        <div class="hero-text">
          <span class="badge">Pastel Soft UI • Green3D</span>
          <h1>Precise 3D Print Costing, in Minutes.</h1>
          <p>
            Green3D helps makers and studios calculate material and energy costs
            with a calming, pastel UI and a clean, professional layout.
          </p>
        </div>
        <div class="card" style="max-width: 340px;">
          <h2>Material Library</h2>
          <p>Select a material to auto-fill density and pricing.</p>
          <div class="result-item">
            <span>PLA</span>
            <strong>$22/kg</strong>
          </div>
          <div class="result-item">
            <span>PETG</span>
            <strong>$26/kg</strong>
          </div>
          <div class="result-item">
            <span>ABS</span>
            <strong>$24/kg</strong>
          </div>
        </div>
      </div>

      <div class="layout">
        <form class="card" method="post">
          <h2>Manual Calculator</h2>
          <label for="material_type">Material Type</label>
          <select id="material_type" name="material_type">
            [[MATERIAL_OPTIONS]]
          </select>

          <label for="filament_weight">Filament Weight (g)</label>
          <input
            id="filament_weight"
            name="filament_weight"
            type="number"
            min="0"
            step="0.1"
            value="[[FILAMENT_WEIGHT]]"
            required
          />

          <label>Print Time</label>
          <div class="grid-2">
            <input
              id="print_hours"
              name="print_hours"
              type="number"
              min="0"
              step="1"
              value="[[PRINT_HOURS]]"
              required
            />
            <input
              id="print_minutes"
              name="print_minutes"
              type="number"
              min="0"
              max="59"
              step="1"
              value="[[PRINT_MINUTES]]"
              required
            />
          </div>

          <label for="density">Material Density (g/cm³)</label>
          <input
            id="density"
            name="density"
            type="number"
            min="0"
            step="0.01"
            value="[[DENSITY]]"
          />

          <label for="filament_cost">Filament Cost ($/kg)</label>
          <input
            id="filament_cost"
            name="filament_cost"
            type="number"
            min="0"
            step="0.1"
            value="[[FILAMENT_COST]]"
            required
          />

          <label for="electricity_cost">Electricity Cost ($/kWh)</label>
          <input
            id="electricity_cost"
            name="electricity_cost"
            type="number"
            min="0"
            step="0.01"
            value="[[ELECTRICITY_COST]]"
            required
          />

          <label for="printer_power">Printer Power (W)</label>
          <input
            id="printer_power"
            name="printer_power"
            type="number"
            min="0"
            step="1"
            value="[[PRINTER_POWER]]"
            required
          />

          <button class="button" type="submit">Calculate Cost</button>
          <div class="note">Suggested pricing uses a 35% margin.</div>
        </form>

        <div class="card">
          <h2>Cost Breakdown</h2>
          [[RESULTS_BLOCK]]
        </div>
      </div>
    </div>
    <script>
      const materialSelect = document.getElementById("material_type");
      const densityInput = document.getElementById("density");
      const filamentCostInput = document.getElementById("filament_cost");

      materialSelect.addEventListener("change", (event) => {
        const option = event.target.selectedOptions[0];
        densityInput.value = option.dataset.density || densityInput.value;
        filamentCostInput.value = option.dataset.price || filamentCostInput.value;
      });
    </script>
  </body>
</html>
"""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
