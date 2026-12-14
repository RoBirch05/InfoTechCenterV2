from datetime import datetime
import random
import tkinter as tk

VERSION = "v1.3"

# Initialize main window
root = tk.Tk()
root.title(f"1999 Toyota 4Runner - Fuel Monitor ({VERSION})")
root.geometry("800x480")
root.resizable(False, False)
root.configure(bg="#0E0F12")

# Color palette (Toyota TRD / instrument cluster inspired)
BG_MAIN = "#0E0F12"
BG_CARD = "#17191F"
BG_CARD_ALT = "#1D2028"
BORDER_SUBTLE = "#2A2E39"
TOYOTA_RED = "#EB0A1E"
TOYOTA_RED_DARK = "#B50717"
TEXT_PRIMARY = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
ACCENT_BLUE = "#38BDF8"
GREEN_OK = "#22C55E"
AMBER_WARN = "#F59E0B"
RED_LOW = "#EF4444"

# Fuel state (numeric values make range, fill-up cost, and gauge math easy)
fuel_data = {
    "percent": 78,
    "tank_gallons": 21.0,  # Typical 3rd-gen 4Runner capacity ~18.5-21 gal
    "avg_mpg": 16.8,
    "stations": [
        {"name": "Chevron", "dist": 1.2, "price": 3.69},
        {"name": "Shell", "dist": 2.4, "price": 3.59},
        {"name": "Costco Fuel", "dist": 4.1, "price": 3.39},
    ],
    "station_idx": 0,
    "last_updated": datetime.now().strftime("%I:%M:%S %p"),
}


def get_fuel_color(pct: int) -> str:
    if pct <= 15:
        return RED_LOW
    if pct <= 30:
        return AMBER_WARN
    return GREEN_OK


def compute_fuel_metrics(data: dict) -> dict:
    pct = max(0, min(100, int(data["percent"])))
    gallons_left = (pct / 100.0) * data["tank_gallons"]
    gallons_needed = max(0.0, data["tank_gallons"] - gallons_left)
    est_range = int(round(gallons_left * data["avg_mpg"]))

    stations = data["stations"]
    idx = data["station_idx"] % len(stations)
    station = stations[idx]
    est_fill_cost = gallons_needed * station["price"]

    return {
        "pct": pct,
        "gallons_left_text": f"{gallons_left:.1f} gal left",
        "range_text": f"{est_range} mi",
        "mpg_text": f"{data['avg_mpg']:.1f} MPG",
        "station_text": f"{station['name']}  •  {station['dist']:.1f} mi",
        "price_text": f"${station['price']:.2f} / gal",
        "fill_cost_text": f"Est. fill: ${est_fill_cost:.2f}",
        "color": get_fuel_color(pct),
        "updated_text": f"Updated {data['last_updated']}",
    }


def update_clock(label):
    if label.winfo_exists():
        now_str = datetime.now().strftime("%I:%M %p   |   %a, %b %d")
        label.config(text=now_str)
        root.after(1000, lambda: update_clock(label))


# Top & bottom accent bars
tk.Frame(root, bg=TOYOTA_RED, height=6).pack(fill="x", side="top")
tk.Frame(root, bg=TOYOTA_RED, height=4).pack(fill="x", side="bottom")

# Main layout container
container = tk.Frame(root, bg=BG_MAIN)
container.pack(fill="both", expand=True, padx=26, pady=12)

# --- Header ---
header_row = tk.Frame(container, bg=BG_MAIN)
header_row.pack(fill="x", pady=(0, 8))

header_left = tk.Frame(header_row, bg=BG_MAIN)
header_left.pack(side="left", anchor="w")

tk.Label(
    header_left,
    text=f"1999 TOYOTA 4RUNNER  •  FUEL {VERSION.upper()}",
    font=("Helvetica", 10, "bold"),
    fg=TOYOTA_RED,
    bg=BG_MAIN,
).pack(anchor="w")

