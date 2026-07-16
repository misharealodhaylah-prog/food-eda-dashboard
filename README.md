# Food Products EDA Dashboard

Interactive Streamlit version of `notebooks/projectEDA.ipynb`.

## Project structure

```
.
├── app/
│   └── app.py                     # Streamlit dashboard
├── assets/                        # screenshots / images (optional)
├── data/
│   ├── cleaned_food_products.csv
│   └── foods_health_scores_allergens.csv
├── notebooks/
│   └── projectEDA.ipynb
├── requirements.txt
└── README.md
```

## Run it

From the repo root:

```bash
pip install -r requirements.txt
streamlit run app/app.py
```

The app finds `data/cleaned_food_products.csv` and
`data/foods_health_scores_allergens.csv` automatically (paths are resolved
relative to `app/app.py`, so it works no matter which folder you launch it
from). You can also upload different CSVs from the sidebar.

## What's inside

- **Sidebar filters**: Nutri-Score, NOVA Group, Eco-Score, brand, energy range,
  allergen exclusion, and an outlier-zoom toggle. Everything downstream updates live.
- **🏠 Overview**: KPIs, sample rows, dtypes, summary statistics.
- **🧹 Data Cleaning**: missing-value chart from the raw file and a summary of the
  cleaning steps (drops, imputation).
- **📊 Univariate**: histograms, boxplots, and category counts for Nutri-Score,
  NOVA, and Eco-Score.
- **🔗 Bivariate & Multivariate**: correlation heatmap, scatter plots (with an
  optional Nutri-Score color-by), average nutrient by Nutri-Score, top brands by
  energy, and the Nutri-Score × NOVA stacked bar.
- **⚠️ Allergens**: prevalence of gluten, dairy, nuts, soy, eggs, and fish.
- **📝 Insights Summary**: the notebook's key takeaways.
- **Language toggle** (English / العربية) switches every insight callout.
- **Download button** exports the currently filtered data as CSV.
