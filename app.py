import math
import os
import pickle
from pathlib import Path

import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)

with open(Path(__file__).with_name("linear.pkl"), "rb") as f:
    model = pickle.load(f)

# name (must match the model), label, min, max, step, default
FIELDS = [
    ("Square_Footage", "Living area (sq ft)", 300, 10000, 1, 2000),
    ("Num_Bedrooms", "Bedrooms", 1, 10, 1, 3),
    ("Num_Bathrooms", "Bathrooms", 1, 10, 1, 2),
    ("Year_Built", "Year built", 1900, 2026, 1, 2000),
    ("Lot_Size", "Lot size (acres)", 0.1, 10, "any", 2.0),
    ("Garage_Size", "Garage (cars)", 0, 5, 1, 1),
    ("Neighborhood_Quality", "Neighbourhood quality (1 to 10)", 1, 10, 1, 5),
]

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>House price estimator</title>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,800&family=Figtree:wght@400;600&display=swap" rel="stylesheet">
<style>
  :root { --ink:#14312b; --leaf:#1f6f54; --mist:#e6efe9; --paper:#fff; --sun:#f2b632; }
  * { box-sizing:border-box; margin:0; }
  body { font-family:Figtree,system-ui,sans-serif; background:var(--mist); color:var(--ink);
         min-height:100vh; display:grid; place-items:center; padding:24px; }
  main { width:100%; max-width:920px; display:grid; grid-template-columns:5fr 7fr;
         background:var(--paper); border-radius:20px; overflow:hidden;
         box-shadow:0 24px 60px rgba(20,49,43,.18); }
  aside { background:var(--ink); color:#fff; padding:36px; display:flex;
          flex-direction:column; justify-content:space-between; gap:28px; }
  h1 { font:800 2.4rem/1.05 "Bricolage Grotesque",sans-serif; }
  aside p { color:#c3d8cf; margin-top:12px; line-height:1.6; }
  svg { width:100%; max-width:260px; }
  .result { border-top:2px solid var(--sun); padding-top:16px; }
  .price { font:800 2.6rem "Bricolage Grotesque",sans-serif; color:var(--sun); overflow-wrap:anywhere; }
  form { padding:36px; display:grid; grid-template-columns:1fr 1fr; gap:18px; align-content:center; }
  label { display:block; font-weight:600; font-size:.92rem; }
  label.wide { grid-column:1 / -1; }
  input { width:100%; margin-top:6px; padding:12px; font:inherit; color:var(--ink);
          border:1.5px solid #c9d8d0; border-radius:8px; }
  input:focus, button:focus-visible { outline:3px solid var(--sun); outline-offset:1px; }
  button { grid-column:1 / -1; padding:15px; font:600 1.05rem Figtree,sans-serif;
           background:var(--leaf); color:#fff; border:0; border-radius:8px; cursor:pointer; }
  button:hover { background:var(--ink); }
  @media (max-width:700px) { main { grid-template-columns:1fr; } form { grid-template-columns:1fr; padding:24px; } }
</style>
</head>
<body>
<main>
  <aside>
    <div>
      <h1>What is your house worth?</h1>
      <p>Enter the details of the property to get an estimated price.</p>
    </div>
    <svg viewBox="0 0 200 130" fill="none" stroke="#7fb8a0" stroke-width="3" stroke-linejoin="round" aria-hidden="true">
      <path d="M10 120H190M30 120V60L80 20L130 60V120M130 75H175V120M65 120V85H95V120M45 68H65V80H45zM142 90H163V104H142z"/>
      <circle cx="165" cy="30" r="14" stroke="#f2b632"/>
    </svg>
    <div class="result" aria-live="polite">
      {% if price %}<div>Estimated price</div><div class="price">{{ price }}</div>
      {% elif error %}<div>{{ error }}</div>
      {% else %}<div>Your estimate will appear here.</div>{% endif %}
    </div>
  </aside>
  <form method="post">
    {% for name, label, low, high, step, default in fields %}
    <label {% if loop.last %}class="wide"{% endif %}>{{ label }}
      <input type="number" name="{{ name }}" min="{{ low }}" max="{{ high }}" step="{{ step }}"
             value="{{ values.get(name, default) }}" required>
    </label>
    {% endfor %}
    <button type="submit">Estimate price</button>
  </form>
</main>
</body>
</html>"""


@app.route("/", methods=["GET", "POST"])
def home():
    price = error = None
    if request.method == "POST":
        try:
            row = {}
            for name, label, low, high, *_ in FIELDS:
                value = float(request.form.get(name, ""))
                if not math.isfinite(value) or not low <= value <= high:
                    raise ValueError(f"{label} must be between {low} and {high}.")
                row[name] = value
            result = float(model.predict(pd.DataFrame([row]))[0])
            if result > 0:
                price = f"${result:,.0f}"
            else:
                error = "These details are outside what the model can estimate."
        except ValueError as e:
            error = str(e) if "must be" in str(e) else "Please fill every field with a number."
    return render_template_string(
        PAGE, fields=FIELDS, values=request.form, price=price, error=error
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
