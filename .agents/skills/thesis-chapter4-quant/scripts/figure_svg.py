# -*- coding: utf-8 -*-
"""
تولید شکل‌های فصل چهارم به سه صورت هم‌زمان:

  1. SVG با متن واقعی و قابل ویرایش (svg.fonttype = 'none'). متن به path تبدیل
     نمی‌شود، پس در ایلاستریتور و اینکسکیپ قابل ویرایش می‌ماند.
  2. نسخهٔ .embed.svg با حروف برداری برای جاسازی در Word و PowerPoint؛ در هر بزرگ‌نمایی و در
     PDF تیز می‌ماند و به نصب بودن فونت روی رایانهٔ مقصد وابسته نیست.
  3. PNG با ۶۰۰ نقطه در اینچ، برای نسخه‌های قدیمی Word که SVG را نشان نمی‌دهند.

عرض پیش‌فرض شکل ۱۵ سانتی‌متر، یعنی اندازهٔ واقعی در صفحه است تا شکل در Word بزرگ یا کوچک نشود.

نکته فارسی: در SVG متن خام و بدون شکل‌دهی نوشته می‌شود، چون شکل‌دهی و راست‌به‌چپ‌سازی کار
نمایشگر SVG است و اگر از پیش شکل‌دهی شود، متن دیگر قابل ویرایش نخواهد بود. در دو نسخهٔ دیگر
matplotlib از نسخهٔ 3.11 خودش حروف را به هم می‌چسباند؛ در نسخه‌های قدیمی‌تر arabic_reshaper و
python-bidi لازم است.

اجرا:
    python3 figure_svg.py --spec figures.json --out outputs/figures/

ساختار figures.json:
[
  {"id": "4-1", "kind": "bar", "title": "توزیع فراوانی سطح تحصیلات",
   "xlabel": "سطح تحصیلات", "ylabel": "فراوانی",
   "categories": ["کارشناسی", "کارشناسی ارشد", "دکتری"], "values": [84, 96, 30]},
  {"id": "4-2", "kind": "line", "title": "Dynamic conditional correlation",
   "lang": "en", "xlabel": "Time", "ylabel": "DCC",
   "x": [...], "series": {"BTC-TEDPIX": [...]}}
]

kind های پشتیبانی‌شده: bar, hbar, line, scatter, pie, box, hist, heatmap
lang: "fa" (پیش‌فرض، فونت B Nazanin) یا "en" (Times New Roman)
"""
import argparse
import json
import os

import logging
import warnings

import matplotlib
matplotlib.use("Agg")
# فونت‌های فارسی روی این ماشین نصب نیستند؛ هشدار findfont بی‌ربط است و خروجی را شلوغ می‌کند
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
warnings.filterwarnings("ignore", module="matplotlib")
import matplotlib.pyplot as plt
import numpy as np

from figure_hq import flatten

# متن در SVG به path تبدیل نشود
plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["axes.unicode_minus"] = False

# نسخهٔ 3.11 به بعد خودش فارسی را شکل می‌دهد؛ شکل‌دهی دوباره متن را وارونه می‌کند
_NATIVE = tuple(int(x) for x in matplotlib.__version__.split(".")[:2]) >= (3, 11)
try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    _SHAPE = True
except Exception:  # کتابخانه نصب نیست؛ PNG فارسی ممکن است ناپیوسته دیده شود
    _SHAPE = False

FA_FONT = ["B Nazanin", "B Mitra", "B Lotus", "Tahoma", "DejaVu Sans"]
EN_FONT = ["Times New Roman", "DejaVu Serif"]
PALETTE = ["#2F5597", "#C00000", "#548235", "#BF8F00", "#7030A0", "#00707C"]


def shape(text, for_png):
    """برای PNG شکل‌دهی می‌کند؛ برای SVG متن را دست‌نخورده برمی‌گرداند."""
    if not for_png or _NATIVE or not _SHAPE or not isinstance(text, str):
        return text
    return get_display(arabic_reshaper.reshape(text))


