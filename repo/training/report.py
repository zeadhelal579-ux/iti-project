"""Build the charts and the printable Phase 4 results report."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

LAKH = 100_000
INK = "#163345"
BLUE = "#256985"
ORANGE = "#AC451E"
GRID = "#DBE5EC"
STAGE_NAMES = ("Baseline", "Bedrooms", "Area type", "Missingness", "City × area", "Building")
MODEL_NAMES = {
    "random_forest": "Random Forest",
    "hist_gradient_boosting": "Histogram Gradient Boosting",
    "ridge": "Ridge",
}


def save_chart(path, xlabel, ylabel, plot):
    fig, ax = plt.subplots(figsize=(8, 3.5), layout="constrained")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set(xlabel=xlabel, ylabel=ylabel)
    ax.grid(axis="y", color=GRID)
    plot(ax)
    fig.savefig(path, dpi=180, facecolor="white")
    plt.close(fig)


def write_report(metrics, cv, actual, predicted, output):
    figures = output / "figures"
    figures.mkdir(exist_ok=True)
    holdout = metrics["holdout"]
    cv_ranking = cv["ranking"]
    selected = metrics["selected"]
    model_scores = [
        next(row for row in cv_ranking if row["model"] == model)["mae_inr"] / LAKH
        for model in MODEL_NAMES
    ]
    stages = [row for row in cv_ranking if row["model"] == selected["model"] and row["target_scale"] == selected["target_scale"]]
    by_stage = {row["features"]: row["mae_inr"] / LAKH for row in stages}
    stage_keys = ("baseline", "bedrooms", "area_type", "missingness", "city_area", "building")
    stage_scores = [by_stage[key] for key in stage_keys]
    stage_name = STAGE_NAMES[stage_keys.index(selected["features"])]
    model_name = MODEL_NAMES[selected["model"]]
    target_scale = selected["target_scale"]

    def bars(ax, labels, values, ceiling):
        shapes = ax.bar(labels, values, color=[ORANGE if value == max(values) else BLUE for value in values], width=0.63)
        ax.bar_label(shapes, fmt="%.2f", padding=4)
        ax.set_ylim(0, ceiling)

    def scatter(ax):
        actual_lakh = actual / LAKH
        pred_lakh = predicted / LAKH
        lo = min(actual_lakh.min(), pred_lakh.min())
        hi = max(actual_lakh.max(), pred_lakh.max())
        ax.scatter(actual_lakh, pred_lakh, s=7, c=BLUE, alpha=0.23, linewidths=0, label="Holdout listing")
        ax.plot([lo, hi], [lo, hi], "--", color=ORANGE, linewidth=1, label="Exact prediction")
        ax.set(xscale="log", yscale="log", xlim=(lo * 0.85, hi * 1.15), ylim=(lo * 0.85, hi * 1.15))
        ax.legend(frameon=False, loc="upper left")

    def features(ax):
        ax.plot(STAGE_NAMES, stage_scores, marker="o", color=BLUE, linewidth=2)
        for index, value in enumerate(stage_scores):
            ax.annotate(f"{value:.2f}", (index, value), xytext=(0, 9), textcoords="offset points", ha="center")
        ax.set_ylim(min(stage_scores) - .35, max(stage_scores) + .55)

    bands = metrics["price_bands"]
    errors = [band["mae_inr"] / LAKH for band in bands]
    save_chart(figures / "cv-model-comparison.png", "Best configuration per model family", "CV MAE (INR lakh)",
               lambda ax: bars(ax, list(MODEL_NAMES.values()), model_scores, max(model_scores) * 1.18))
    save_chart(figures / "cv-feature-additions.png", "Cumulative feature set", "CV MAE (INR lakh)", features)
    save_chart(figures / "holdout-actual-vs-predicted.png", "Actual asking price (INR lakh, log scale)",
               "Predicted asking price (INR lakh, log scale)", scatter)
    save_chart(figures / "holdout-error-by-price.png", "Actual-price quintile, lowest to highest",
               "Holdout MAE (INR lakh)", lambda ax: bars(ax, [band["band"] for band in bands], errors, max(errors) * 1.17))

    fonts = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    pdfmetrics.registerFont(TTFont("ReportSans", str(fonts / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("ReportSansBold", str(fonts / "DejaVuSans-Bold.ttf")))
    pdf = Canvas(str(output / "house-price-results.pdf"), pagesize=A4, invariant=1)
    pdf.setTitle("House Price Prediction - Results")
    pdf.setAuthor("ITI Graduation Project")
    width, height = A4
    left = 44
    usable = width - 2 * left

    def page(number, title, subtitle):
        pdf.setFillColor(HexColor(INK))
        pdf.rect(0, height - 148, width, 148, fill=1, stroke=0)
        pdf.setFillColor(white)
        pdf.setFont("ReportSansBold", 10)
        pdf.drawString(left, height - 39, "HOUSE PRICE PREDICTION  /  ITI GRADUATION PROJECT")
        pdf.setFont("ReportSansBold", 27)
        pdf.drawString(left, height - 83, title)
        pdf.setFont("ReportSans", 11)
        pdf.drawString(left, height - 111, subtitle)
        pdf.setStrokeColor(HexColor(GRID))
        pdf.line(left, 50, width - left, 50)
        pdf.setFillColor(HexColor(INK))
        pdf.setFont("ReportSans", 9)
        pdf.drawString(left, 33, "INDIA PROPERTY LISTINGS  /  MODEL EVALUATION")
        pdf.drawRightString(width - left, 33, f"{number} / 3")

    def lines(y, *rows):
        pdf.setFillColor(HexColor(INK))
        pdf.setFont("ReportSans", 10)
        for row in rows:
            for line in simpleSplit(row, "ReportSans", 10, usable):
                pdf.drawString(left, y, line)
                y -= 17

    def chart(y, filename):
        pdf.drawImage(str(figures / filename), left, y, width=usable, height=usable * 3.5 / 8)

    page(1, "Final holdout results", f"{metrics['rows']['rows_test']:,} listings reserved before model selection")
    cards = [
        ("MEAN ABSOLUTE ERROR", f"{holdout['mae_inr'] / LAKH:.2f} lakh"),
        ("MEDIAN ABS. ERROR", f"{holdout['median_absolute_error_inr'] / LAKH:.2f} lakh"),
        ("R-SQUARED", f"{holdout['r2']:.3f}"),
    ]
    for index, (label, value) in enumerate(cards):
        card_width = (usable - 24) / 3
        x = left + index * (card_width + 12)
        pdf.setFillColor(HexColor("#EDF4F7"))
        pdf.roundRect(x, 597, card_width, 70, 5, fill=1, stroke=0)
        pdf.setFillColor(HexColor(INK))
        pdf.setFont("ReportSansBold", 8)
        pdf.drawString(x + 11, 642, label)
        pdf.setFont("ReportSansBold", 19)
        pdf.drawString(x + 11, 615, value)
    lines(563,
          f"Selected pipeline: {model_name}, {stage_name} feature set, {target_scale} target.",
          f"Holdout RMSE: {holdout['rmse_inr'] / LAKH:.2f} lakh INR. One lakh equals 100,000 INR.",
          "Listings represent asking prices. The diagonal marks exact predictions.")
    chart(262, "holdout-actual-vs-predicted.png")
    lines(222, f"{metrics['rows']['rows_raw']:,} raw rows yielded {metrics['rows']['rows_after_exact_deduplication']:,} exact-unique rows.",
          f"After cleaning, {metrics['rows']['rows_train']:,} rows trained the model and {metrics['rows']['rows_test']:,} were held out.",
          "Exact copies were removed and likely copies were kept in one partition.")
    pdf.showPage()

    page(2, "Model and feature selection", "36 configurations scored on five group-separated validation folds")
    lines(666, "Models were ranked by pooled validation MAE in INR. Lower error is better.")
    chart(427, "cv-model-comparison.png")
    lines(405, f"The feature comparison below keeps {model_name} and {target_scale} fixed.")
    chart(167, "cv-feature-additions.png")
    lines(133, f"CV MAE was {stage_scores[0]:.2f} lakh INR with the baseline and {stage_scores[-1]:.2f} with all features.",
          "These validation scores were used for selection. Final holdout scores are on page 1.")
    pdf.showPage()

    page(3, "Where the model misses", "Holdout error by five bands of actual asking prices")
    chart(427, "holdout-error-by-price.png")
    pdf.setFillColor(HexColor(INK))
    pdf.setFont("ReportSansBold", 10)
    for x, label in zip((left, left + 85, left + 259, left + 390), ("Band", "Upper price (lakh INR)", "Listings", "MAE (lakh INR)")):
        pdf.drawString(x, 396, label)
    for index, band in enumerate(bands):
        y = 375 - index * 23
        pdf.setStrokeColor(HexColor(GRID))
        pdf.line(left, y + 14, width - left, y + 14)
        pdf.setFont("ReportSans", 10)
        for x, label in zip((left, left + 85, left + 259, left + 390), (
            band["band"], f"{band['upper_inr'] / LAKH:,.2f}", f"{band['rows']:,}", f"{errors[index]:.2f}",
        )):
            pdf.drawString(x, y, label)
    lines(239, "The highest-price band has the largest error. Check luxury estimates individually.",
          "The dataset has no sale dates or verified closing prices. This is a listing-price estimate.")
    pdf.save()