tk.Label(
    header_left,
    text="FUEL & STATION MONITOR",
    font=("Helvetica", 21, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_MAIN,
).pack(anchor="w")

header_right = tk.Frame(header_row, bg=BG_MAIN)
header_right.pack(side="right", anchor="center")

updated_label = tk.Label(
    header_right,
    text="",
    font=("Helvetica", 9),
    fg=TEXT_MUTED,
    bg=BG_MAIN,
)
updated_label.pack(anchor="e", pady=(0, 4))

status_badge = tk.Label(
    header_right,
    text="● LIVE SENSORS",
    font=("Helvetica", 10, "bold"),
    fg=GREEN_OK,
    bg=BG_CARD,
    padx=12,
    pady=4,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
status_badge.pack(anchor="e")

# --- Optional Low-Fuel Alert Banner ---
alert_banner = tk.Frame(
    container,
    bg="#2A1215",
    padx=14,
    pady=6,
    highlightbackground=RED_LOW,
    highlightthickness=1,
)
alert_label = tk.Label(
    alert_banner,
    text="",
    font=("Helvetica", 10, "bold"),
    fg="#FCA5A5",
    bg="#2A1215",
)
alert_label.pack(anchor="w")

# --- Primary Fuel Gauge Card ---
gauge_card = tk.Frame(
    container,
    bg=BG_CARD,
    padx=18,
    pady=12,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
gauge_card.pack(fill="x", pady=(0, 10))

gauge_top = tk.Frame(gauge_card, bg=BG_CARD)
gauge_top.pack(fill="x", pady=(0, 8))

tk.Label(
    gauge_top,
    text="FUEL TANK LEVEL",
    font=("Helvetica", 10, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
).pack(side="left")

gauge_right = tk.Frame(gauge_top, bg=BG_CARD)
gauge_right.pack(side="right")

gallons_label = tk.Label(
    gauge_right,
    text="16.4 gal left",
    font=("Helvetica", 11, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
)
gallons_label.pack(side="left", padx=(0, 12))

fuel_pct_label = tk.Label(
    gauge_right,
    text="78%",
    font=("Helvetica", 19, "bold"),
    fg=GREEN_OK,
    bg=BG_CARD,
)
fuel_pct_label.pack(side="left")

# Canvas progress bar with 1/4, 1/2, 3/4 tick marks
gauge_canvas = tk.Canvas(
    gauge_card,
    height=20,
    bg=BG_CARD_ALT,
    highlightthickness=1,
    highlightbackground=BORDER_SUBTLE,
    bd=0,
)
gauge_canvas.pack(fill="x")


def draw_gauge(pct: int, color: str):
    gauge_canvas.update_idletasks()
    width = gauge_canvas.winfo_width()
    height = gauge_canvas.winfo_height()
    gauge_canvas.delete("all")

    fill_w = int((pct / 100.0) * width)
    if fill_w > 0:
        gauge_canvas.create_rectangle(0, 0, fill_w, height, fill=color, outline="")

    for frac in (0.25, 0.5, 0.75):
        x_tick = int(width * frac)
        gauge_canvas.create_line(x_tick, 0, x_tick, height, fill="#334155", width=1)


# --- Middle Grid: Range, MPG, and Nearest Gas Station ---
grid_row = tk.Frame(container, bg=BG_MAIN)
grid_row.pack(fill="x", pady=(0, 10))
grid_row.columnconfigure(0, weight=1, uniform="cols")
grid_row.columnconfigure(1, weight=1, uniform="cols")
grid_row.columnconfigure(2, weight=2, uniform="cols")

# Card 1: Estimated Range
range_card = tk.Frame(
    grid_row,
    bg=BG_CARD,
    padx=14,
    pady=12,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
range_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

tk.Label(
    range_card,
    text="EST. RANGE",
    font=("Helvetica", 9, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
).pack(anchor="w")

range_val_label = tk.Label(
    range_card,
    text="275 mi",
    font=("Helvetica", 18, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD,
)
range_val_label.pack(anchor="w", pady=(6, 0))

# Card 2: Average MPG
mpg_card = tk.Frame(
    grid_row,
    bg=BG_CARD,
    padx=14,
    pady=12,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
mpg_card.grid(row=0, column=1, sticky="nsew", padx=6)

tk.Label(
    mpg_card,
    text="AVG ECONOMY",
    font=("Helvetica", 9, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
).pack(anchor="w")

mpg_val_label = tk.Label(
    mpg_card,
    text="16.8 MPG",
    font=("Helvetica", 18, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD,
)
mpg_val_label.pack(anchor="w", pady=(6, 0))

# Card 3: Nearest Gas Station, Price & Fill Estimate
station_card = tk.Frame(
    grid_row,
    bg=BG_CARD_ALT,
    padx=16,
    pady=12,
    highlightbackground=ACCENT_BLUE,
    highlightthickness=1,
)
station_card.grid(row=0, column=2, sticky="nsew", padx=(6, 0))

station_header = tk.Frame(station_card, bg=BG_CARD_ALT)
station_header.pack(fill="x")

tk.Label(
    station_header,
    text="GAS STATION • REGULAR",
    font=("Helvetica", 9, "bold"),
    fg=ACCENT_BLUE,
    bg=BG_CARD_ALT,
).pack(side="left")

price_val_label = tk.Label(
    station_header,
    text="$3.69 / gal",
    font=("Helvetica", 12, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD_ALT,
)
price_val_label.pack(side="right")

station_val_label = tk.Label(
    station_card,
    text="Chevron  •  1.2 mi",
    font=("Helvetica", 15, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD_ALT,
)
station_val_label.pack(anchor="w", pady=(6, 2))

station_footer = tk.Frame(station_card, bg=BG_CARD_ALT)
station_footer.pack(fill="x")

fill_cost_label = tk.Label(
    station_footer,
    text="Est. fill: $16.97",
    font=("Helvetica", 10),
    fg=TEXT_MUTED,
    bg=BG_CARD_ALT,
)
fill_cost_label.pack(side="left")


def cycle_station():
    fuel_data["station_idx"] = (fuel_data["station_idx"] + 1) % len(fuel_data["stations"])
    refresh_display()


next_station_btn = tk.Button(
    station_footer,
    text="NEXT STATION ▸",
    font=("Helvetica", 8, "bold"),
    bg=BG_CARD,
    fg=ACCENT_BLUE,
    activebackground=BORDER_SUBTLE,
    activeforeground=TEXT_PRIMARY,
    relief="flat",
    padx=8,
    pady=2,
    cursor="hand2",
    command=cycle_station,
)
next_station_btn.pack(side="right")


def update_alert_banner(pct: int):
    alert_banner.pack_forget()
    if pct <= 10:
        alert_banner.config(bg="#2A1215", highlightbackground=RED_LOW)
        alert_label.config(
            text="⚠ CRITICAL FUEL: Tank at 10% or lower — refuel as soon as possible.",
            bg="#2A1215",
            fg="#FCA5A5",
        )
        alert_banner.pack(fill="x", pady=(0, 8), before=gauge_card)
    elif pct <= 20:
        alert_banner.config(bg="#291E0B", highlightbackground=AMBER_WARN)
        alert_label.config(
            text="⚡ LOW FUEL WARNING: Tank at or below 20% — consider stopping at a nearby station.",
            bg="#291E0B",
            fg="#FDE68A",
        )
        alert_banner.pack(fill="x", pady=(0, 8), before=gauge_card)


def refresh_display():
    info = compute_fuel_metrics(fuel_data)
    fuel_pct_label.config(text=f"{info['pct']}%", fg=info["color"])
    gallons_label.config(text=info["gallons_left_text"])
    range_val_label.config(text=info["range_text"])
    mpg_val_label.config(text=info["mpg_text"])
    station_val_label.config(text=info["station_text"])
    price_val_label.config(text=info["price_text"])
    fill_cost_label.config(text=info["fill_cost_text"])
    updated_label.config(text=info["updated_text"])
    update_alert_banner(info["pct"])
    draw_gauge(info["pct"], info["color"])


def simulate_sensor_refresh():
    # Replace this block with real OBD-II / fuel sensor & fuel-price API data
    fuel_data["percent"] = max(5, min(100, fuel_data["percent"] + random.choice([-4, -2, -1, 0, 2])))
    fuel_data["avg_mpg"] = round(
        max(11.0, min(22.0, fuel_data["avg_mpg"] + random.uniform(-0.3, 0.3))), 1
    )
    for st in fuel_data["stations"]:
        st["dist"] = round(max(0.2, st["dist"] + random.uniform(-0.2, 0.2)), 1)
        st["price"] = round(max(2.20, st["price"] + random.uniform(-0.04, 0.04)), 2)
    fuel_data["last_updated"] = datetime.now().strftime("%I:%M:%S %p")
    refresh_display()


# --- Footer: Clock & Refresh Button ---
footer_row = tk.Frame(container, bg=BG_MAIN)
footer_row.pack(fill="x", side="bottom")

clock_label = tk.Label(
    footer_row,
    font=("Helvetica", 11),
    fg=TEXT_MUTED,
    bg=BG_MAIN,
)
clock_label.pack(side="left")
update_clock(clock_label)

refresh_btn = tk.Button(
    footer_row,
    text="REFRESH FUEL DATA",
    font=("Helvetica", 11, "bold"),
    bg=TOYOTA_RED,
    fg="#FFFFFF",
    activebackground=TOYOTA_RED_DARK,
    activeforeground="#FFFFFF",
    relief="flat",
    padx=18,
    pady=8,
    cursor="hand2",
    command=simulate_sensor_refresh,
)
refresh_btn.pack(side="right")

# Initial render after window is mapped so Canvas width is accurate
root.after(50, refresh_display)
root.mainloop()