def _draw(spec, for_png):
    lang = spec.get("lang", "fa")
    family = FA_FONT if lang == "fa" else EN_FONT
    plt.rcParams["font.family"] = family
    S = lambda t: shape(t, for_png and lang == "fa")

    kind = spec["kind"]
    fig, ax = plt.subplots(figsize=tuple(spec.get("figsize", (5.9, 3.6))), dpi=150)

    if kind in ("bar", "hbar"):
        cats = [S(c) for c in spec["categories"]]
        vals = spec["values"]
        if kind == "bar":
            ax.bar(cats, vals, color=PALETTE[0], edgecolor="black", linewidth=0.6,
                   width=0.6)
            for i, v in enumerate(vals):
                ax.text(i, v, f"{v}", ha="center", va="bottom", fontsize=9)
        else:
            ax.barh(cats, vals, color=PALETTE[0], edgecolor="black", linewidth=0.6)
            ax.invert_yaxis()
    elif kind == "line":
        for i, (name, y) in enumerate(spec["series"].items()):
            ax.plot(spec.get("x", range(len(y))), y, label=S(name),
                    color=PALETTE[i % len(PALETTE)], linewidth=1.4)
        if len(spec["series"]) > 1:
            ax.legend(frameon=False)
    elif kind == "scatter":
        ax.scatter(spec["x"], spec["y"], s=22, color=PALETTE[0], alpha=0.75,
                   edgecolor="none")
        if spec.get("fit"):
            b = np.polyfit(spec["x"], spec["y"], 1)
            xs = np.linspace(min(spec["x"]), max(spec["x"]), 50)
            ax.plot(xs, np.polyval(b, xs), color=PALETTE[1], linewidth=1.4)
    elif kind == "pie":
        ax.pie(spec["values"], labels=[S(c) for c in spec["categories"]],
               autopct="%1.1f%%", colors=PALETTE, startangle=90,
               wedgeprops={"edgecolor": "white", "linewidth": 1})
        ax.axis("equal")
    elif kind == "box":
        ax.boxplot(spec["groups"], patch_artist=True,
                   boxprops={"facecolor": PALETTE[0], "alpha": 0.6})
        ax.set_xticklabels([S(c) for c in spec["categories"]])
    elif kind == "hist":
        ax.hist(spec["values"], bins=spec.get("bins", 15), color=PALETTE[0],
                edgecolor="black", linewidth=0.5)
    elif kind == "heatmap":
        m = np.array(spec["matrix"])
        im = ax.imshow(m, cmap=spec.get("cmap", "RdBu_r"), aspect="auto")
        labs = [S(c) for c in spec["categories"]]
        ax.set_xticks(range(len(labs))); ax.set_xticklabels(labs, rotation=45, ha="right")
        ax.set_yticks(range(len(labs))); ax.set_yticklabels(labs)
        for i in range(m.shape[0]):
            for j in range(m.shape[1]):
                ax.text(j, i, f"{m[i, j]:.2f}", ha="center", va="center", fontsize=8)
        fig.colorbar(im, ax=ax, shrink=0.85)
    else:
        raise ValueError(f"kind پشتیبانی‌نشده: {kind}")

    if spec.get("title"):
        ax.set_title(S(spec["title"]), fontsize=11, pad=10)
    if spec.get("xlabel"):
        ax.set_xlabel(S(spec["xlabel"]), fontsize=10)
    if spec.get("ylabel"):
        ax.set_ylabel(S(spec["ylabel"]), fontsize=10)

    if kind not in ("pie", "heatmap"):
        ax.grid(axis="y", linestyle=":", alpha=0.45)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    fig.tight_layout()
    return fig


def build(spec, outdir):
    os.makedirs(outdir, exist_ok=True)
    fid = spec["id"]
    # SVG: متن خام و قابل ویرایش
    fig = _draw(spec, for_png=False)
    svg = os.path.join(outdir, f"شکل {fid}.svg")
    fig.savefig(svg, format="svg", bbox_inches="tight")
    plt.close(fig)
    # PNG: متن شکل‌دهی‌شده برای Word
    fig = _draw(spec, for_png=True)
    png = os.path.join(outdir, f"شکل {fid}.png")
    fig.savefig(png, format="png", dpi=600, bbox_inches="tight")
    plt.rcParams["svg.fonttype"] = "path"
    vec = os.path.join(outdir, f"شکل {fid}.embed.svg")
    fig.savefig(vec, format="svg", bbox_inches="tight")
    plt.rcParams["svg.fonttype"] = "none"
    flatten(vec)
    plt.close(fig)
    return svg, png


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", default="outputs/figures")
    a = ap.parse_args()
    specs = json.load(open(a.spec, encoding="utf-8"))
    if not _SHAPE and not _NATIVE:
        print("هشدار: arabic_reshaper/python-bidi نصب نیست؛ متن فارسی در PNG ممکن است "
              "ناپیوسته دیده شود. نصب: pip install --break-system-packages "
              "arabic_reshaper python-bidi")
    for s in specs:
        svg, png = build(s, a.out)
        print(f"شکل {s['id']}: {svg} | {png}")


if __name__ == "__main__":
    main()
