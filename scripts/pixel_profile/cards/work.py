"""budgetSum, client work and how I use coding agents."""
import base64
from pathlib import Path

from .. import config, metrics
from ..svg import ACCENT, BORDER, DIM, EMPTY, HOT, PAD, RAMP, TEXT, W, card, group, square, text, text_width, title

APP_ICON = Path(__file__).resolve().parents[3] / "assets" / "budgetsum-icon.svg"


def budgetsum():
    data = base64.b64encode(APP_ICON.read_bytes()).decode("ascii")
    button = "Get it on the App Store"
    width = text_width(button, 14) + 36
    head = (f'<image x="{PAD}" y="28" width="66" height="66" href="data:image/svg+xml;base64,{data}"/>'
            + text(116, 60, "budgetSum", 26, TEXT, True) + text(116, 84, config.BUDGETSUM_PITCH, 14, DIM)
            + f'<rect x="{W - PAD - width:.1f}" y="40" width="{width:.1f}" height="40" rx="8" fill="{RAMP[3]}" stroke="{RAMP[4]}"/>'
            + text(W - PAD - width / 2, 65, button, 14, TEXT, True, "middle"))
    lists = ""
    for col, (label, items) in enumerate(config.BUDGETSUM):
        x = PAD + col * 424
        lists += text(x, 134, f"# {label}", 13, HOT)
        for i, item in enumerate(items):
            y = 162 + i * 26
            lists += (square(x, y - 10, 11, EMPTY, 2.5) + group(square(x, y - 10, 11, RAMP[4], 2.5), (col * 5 + i) * .16)
                      + text(x + 24, y, item, 14, TEXT))
    label = f"budgetSum. {config.BUDGETSUM_PITCH} " + " ".join(f"{name}: {'; '.join(items)}." for name, items in config.BUDGETSUM)
    return card(292, label, head + f'<path d="M{PAD} 110H{W - PAD}" stroke="{BORDER}"/>' + lists)


def clients():
    col_w, row_h, top = 424, 116, 88
    body = ""
    for i, (name, about, tech) in enumerate(config.CLIENTS):
        x, y = PAD + (i % 2) * col_w, top + (i // 2) * row_h
        body += (square(x, y - 11, 11, EMPTY, 2.5) + group(square(x, y - 11, 11, RAMP[4], 2.5), i * .2) + text(x + 22, y, name, 16, TEXT, True)
                 + "".join(text(x + 22, y + 24 + n * 19, line, 13, DIM) for n, line in enumerate(metrics.wrap(about, 46, 2)))
                 + text(x + 22, y + 65, tech, 12, HOT))
    height = top + (len(config.CLIENTS) + 1) // 2 * row_h - 22
    label = "Client work at List & Sell. " + " ".join(f"{name}: {about} {tech}." for name, about, tech in config.CLIENTS)
    return card(height, label, title("client work", "at List & Sell, private repositories") + body)


def agents():
    top, step = 86, 31
    rows = "".join(
        square(PAD, top + i * step - 11, 12, EMPTY, 2.5) + group(square(PAD, top + i * step - 11, 12, RAMP[5 - i % 3], 2.5), i * .3)
        + text(PAD + 28, top + i * step, key, 14, TEXT, True) + text(160, top + i * step, what, 14, DIM)
        for i, (key, what) in enumerate(config.AGENT_STEPS))
    end = top + len(config.AGENT_STEPS) * step
    done = text(PAD + 28, end, "✓ shipped to real users", 14, ACCENT, True)
    cursor = f'<rect class="p" x="{PAD + 28 + text_width("✓ shipped to real users", 14) + 8:.1f}" y="{end - 13}" width="8" height="16" fill="{ACCENT}"/>'
    label = "How I work with AI coding agents. " + " ".join(f"{key}: {what}." for key, what in config.AGENT_STEPS)
    return card(end + 26, label, title("agents", "how I work with AI coding agents") + rows + done + cursor)
