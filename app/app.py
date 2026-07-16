"""
Food Products EDA Dashboard
----------------------------
Interactive Streamlit version of the projectEDA.ipynb notebook.
Loads cleaned_food_products.csv (and optionally the raw
foods_health_scores_allergens.csv for the Data Cleaning tab) and lets the
user filter, explore, and read bilingual (EN/AR) insights.

Run with:
    pip install -r requirements.txt
    streamlit run app.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

sns.set_theme(style="whitegrid")

APP_DIR = Path(__file__).resolve().parent
ACCENT = "#1B7A6E"

NUTRISCORE_ORDER = ["A", "B", "C", "D", "E", "NOT-APPLICABLE", "UNKNOWN"]
ECOSCORE_ORDER = ["A-PLUS", "A", "B", "C", "D", "E", "F", "NOT-APPLICABLE", "UNKNOWN"]
NOVA_ORDER = [1, 2, 3, 4]
NUMERIC_COLS = ["energy", "fat", "saturated_fat", "carbohydrates", "sugar", "protein", "salt", "sodium"]
ALLERGEN_COLS = ["gluten", "dairy", "nuts", "soy", "eggs", "fish"]
NUTRISCORE_PALETTE = {
    "A": "#2E7D32", "B": "#8BC34A", "C": "#FBC02D", "D": "#FB8C00",
    "E": "#D32F2F", "NOT-APPLICABLE": "#9E9E9E", "UNKNOWN": "#607D8B",
}

# --------------------------------------------------------------------------
# Page config + light styling
# --------------------------------------------------------------------------
st.set_page_config(page_title="Food Products EDA Dashboard", page_icon="🥗", layout="wide")

st.markdown(
    f"""
    <style>
    div[data-testid="stMetric"] {{
        background-color: #F4F8F7;
        border: 1px solid #E1E8E6;
        border-radius: 10px;
        padding: 0.8rem 1rem;
    }}
    div[data-testid="stMetricValue"] {{ color: {ACCENT}; }}
    .streamlit-expanderHeader {{ font-weight: 600; }}
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------
# Data loading
# --------------------------------------------------------------------------
@st.cache_data
def load_cleaned(file) -> pd.DataFrame:
    df = pd.read_csv(file)
    # Same Arabic-script filter applied in the notebook after re-reading the cleaned CSV.
    # NOTE: intentionally NOT a raw string — pandas 3.x with pyarrow-backed string
    # dtype compiles regex with RE2, which doesn't understand a literal "\u0600"
    # escape sequence. Using a normal string lets Python resolve \u0600 to the
    # actual Unicode character first, so RE2 just sees a plain character range.
    arabic_range = "[\u0600-\u06FF]"
    df = df[~df["product"].str.contains(arabic_range, regex=True, na=False)]
    df = df[~df["brands"].str.contains(arabic_range, regex=True, na=False)]
    return df


@st.cache_data
def load_raw(file) -> pd.DataFrame:
    return pd.read_csv(file)


def ordered_present(order_list, series):
    present = set(series.unique())
    return [x for x in order_list if x in present]


# --------------------------------------------------------------------------
# Sidebar — data source, language, filters
# --------------------------------------------------------------------------
st.sidebar.title("🥗 Food EDA")
st.sidebar.caption("Interactive version of projectEDA.ipynb")

with st.sidebar.expander("📁 Data source", expanded=False):
    up_clean = st.file_uploader("Upload cleaned_food_products.csv (optional)", type="csv", key="up_clean")
    up_raw = st.file_uploader("Upload foods_health_scores_allergens.csv (optional)", type="csv", key="up_raw")

default_clean_path = APP_DIR.parent / "data" / "cleaned_food_products.csv"
default_raw_path = APP_DIR.parent / "data" / "foods_health_scores_allergens.csv"

if up_clean is not None:
    df = load_cleaned(up_clean)
elif default_clean_path.exists():
    df = load_cleaned(default_clean_path)
else:
    st.error("cleaned_food_products.csv not found. Upload it in the sidebar to continue.")
    st.stop()

if up_raw is not None:
    raw_df = load_raw(up_raw)
elif default_raw_path.exists():
    raw_df = load_raw(default_raw_path)
else:
    raw_df = None

lang = st.sidebar.radio("Language / اللغة", ["English", "العربية"], horizontal=True)


