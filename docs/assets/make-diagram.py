#!/usr/bin/env python3
"""Draws architecture-light.svg and architecture-dark.svg.

One drawing and two palettes, because GitHub shows the README in both themes.
The logos are from Simple Icons (CC0).
"""
import re
from pathlib import Path

HERE = Path(__file__).parent
THEMES = {
    "light": dict(bg="#ffffff", ink="#1f2328", soft="#59636e", card="#ffffff", line="#d1d9e0", zone="#f6f8fa",
                  req="#1a7f37", scale="#7b42bc", batch="#bc4c00", k8s="#326ce5", k8szone="#eef4ff", argo="#d1481f"),
    "dark": dict(bg="#0d1117", ink="#f0f6fc", soft="#9198a1", card="#151b23", line="#3d444d", zone="#10151c",
                 req="#4ac26b", scale="#b48aef", batch="#f0a35e", k8s="#79a7ff", k8szone="#111a2b", argo="#ff8a65"),
}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"


def draw(c):
    out = []

    def text(x, y, words, size=13, color="ink", weight=400, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{c[color]}" '
                   f'text-anchor="{anchor}">{words}</text>')

    def rect(x, y, w, h, fill="card", stroke="line", dash="", radius=10, width=1.2):
        dashes = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{c[fill]}" '
                   f'stroke="{c[stroke]}" stroke-width="{width}"{dashes}/>')

    def icon(name, x, y, size, color):
        path = re.search(r'<path d="([^"]+)"', (HERE / "icons" / f"{name}.svg").read_text()).group(1)
        out.append(f'<path transform="translate({x} {y}) scale({size / 24})" fill="{c[color]}" d="{path}"/>')

    def card(x, y, w, h, title, detail, logo=None, color="ink"):
        rect(x, y, w, h)
        left = x + 14
        if logo:
            icon(logo, x + 14, y + h / 2 - 11, 22, color)
            left = x + 48
        lines = detail if isinstance(detail, list) else [detail]
        top = y + h / 2 - 8 * len(lines) + 4
        text(left, top, title, 14, weight=600)
        for i, line in enumerate(lines):
            text(left, top + 18 + 16 * i, line, 12, "soft")

    def arrow(points, color, label=None, at=None, anchor="middle", dash=""):
        path = "M" + " L".join(f"{x} {y}" for x, y in points)
        dashes = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<path d="{path}" fill="none" stroke="{c[color]}" stroke-width="2"{dashes} '
                   f'marker-end="url(#{color})"/>')
        if label:
            text(*at, label, 12, color, 600, anchor)

    card(24, 128, 130, 72, "Client", ["OpenAI format"])

    rect(196, 24, 980, 484, "k8szone", "k8s", "", 12, 1.6)
    icon("kubernetes", 212, 36, 22, "k8s")
    text(244, 53, "Kubernetes", 14, "k8s", 700)

    # The path of a request
    card(216, 128, 172, 72, "llm-gateway", ["who are you, and", "how much may you use"])
    card(456, 128, 190, 72, "Inference gateway", ["Gateway API,", "routes by model"])
    card(456, 264, 190, 72, "Endpoint picker", ["best replica, or wait", "until there is one"])
    arrow([(154, 164), (208, 164)], "req")
    arrow([(388, 164), (448, 164)], "req")
    arrow([(646, 164), (770, 164)], "req", "request", (708, 152))
    arrow([(520, 200), (520, 256)], "req", "which one?", (510, 233), "end")
    arrow([(582, 264), (582, 208)], "req")

    # Model servers
    rect(780, 76, 376, 176, "zone", "line")
    text(796, 100, "Model server", 14, weight=600)
    text(1140, 100, "0 to 3 replicas", 12, "scale", 600, "end")
    for i in range(3):
        x = 796 + i * 118
        dash = "" if i == 0 else "4 4"
        rect(x, 114, 108, 122, "card", "line", dash)
        text(x + 54, 146, f"replica {i + 1}", 13, weight=600, anchor="middle")
        rect(x + 14, 178, 80, 42, "k8szone", "k8s", dash, 6)
        text(x + 54, 196, "1 GPU", 12, "k8s", 700, "middle")
        text(x + 54, 211, "by claim", 11, "soft", anchor="middle")

    # Scaling
    card(780, 288, 176, 72, "KEDA", ["scales on waiting", "requests, down to zero"])
    arrow([(646, 316), (772, 316)], "scale", "queue length", (709, 304), dash="5 4")
    arrow([(868, 288), (868, 260)], "scale")

    # Batch
    card(24, 404, 130, 72, "Batch job", ["needs N GPUs"])
    card(456, 404, 190, 72, "Kueue", ["the whole job fits,", "or none of it starts"])
    card(980, 404, 176, 72, "GPU quota", ["shared, never", "handed out by halves"])
    arrow([(154, 440), (448, 440)], "batch")
    arrow([(646, 440), (972, 440)], "batch", "admit or keep waiting", (809, 428))

    icon("argo", 24, 534, 24, "argo")
    text(58, 551, "Argo CD installs all of it from this repository", 13, "soft")
    icon("prometheus", 456, 534, 24, "batch")
    text(490, 551, "Prometheus collects the metrics of the model, the picker and the gateway", 13, "soft")

    markers = "".join(
        f'<marker id="{k}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
        f'<path d="M0 0L10 5L0 10z" fill="{c[k]}"/></marker>' for k in ("req", "scale", "batch"))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 584" font-family="{FONT}">'
            f'<defs>{markers}</defs><rect width="1200" height="584" fill="{c["bg"]}"/>' + "".join(out) + "</svg>\n")


for theme, colors in THEMES.items():
    (HERE / f"architecture-{theme}.svg").write_text(draw(colors))