def t(en, ar):
    return ar if lang == "العربية" else en


def insight(en_text, ar_text):
    text = t(en_text, ar_text)
    if lang == "العربية":
        st.markdown(
            f'<div dir="rtl" style="text-align:right; background-color:#EEF6F4; '
            f'border-right:4px solid {ACCENT}; padding:0.7rem 1rem; border-radius:6px; '
            f'margin:0.5rem 0 1rem 0;">📌 {text}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div style="background-color:#EEF6F4; border-left:4px solid {ACCENT}; '
            f'padding:0.7rem 1rem; border-radius:6px; margin:0.5rem 0 1rem 0;">📌 {text}</div>',
            unsafe_allow_html=True,
        )


st.sidebar.header(t("🔍 Filters", "🔍 عوامل التصفية"))

nutriscore_sel = st.sidebar.multiselect(
    t("Nutri-Score", "Nutri-Score"),
    options=ordered_present(NUTRISCORE_ORDER, df["nutriscore"]),
    default=ordered_present(NUTRISCORE_ORDER, df["nutriscore"]),
    key="nutriscore_filter",
)
nova_sel = st.sidebar.multiselect(
    t("NOVA Group", "مجموعة NOVA"),
    options=ordered_present(NOVA_ORDER, df["nova"]),
    default=ordered_present(NOVA_ORDER, df["nova"]),
    key="nova_filter",
)
ecoscore_sel = st.sidebar.multiselect(
    t("Eco-Score", "Eco-Score"),
    options=ordered_present(ECOSCORE_ORDER, df["ecoscore"]),
    default=ordered_present(ECOSCORE_ORDER, df["ecoscore"]),
    key="ecoscore_filter",
)
brand_sel = st.sidebar.multiselect(
    t("Brand (leave empty = all)", "العلامة التجارية (فارغ = الكل)"),
    options=sorted(df["brands"].unique().tolist()),
    default=[],
    key="brand_filter",
)
energy_min, energy_max = float(df["energy"].min()), float(df["energy"].max())
energy_range = st.sidebar.slider(
    t("Energy range (kcal/100g)", "نطاق الطاقة (سعرة/100غ)"),
    min_value=energy_min, max_value=energy_max, value=(energy_min, energy_max),
)
exclude_allergens = st.sidebar.multiselect(
    t("Exclude products containing:", "استبعاد المنتجات التي تحتوي على:"),
    options=ALLERGEN_COLS,
)
zoom_outliers = st.sidebar.checkbox(
    t("Zoom charts to typical range (hide extreme outlier tails)", "تقريب الرسوم للنطاق الطبيعي (إخفاء القيم المتطرفة)"),
    value=True,
)

if st.sidebar.button(t("↺ Reset filters", "↺ إعادة ضبط عوامل التصفية")):
    for k in ["nutriscore_filter", "nova_filter", "ecoscore_filter", "brand_filter"]:
        st.session_state.pop(k, None)
    st.rerun()

# --------------------------------------------------------------------------
# Apply filters
# --------------------------------------------------------------------------
mask = (
    df["nutriscore"].isin(nutriscore_sel)
    & df["nova"].isin(nova_sel)
    & df["ecoscore"].isin(ecoscore_sel)
    & df["energy"].between(energy_range[0], energy_range[1])
)
if brand_sel:
    mask &= df["brands"].isin(brand_sel)
for col in exclude_allergens:
    mask &= ~df[col]

fdf = df[mask]

st.title(t("🥗 Food Products EDA Dashboard", "🥗 لوحة تحليل بيانات المنتجات الغذائية"))
st.caption(
    t(
        "4,912 packaged food products · Nutri-Score, NOVA Group, Eco-Score, and nutritional facts",
        "4,912 منتجًا غذائيًا معبأً · Nutri-Score، مجموعة NOVA، Eco-Score، والقيم الغذائية",
    )
)

if fdf.empty:
    st.warning(t("⚠️ No products match the current filters. Adjust them in the sidebar.",
                  "⚠️ لا توجد منتجات مطابقة لعوامل التصفية الحالية. عدّلها من الشريط الجانبي."))
    st.stop()

st.download_button(
    t("⬇️ Download filtered data (CSV)", "⬇️ تنزيل البيانات المصفّاة (CSV)"),
    fdf.to_csv(index=False).encode("utf-8"),
    file_name="filtered_food_products.csv",
    mime="text/csv",
)

tab_overview, tab_clean, tab_uni, tab_bi, tab_allergen, tab_insights = st.tabs([
    t("🏠 Overview", "🏠 نظرة عامة"),
    t("🧹 Data Cleaning", "🧹 تنظيف البيانات"),
    t("📊 Univariate", "📊 تحليل أحادي"),
    t("🔗 Bivariate & Multivariate", "🔗 تحليل ثنائي ومتعدد"),
    t("⚠️ Allergens", "⚠️ مسببات الحساسية"),
    t("📝 Insights Summary", "📝 ملخص النتائج"),
])

# --------------------------------------------------------------------------
# TAB: Overview
# --------------------------------------------------------------------------
with tab_overview:
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric(t("Products (filtered)", "منتجات (بعد التصفية)"), f"{len(fdf):,}")
    c2.metric(t("Avg Energy (kcal)", "متوسط الطاقة"), f"{fdf['energy'].mean():,.0f}")
    c3.metric(t("Avg Sugar (g)", "متوسط السكر"), f"{fdf['sugar'].mean():,.1f}")
    c4.metric(t("% NOVA 4", "٪ NOVA 4"), f"{(fdf['nova'] == 4).mean() * 100:,.0f}%")
    c5.metric(t("Most common grade", "الأكثر شيوعًا"), fdf["nutriscore"].mode()[0])

    st.subheader(t("Sample rows", "عيّنة من البيانات"))
    st.dataframe(fdf.head(20), use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader(t("Column types", "أنواع الأعمدة"))
        st.dataframe(fdf.dtypes.astype(str).rename("dtype"), use_container_width=True)
    with col_b:
        st.subheader(t("Summary statistics", "إحصائيات وصفية"))
        st.dataframe(fdf[NUMERIC_COLS].describe().T.round(2), use_container_width=True)

# --------------------------------------------------------------------------
# TAB: Data Cleaning (uses the raw file)
# --------------------------------------------------------------------------
with tab_clean:
    if raw_df is None:
        st.info(t(
            "Upload foods_health_scores_allergens.csv in the sidebar to see the before/after cleaning comparison.",
            "ارفع ملف foods_health_scores_allergens.csv من الشريط الجانبي لعرض المقارنة قبل/بعد التنظيف.",
        ))
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric(t("Raw rows", "صفوف قبل التنظيف"), f"{raw_df.shape[0]:,}")
        c2.metric(t("Cleaned rows", "صفوف بعد التنظيف"), f"{df.shape[0]:,}")
        c3.metric(t("Duplicates removed", "صفوف مكررة محذوفة"), f"{raw_df.duplicated().sum():,}")

        st.subheader(t("Missing values in raw data (%)", "القيم المفقودة في البيانات الخام (٪)"))
        miss = (raw_df.isnull().sum() * 100 / raw_df.shape[0]).sort_values(ascending=False)
        miss = miss[miss > 0]
        fig, ax = plt.subplots(figsize=(9, 5))
        miss.plot(kind="barh", ax=ax, color=ACCENT)
        ax.set_xlabel("% missing")
        ax.invert_yaxis()
        st.pyplot(fig)
        plt.close(fig)

        insight(
            "Columns with more than 30% missing data (`allergens`, `fiber_100g`) were dropped. "
            "Remaining categorical columns were filled with the mode, numeric columns with the "
            "median (robust to outliers), and `ingredients` with \"Unknown\" since ingredient "
            "lists are unique per product.",
            "تم حذف الأعمدة التي تحتوي على أكثر من 30٪ قيم مفقودة (`allergens` و`fiber_100g`). "
            "أما بقية الأعمدة الفئوية فتم تعويضها بالمنوال (Mode)، والأعمدة الرقمية بالوسيط "
            "(Median) لأنه أقل تأثرًا بالقيم المتطرفة، وعمود `ingredients` تم تعويضه بـ\"Unknown\" "
            "لأن قوائم المكونات فريدة لكل منتج.",
        )

# --------------------------------------------------------------------------
# TAB: Univariate
# --------------------------------------------------------------------------
with tab_uni:
    st.subheader(t("Numeric distributions", "توزيع القيم الرقمية"))
    default_num = ["energy", "fat", "carbohydrates", "protein", "sugar"]
    chosen_num = st.multiselect(
        t("Columns to plot", "الأعمدة المراد عرضها"), NUMERIC_COLS, default=default_num, key="uni_num_cols"
    )
    if chosen_num:
        colors = sns.color_palette("husl", len(chosen_num))
        fig, axes = plt.subplots(1, len(chosen_num), figsize=(5 * len(chosen_num), 4))
        axes = [axes] if len(chosen_num) == 1 else axes
        for i, col in enumerate(chosen_num):
            sns.histplot(fdf[col], bins=30, kde=True, color=colors[i], ax=axes[i])
            axes[i].set_title(f"Distribution of {col}")
            if zoom_outliers:
                axes[i].set_xlim(0, fdf[col].quantile(0.99))
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

        insight(
            "Most numeric variables (energy, fat, carbohydrates, sugar) are positively skewed — "
            "concentrated at low values with a long right tail. Protein is mostly below 30g/100g. "
            "The long tails point to a number of extreme values worth checking as potential outliers.",
            "معظم المتغيرات الرقمية (الطاقة، الدهون، الكربوهيدرات، السكر) تميل بشكل موجب — "
            "تتركز عند قيم منخفضة مع ذيل طويل نحو اليمين. يقل البروتين لدى معظم المنتجات عن "
            "30 جرامًا لكل 100 جرام. تشير الذيول الطويلة إلى وجود قيم متطرفة تستحق الفحص.",
        )

        st.subheader(t("Boxplots (outlier check)", "صناديق الانتشار (فحص القيم المتطرفة)"))
        fig, axes = plt.subplots(1, len(chosen_num), figsize=(5 * len(chosen_num), 4))
        axes = [axes] if len(chosen_num) == 1 else axes
        for i, col in enumerate(chosen_num):
            sns.boxplot(x=fdf[col], color=colors[i], ax=axes[i])
            axes[i].set_title(f"Boxplot of {col}")
            if zoom_outliers:
                axes[i].set_xlim(0, fdf[col].quantile(0.99))
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

        insight(
            "All numerical variables contain outliers. Some may be genuinely high-nutrient "
            "products, but several values exceed realistic limits for a per-100g measurement, "
            "suggesting possible data entry errors.",
            "تحتوي جميع المتغيرات الرقمية على قيم متطرفة. قد يعكس بعضها منتجات ذات قيمة غذائية "
            "مرتفعة فعليًا، إلا أن بعض القيم تتجاوز الحدود الواقعية للقياس لكل 100 جرام، مما "
            "يشير إلى احتمال وجود أخطاء في إدخال البيانات.",
        )
    else:
        st.info(t("Select at least one column above.", "اختر عمودًا واحدًا على الأقل بالأعلى."))

    st.subheader(t("Categorical counts", "توزيع الفئات"))
    cat_col1, cat_col2, cat_col3 = st.columns(3)
    for col, container, order in [
        ("nutriscore", cat_col1, NUTRISCORE_ORDER),
        ("nova", cat_col2, NOVA_ORDER),
        ("ecoscore", cat_col3, ECOSCORE_ORDER),
    ]:
        with container:
            order_present = ordered_present(order, fdf[col])
            fig, ax = plt.subplots(figsize=(4.5, 4))
            sns.countplot(x=col, data=fdf, order=order_present, ax=ax, color=ACCENT)
            ax.set_title(col)
            ax.tick_params(axis="x", rotation=30)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

    insight(
        "Most products fall into Nutri-Score C, followed by E and D — average-to-low nutritional "
        "quality overall. NOVA Group 4 (ultra-processed) dominates by far. Eco-Score is more "
        "evenly spread, with A and B most common and very few products rated F.",
        "تُصنَّف معظم المنتجات ضمن Nutri-Score C، تليها E ثم D، أي جودة غذائية متوسطة إلى منخفضة "
        "بشكل عام. تهيمن مجموعة NOVA 4 (فائقة المعالجة) بفارق كبير. أما Eco-Score فهو أكثر "
        "توازنًا، حيث تُعد A وB الأكثر شيوعًا مع عدد قليل جدًا من المنتجات المصنّفة F.",
    )

# --------------------------------------------------------------------------
# TAB: Bivariate & Multivariate
# --------------------------------------------------------------------------
with tab_bi:
    st.subheader(t("Correlation heatmap", "خريطة الارتباط الحرارية"))
    corr = fdf[NUMERIC_COLS + ["nova"]].corr()
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", ax=ax)
    st.pyplot(fig)
    plt.close(fig)
    insight(
        "Salt and sodium are almost perfectly correlated (r ≈ 1.00), as expected since sodium is "
        "a component of salt. Energy and fat are also strongly correlated (r ≈ 0.73). Fat and "
        "saturated fat, and carbohydrates and sugar, also show strong positive relationships.",
        "يرتبط الملح والصوديوم ارتباطًا شبه تام (r ≈ 1.00)، وهو متوقع لأن الصوديوم أحد مكونات "
        "الملح. كما ترتبط الطاقة والدهون ارتباطًا قويًا (r ≈ 0.73). وتُظهر الدهون والدهون "
        "المشبعة، والكربوهيدرات والسكر، علاقات طردية قوية أيضًا.",
    )

    st.subheader(t("Scatter plots", "مخططات الانتشار"))
    color_by_grade = st.checkbox(t("Color by Nutri-Score", "تلوين حسب Nutri-Score"), value=False)
    sc1, sc2 = st.columns(2)
    with sc1:
        fig, ax = plt.subplots(figsize=(5.5, 4.5))
        if color_by_grade:
            order_present = ordered_present(NUTRISCORE_ORDER, fdf["nutriscore"])
            sns.scatterplot(data=fdf, x="fat", y="energy", hue="nutriscore", hue_order=order_present,
                             palette=NUTRISCORE_PALETTE, alpha=0.6, ax=ax)
        else:
            sns.scatterplot(data=fdf, x="fat", y="energy", alpha=0.4, color=ACCENT, ax=ax)
        ax.set_title("Energy vs Fat")
        st.pyplot(fig)
        plt.close(fig)
    with sc2:
        fig, ax = plt.subplots(figsize=(5.5, 4.5))
        if color_by_grade:
            order_present = ordered_present(NUTRISCORE_ORDER, fdf["nutriscore"])
            sns.scatterplot(data=fdf, x="carbohydrates", y="sugar", hue="nutriscore", hue_order=order_present,
                             palette=NUTRISCORE_PALETTE, alpha=0.6, ax=ax)
        else:
            sns.scatterplot(data=fdf, x="carbohydrates", y="sugar", alpha=0.4, color=ACCENT, ax=ax)
        ax.set_title("Carbohydrates vs Sugar")
        st.pyplot(fig)
        plt.close(fig)

    insight(
        "There is a positive relationship between fat and energy — higher-fat products generally "
        "contain more calories. Sugar also increases with carbohydrate content, though an extreme "
        "outlier is visible.",
        "هناك علاقة طردية بين الدهون والطاقة — تحتوي المنتجات الأعلى في الدهون عمومًا على سعرات "
        "حرارية أكبر. كما يرتفع السكر مع الكربوهيدرات، مع وجود قيمة متطرفة واضحة.",
    )

    st.subheader(t("Average nutrient by Nutri-Score", "متوسط العنصر الغذائي حسب Nutri-Score"))
    metric = st.selectbox(
        t("Metric", "المقياس"),
        ["energy", "sugar", "fat", "salt", "sodium", "protein", "carbohydrates", "saturated_fat"],
        key="metric_by_grade",
    )
    order_present = ordered_present(NUTRISCORE_ORDER, fdf["nutriscore"])
    grp = fdf.groupby("nutriscore", observed=True)[metric].mean().reindex(order_present)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(grp.index, grp.values, color=[NUTRISCORE_PALETTE.get(k, ACCENT) for k in grp.index])
    ax.set_ylabel(f"Average {metric}")
    ax.set_xlabel("nutriscore")
    plt.xticks(rotation=30)
    st.pyplot(fig)
    plt.close(fig)

    metric_insights = {
        "energy": (
            "As the grade worsens (toward E), energy content increases, showing that Nutriscore "
            "effectively distinguishes between high and low-calorie products.",
            "كلما ساءت الفئة (E) زادت الطاقة، أي أن Nutriscore يميز بشكل فعّال بين المنتجات "
            "عالية ومنخفضة السعرات.",
        ),
        "sugar": (
            "Sugar is the most distinguishing factor between grades, with Grade E containing "
            "several times more sugar than Grade A.",
            "السكر هو أكثر عنصر يميز بين الفئات، حيث فئة E تحتوي سكر أعلى بأضعاف مقارنة بـ A.",
        ),
        "fat": (
            "Fat content rises progressively as the grade worsens, confirming that Nutriscore "
            "increasingly penalizes fat-dense products.",
            "الدهون ترتفع تدريجيًا مع تدهور الفئة، مؤكدة أن Nutriscore يعاقب المنتجات الدهنية "
            "بشكل تصاعدي.",
        ),
        "salt": (
            "The categorical grade does not explain salt levels well, since the highest value "
            "appears in NOT-APPLICABLE rather than in the worst grade (E).",
            "الفئة التصنيفية لا تفسّر مستوى الملح بشكل جيد، لأن أعلى قيمة ظهرت في NOT-APPLICABLE "
            "وليس في أسوأ فئة E.",
        ),
        "sodium": (
            "The same pattern holds — the grade fails to explain sodium levels, as NOT-APPLICABLE "
            "exceeds all scored categories in an inconsistent way.",
            "نفس النمط - الفئة غير قادرة على تفسير الصوديوم، حيث NOT-APPLICABLE تفوق كل الفئات "
            "المصنّفة بشكل غير منطقي.",
        ),
    }
    if metric in metric_insights:
        insight(*metric_insights[metric])
    else:
        insight(
            f"Average {metric} shown across Nutri-Score grades for the current filter selection.",
            f"متوسط {metric} موضّح عبر درجات Nutri-Score ضمن عوامل التصفية الحالية.",
        )

    st.subheader(t("Top brands by average energy", "أعلى العلامات التجارية حسب متوسط الطاقة"))
    n_brands = st.slider(t("Number of brands", "عدد العلامات التجارية"), 5, 20, 10)
    top_brands = fdf["brands"].value_counts().head(n_brands).index
    brand_energy = (
        fdf[fdf["brands"].isin(top_brands)].groupby("brands", observed=True)["energy"].mean().sort_values(ascending=False)
    )
    fig, ax = plt.subplots(figsize=(9, 4.5))
    brand_energy.plot(kind="bar", ax=ax, color=ACCENT)
    ax.set_ylabel("Average Energy (kcal)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    if len(brand_energy):
        top_name, top_val = brand_energy.index[0], brand_energy.iloc[0]
        st.caption(t(
            f"🔎 Under current filters, **{top_name}** has the highest average energy among the top {n_brands} brands, at {top_val:,.0f} kcal/100g.",
            f"🔎 ضمن عوامل التصفية الحالية، تمتلك **{top_name}** أعلى متوسط طاقة بين أكبر {n_brands} علامة تجارية، بمقدار {top_val:,.0f} سعرة/100غ.",
        ))

    st.subheader(t("Nutri-Score × NOVA Group", "Nutri-Score × مجموعة NOVA"))
    order_present = ordered_present(NUTRISCORE_ORDER, fdf["nutriscore"])
    ct = pd.crosstab(fdf["nutriscore"], fdf["nova"]).reindex(order_present)
    fig, ax = plt.subplots(figsize=(9, 5))
    ct.plot(kind="bar", stacked=True, ax=ax, colormap="viridis")
    ax.set_ylabel("Count")
    plt.xticks(rotation=30)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    insight(
        "There is a clear positive relationship between worsening Nutriscore and increasing "
        "proportion of NOVA 4 (ultra-processed foods). Grade A is dominated by NOVA 1 "
        "(unprocessed) products, while Grade E is overwhelmingly composed of NOVA 4 products.",
        "هناك علاقة طردية واضحة بين سوء Nutriscore وارتفاع نسبة NOVA 4 (الأطعمة فائقة "
        "المعالجة). في فئة A تشكل NOVA 1 (غير معالج) الغالبية، بينما في فئة E تهيمن NOVA 4 "
        "على معظم المنتجات تقريبًا.",
    )

# --------------------------------------------------------------------------
# TAB: Allergens
# --------------------------------------------------------------------------
with tab_allergen:
    st.subheader(t("Allergen prevalence", "انتشار مسببات الحساسية"))
    prev = (fdf[ALLERGEN_COLS].mean() * 100).sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    prev.plot(kind="bar", ax=ax, color=ACCENT)
    ax.set_ylabel("% of products")
    plt.xticks(rotation=0)
    st.pyplot(fig)
    plt.close(fig)
    top_allergen = prev.index[0]
    insight(
        f"Under current filters, **{top_allergen}** is the most common allergen, present in "
        f"{prev.iloc[0]:.1f}% of products, followed by {prev.index[1]} ({prev.iloc[1]:.1f}%). "
        f"Fish is consistently the rarest.",
        f"ضمن عوامل التصفية الحالية، **{top_allergen}** هو الأكثر شيوعًا بين مسببات الحساسية، "
        f"ويظهر في {prev.iloc[0]:.1f}٪ من المنتجات، يليه {prev.index[1]} ({prev.iloc[1]:.1f}٪). "
        f"وتُعد الأسماك الأقل شيوعًا بشكل ثابت.",
    )
    st.dataframe(prev.round(1).rename("% of products"), use_container_width=True)

# --------------------------------------------------------------------------
# TAB: Insights Summary
# --------------------------------------------------------------------------
with tab_insights:
    st.subheader(t("Patterns discovered", "الأنماط المكتشفة"))
    st.write(t(
        "Products with better Nutri-Score grades (A, B) generally have lower calories, sugar, "
        "and fat, while poorer grades (D, E) show higher average values for these nutrients. "
        "Most products fall into NOVA Group 4, reflecting a high share of ultra-processed foods.",
        "تحتوي المنتجات ذات درجات Nutri-Score الأفضل (A، B) عمومًا على سعرات حرارية وسكر ودهون "
        "أقل، بينما تُظهر الدرجات الأسوأ (D، E) متوسطات أعلى لهذه العناصر. تنتمي معظم المنتجات "
        "إلى مجموعة NOVA 4، مما يعكس نسبة عالية من الأطعمة فائقة المعالجة.",
    ))

    st.subheader(t("Interesting relationships", "علاقات لافتة"))
    st.write(t(
        "Energy correlates strongly with fat. Sugar correlates with carbohydrates, and salt with "
        "sodium (near-perfect). Products with lower Nutri-Score grades are more likely to fall "
        "into NOVA Group 4, suggesting less healthy foods tend to be more heavily processed.",
        "ترتبط الطاقة ارتباطًا قويًا بالدهون. يرتبط السكر بالكربوهيدرات، ويرتبط الملح بالصوديوم "
        "ارتباطًا شبه تام. كما أن المنتجات ذات درجات Nutri-Score الأسوأ أكثر ميلًا للانتماء إلى "
        "مجموعة NOVA 4، مما يشير إلى أن الأطعمة الأقل صحية غالبًا ما تكون أكثر معالجة صناعيًا.",
    ))

    st.subheader(t("Outliers", "القيم المتطرفة"))
    st.write(t(
        "Several extreme values appear across energy, carbohydrates, fat, sugar, and sodium. "
        "These were retained in the dataset but flagged as potential data-quality issues worth "
        "further investigation.",
        "ظهرت عدة قيم متطرفة عبر الطاقة والكربوهيدرات والدهون والسكر والصوديوم. تم الإبقاء عليها "
        "ضمن البيانات، لكن تم تحديدها كمشكلة محتملة في جودة البيانات تستحق مزيدًا من الفحص.",
    ))

    st.subheader(t("Key takeaways", "أهم النتائج"))
    st.markdown(t(
        "- Better Nutri-Score grades are generally associated with lower calories, sugar, and fat.\n"
        "- Sugar and fat appear to have a stronger influence on Nutri-Score than salt and sodium.\n"
        "- Nutri-Score and NOVA Group are strongly associated — nutritionally poorer products are "
        "often more processed.\n"
        "- Strong positive correlations exist between energy–fat, fat–saturated fat, "
        "carbohydrates–sugar, and salt–sodium.",
        "- ترتبط درجات Nutri-Score الأفضل عمومًا بسعرات حرارية وسكر ودهون أقل.\n"
        "- يبدو أن للسكر والدهون تأثيرًا أقوى على Nutri-Score مقارنة بالملح والصوديوم.\n"
        "- هناك ارتباط قوي بين Nutri-Score ومجموعة NOVA — إذ غالبًا ما تكون المنتجات الأقل جودة "
        "غذائية أكثر معالجة.\n"
        "- توجد علاقات ارتباط طردية قوية بين: الطاقة والدهون، الدهون والدهون المشبعة، "
        "الكربوهيدرات والسكر، والملح والصوديوم.",
    ))
