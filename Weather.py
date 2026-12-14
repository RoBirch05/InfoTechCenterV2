from datetime import datetime
import random
import tkinter as tk

VERSION = "v2.0"

# ==============================================================================
# WINDOW & THEME CONFIGURATION (800x480 INFOTAINMENT DISPLAY)
# ==============================================================================
root = tk.Tk()
root.title(f"1999 Toyota 4Runner - Weather & Road System ({VERSION})")
root.geometry("800x480")
root.resizable(False, False)
root.configure(bg="#0E0F12")

BG_MAIN = "#0E0F12"
BG_CARD = "#17191F"
BG_CARD_ALT = "#1D2028"
BG_CARD_ACTIVE = "#232834"
BORDER_SUBTLE = "#2A2E39"
TOYOTA_RED = "#EB0A1E"
TOYOTA_RED_DARK = "#B50717"
TEXT_PRIMARY = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
ACCENT_BLUE = "#38BDF8"
GREEN_OK = "#22C55E"
AMBER_WARN = "#F59E0B"
RED_LOW = "#EF4444"


# ==============================================================================
# APPLICATION STATE
# ==============================================================================
app_state = {
    "active_tab": "OVERVIEW",  # OVERVIEW | ROAD_4WD | SIMULATOR
    "use_fahrenheit": True,
    "location_idx": 0,
    "auto_refresh": False,
    "auto_after_id": None,
    "selected_hour_idx": 0,
    "last_updated": datetime.now().strftime("%I:%M:%S %p"),
    "gear_checks": {
        "Ice Scraper & Snow Brush": True,
        "Tow Strap & Shackles": True,
        "Tire Deflator / Compressor": False,
        "Flashlight & Winter Gloves": True,
    },
    "locations": [
        {
            "name": "Richland, MI",
            "region": "SW Michigan • Trail & Highway",
            "elevation_ft": 875,
            "pressure_inhg": 29.92,
            "temp_f": 29.0,
            "feels_like_f": 19.0,
            "dew_point_f": 24.0,
            "condition": "Light Snow & Flurries",
            "icon": "❄️",
            "humidity": 82,
            "wind_mph": 14.0,
            "gust_mph": 22.0,
            "wind_dir": "NW",
            "precip_chance": 75,
            "snow_rate_in_hr": 0.6,
            "visibility_mi": 3.5,
            "road_status": "SLICK SPOTS",
            "surface_temp_f": 30.0,
            "notes": "Watch shaded curves and M-89 / Gull Lake bridges for patchy refreeze.",
            "hourly": [
                {"time": "2 PM", "icon": "❄️", "temp_f": 30.0, "precip": 70, "wind": 14},
                {"time": "3 PM", "icon": "🌨️", "temp_f": 28.0, "precip": 80, "wind": 16},
                {"time": "4 PM", "icon": "🌨️", "temp_f": 26.0, "precip": 65, "wind": 15},
                {"time": "5 PM", "icon": "☁️", "temp_f": 24.0, "precip": 35, "wind": 12},
                {"time": "6 PM", "icon": "🌙", "temp_f": 21.0, "precip": 15, "wind": 10},
            ],
        },
        {
            "name": "Grand Rapids, MI",
            "region": "West Michigan • US-131 Corridor",
            "elevation_ft": 656,
            "pressure_inhg": 30.04,
            "temp_f": 31.0,
            "feels_like_f": 23.0,
            "dew_point_f": 24.0,
            "condition": "Lake-Effect Clouds",
            "icon": "⛅",
            "humidity": 74,
            "wind_mph": 11.0,
            "gust_mph": 17.0,
            "wind_dir": "WNW",
            "precip_chance": 40,
            "snow_rate_in_hr": 0.2,
            "visibility_mi": 7.0,
            "road_status": "WET / TREATED",
            "surface_temp_f": 32.0,
            "notes": "Main highways salted and wet; lake-effect bands shifting north/south.",
            "hourly": [
                {"time": "2 PM", "icon": "⛅", "temp_f": 32.0, "precip": 35, "wind": 11},
                {"time": "3 PM", "icon": "❄️", "temp_f": 30.0, "precip": 45, "wind": 13},
                {"time": "4 PM", "icon": "☁️", "temp_f": 28.0, "precip": 30, "wind": 12},
                {"time": "5 PM", "icon": "🌙", "temp_f": 25.0, "precip": 15, "wind": 9},
                {"time": "6 PM", "icon": "🌙", "temp_f": 23.0, "precip": 10, "wind": 8},
            ],
        },
        {
            "name": "Traverse City, MI",
            "region": "Northern MI • Winter Overlook",
            "elevation_ft": 624,
            "pressure_inhg": 29.78,
            "temp_f": 22.0,
            "feels_like_f": 10.0,
            "dew_point_f": 18.0,
            "condition": "Blowing Snow",
            "icon": "🌬️",
            "humidity": 88,
            "wind_mph": 19.0,
            "gust_mph": 29.0,
            "wind_dir": "N",
            "precip_chance": 85,
            "snow_rate_in_hr": 1.2,
            "visibility_mi": 1.8,
            "road_status": "SNOW COVERED",
            "surface_temp_f": 21.0,
            "notes": "Drifting snow across open ridges and bay overlooks; engage 4WD High early.",
            "hourly": [
                {"time": "2 PM", "icon": "🌬️", "temp_f": 22.0, "precip": 85, "wind": 19},
                {"time": "3 PM", "icon": "❄️", "temp_f": 20.0, "precip": 80, "wind": 18},
                {"time": "4 PM", "icon": "❄️", "temp_f": 18.0, "precip": 70, "wind": 16},
                {"time": "5 PM", "icon": "☁️", "temp_f": 16.0, "precip": 45, "wind": 14},
                {"time": "6 PM", "icon": "🌙", "temp_f": 14.0, "precip": 25, "wind": 12},
            ],
        },
    ],
}


# ==============================================================================
# DOMAIN LOGIC & CONVERSIONS
# ==============================================================================
def get_current_location() -> dict:
    locs = app_state["locations"]
    return locs[app_state["location_idx"] % len(locs)]


def f_to_c(temp_f: float) -> float:
    return (temp_f - 32.0) * 5.0 / 9.0


def c_to_f(temp_c: float) -> float:
    return (temp_c * 9.0 / 5.0) + 32.0


def format_temp(temp_f: float, use_f: bool, include_unit: bool = True) -> str:
    if use_f:
        val = int(round(temp_f))
        return f"{val}°F" if include_unit else f"{val}°"
    val_c = int(round(f_to_c(temp_f)))
    return f"{val_c}°C" if include_unit else f"{val_c}°"


def get_road_color(road_status: str) -> str:
    upper = road_status.upper()
    if "SNOW COVERED" in upper or "ICE" in upper or "BLIZZARD" in upper:
        return RED_LOW
    if "SLICK" in upper or "WET" in upper or "FOG" in upper:
        return AMBER_WARN
    return GREEN_OK


def evaluate_traction_profile(loc: dict) -> dict:
    status = loc["road_status"].upper()
    vis = loc["visibility_mi"]
    wind = loc["wind_mph"]
    temp = loc["temp_f"]

    if "SNOW COVERED" in status or vis <= 2.0 or wind >= 22:
        return {
            "mode": "4WD HIGH (H4)",
            "mode_color": RED_LOW,
            "speed_cap": "35–45 MPH MAX",
            "following_dist": "6+ SECONDS",
            "summary": "Deep/drifting snow or reduced visibility. Keep steady momentum and avoid sudden braking.",
        }
    if "SLICK" in status or temp <= 32 or loc["precip_chance"] >= 65:
        return {
            "mode": "4WD READY / H4 ON SLIP",
            "mode_color": AMBER_WARN,
            "speed_cap": "45–55 MPH MAX",
            "following_dist": "4–5 SECONDS",
            "summary": "Potential black ice or snow flurries. Shift smoothly and test brakes on clear pavement.",
        }
    return {
        "mode": "2WD HIGH (H2)",
        "mode_color": GREEN_OK,
        "speed_cap": "POSTED LIMIT",
        "following_dist": "3–4 SECONDS",
        "summary": "Stable road grip. Standard 2WD driving is fine; keep 4WD ready for unpaved trails.",
    }


def compute_alert_message(loc: dict) -> tuple[str, str, str] | None:
    status_upper = loc["road_status"].upper()
    if "SNOW COVERED" in status_upper or loc["visibility_mi"] <= 2.0 or loc["gust_mph"] >= 26:
        return (
            "#2A1215",
            RED_LOW,
            f"⚠ WINTER HAZARD ({loc['name']}): {loc['condition']} • Vis {loc['visibility_mi']:.1f} mi • Gusts {int(loc['gust_mph'])} mph",
        )
    if "SLICK" in status_upper or loc["temp_f"] <= 32:
        return (
            "#291E0B",
            AMBER_WARN,
            f"⚡ FREEZING / TRACTION NOTICE ({loc['name']}): Temp {format_temp(loc['temp_f'], app_state['use_fahrenheit'])} • Road: {loc['road_status']}",
        )
    return None


# ==============================================================================
# SHARED SHELL (TOP/BOTTOM BARS, HEADER, TABS, FOOTER)
# ==============================================================================
tk.Frame(root, bg=TOYOTA_RED, height=6).pack(fill="x", side="top")
tk.Frame(root, bg=TOYOTA_RED, height=4).pack(fill="x", side="bottom")

main_container = tk.Frame(root, bg=BG_MAIN)
main_container.pack(fill="both", expand=True, padx=24, pady=10)

# Header Bar
header_bar = tk.Frame(main_container, bg=BG_MAIN)
header_bar.pack(fill="x", pady=(0, 6))

title_group = tk.Frame(header_bar, bg=BG_MAIN)
title_group.pack(side="left", anchor="w")

tk.Label(
    title_group,
    text=f"1999 TOYOTA 4RUNNER  •  CLIMATE & ROAD {VERSION.upper()}",
    font=("Helvetica", 9, "bold"),
    fg=TOYOTA_RED,
    bg=BG_MAIN,
).pack(anchor="w")

tk.Label(
    title_group,
    text="WEATHER & TRAIL MONITOR",
    font=("Helvetica", 19, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_MAIN,
).pack(anchor="w")

# Right Header Controls: Location Switcher, Unit Toggle, Auto-Refresh
right_controls = tk.Frame(header_bar, bg=BG_MAIN)
right_controls.pack(side="right", anchor="center")

updated_status_lbl = tk.Label(
    right_controls,
    text="",
    font=("Helvetica", 8),
    fg=TEXT_MUTED,
    bg=BG_MAIN,
)
updated_status_lbl.pack(anchor="e", pady=(0, 3))

btn_strip = tk.Frame(right_controls, bg=BG_MAIN)
btn_strip.pack(anchor="e")


def cycle_location():
    app_state["location_idx"] = (app_state["location_idx"] + 1) % len(app_state["locations"])
    app_state["selected_hour_idx"] = 0
    render_active_view()


def toggle_unit():
    app_state["use_fahrenheit"] = not app_state["use_fahrenheit"]
    render_active_view()


def toggle_auto_refresh():
    app_state["auto_refresh"] = not app_state["auto_refresh"]
    if app_state["auto_refresh"]:
        schedule_auto_tick()
    else:
        if app_state["auto_after_id"] is not None:
            root.after_cancel(app_state["auto_after_id"])
            app_state["auto_after_id"] = None
    render_active_view()


def schedule_auto_tick():
    if not app_state["auto_refresh"]:
        return
    run_weather_simulation(silent_redraw=False)
    app_state["auto_after_id"] = root.after(5000, schedule_auto_tick)


loc_cycle_btn = tk.Button(
    btn_strip,
    text="LOC ▸",
    font=("Helvetica", 8, "bold"),
    fg=ACCENT_BLUE,
    bg=BG_CARD,
    activebackground=BORDER_SUBTLE,
    activeforeground=TEXT_PRIMARY,
    relief="flat",
    padx=8,
    pady=3,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
    cursor="hand2",
    command=cycle_location,
)
loc_cycle_btn.pack(side="left", padx=(0, 5))

unit_toggle_btn = tk.Button(
    btn_strip,
    text="°F",
    font=("Helvetica", 8, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD,
    activebackground=BORDER_SUBTLE,
    activeforeground=TEXT_PRIMARY,
    relief="flat",
    padx=8,
    pady=3,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
    cursor="hand2",
    command=toggle_unit,
)
unit_toggle_btn.pack(side="left", padx=(0, 5))

auto_btn = tk.Button(
    btn_strip,
    text="AUTO: OFF",
    font=("Helvetica", 8, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
    activebackground=BORDER_SUBTLE,
    activeforeground=TEXT_PRIMARY,
    relief="flat",
    padx=8,
    pady=3,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
    cursor="hand2",
    command=toggle_auto_refresh,
)
auto_btn.pack(side="left")

# Navigation Tab Bar
tab_bar = tk.Frame(main_container, bg=BG_MAIN)
tab_bar.pack(fill="x", pady=(0, 6))

tab_buttons = {}


def set_active_tab(tab_name: str):
    app_state["active_tab"] = tab_name
    render_active_view()


for t_key, t_label in [
    ("OVERVIEW", "🌤️ OVERVIEW & HOURLY"),
    ("ROAD_4WD", "🏔️ ROAD, 4WD & GEAR"),
    ("SIMULATOR", "🎛️ LIVE SENSOR SIMULATOR"),
]:
    b = tk.Button(
        tab_bar,
        text=t_label,
        font=("Helvetica", 9, "bold"),
        fg=TEXT_PRIMARY,
        bg=BG_CARD,
        activebackground=TOYOTA_RED,
        activeforeground=TEXT_PRIMARY,
        relief="flat",
        padx=12,
        pady=5,
        highlightbackground=BORDER_SUBTLE,
        highlightthickness=1,
        cursor="hand2",
        command=lambda k=t_key: set_active_tab(k),
    )
    b.pack(side="left", padx=(0, 6))
    tab_buttons[t_key] = b

# Alert Banner (shown dynamically when conditions warrant)
alert_frame = tk.Frame(
    main_container,
    bg="#2A1215",
    padx=12,
    pady=5,
    highlightbackground=RED_LOW,
    highlightthickness=1,
)
alert_text_lbl = tk.Label(
    alert_frame,
    text="",
    font=("Helvetica", 9, "bold"),
    fg="#FCA5A5",
    bg="#2A1215",
    anchor="w",
)
alert_text_lbl.pack(fill="x")

# Dynamic Body Area (rebuilt cleanly per tab/update)
body_frame = tk.Frame(main_container, bg=BG_MAIN)
body_frame.pack(fill="both", expand=True)

# Footer Bar
footer_bar = tk.Frame(main_container, bg=BG_MAIN)
footer_bar.pack(fill="x", side="bottom", pady=(6, 0))

clock_lbl = tk.Label(
    footer_bar,
    font=("Helvetica", 10),
    fg=TEXT_MUTED,
    bg=BG_MAIN,
)
clock_lbl.pack(side="left")


def update_clock(label):
    if label.winfo_exists():
        label.config(text=datetime.now().strftime("%I:%M %p   |   %a, %b %d"))
        root.after(1000, lambda: update_clock(label))


update_clock(clock_lbl)


def run_weather_simulation(silent_redraw: bool = False):
    loc = get_current_location()
    loc["temp_f"] = round(max(-15.0, min(105.0, loc["temp_f"] + random.uniform(-2.0, 2.0))), 1)
    loc["feels_like_f"] = round(loc["temp_f"] - random.uniform(4.0, 11.0), 1)
    loc["wind_mph"] = round(max(0.0, min(40.0, loc["wind_mph"] + random.uniform(-2.5, 2.5))), 1)
    loc["gust_mph"] = round(max(loc["wind_mph"], min(55.0, loc["wind_mph"] + random.uniform(4.0, 12.0))), 1)
    loc["humidity"] = int(max(25, min(100, loc["humidity"] + random.choice([-4, -2, 0, 2, 4]))))
    loc["precip_chance"] = int(max(0, min(100, loc["precip_chance"] + random.choice([-10, -5, 0, 5, 10]))))
    loc["visibility_mi"] = round(max(0.5, min(10.0, loc["visibility_mi"] + random.uniform(-0.8, 0.8))), 1)
    loc["surface_temp_f"] = round(loc["temp_f"] + random.uniform(-2.0, 2.0), 1)

    if loc["visibility_mi"] <= 2.0 or loc["wind_mph"] >= 18:
        loc["road_status"] = "SNOW COVERED"
        loc["condition"] = "Blowing & Heavy Snow"
        loc["icon"] = "🌬️"
    elif loc["temp_f"] <= 32 or loc["precip_chance"] >= 60:
        loc["road_status"] = "SLICK SPOTS"
        loc["condition"] = "Light Snow & Flurries"
        loc["icon"] = "❄️"
    else:
        loc["road_status"] = "WET / TREATED"
        loc["condition"] = "Partly Cloudy"
        loc["icon"] = "⛅"

    for idx, h in enumerate(loc["hourly"]):
        h["temp_f"] = round(max(-20.0, min(105.0, loc["temp_f"] - idx * random.uniform(0.5, 2.0))), 1)
        h["precip"] = int(max(0, min(100, h["precip"] + random.choice([-5, 0, 5]))))
        h["wind"] = int(max(2, min(45, loc["wind_mph"] + random.choice([-2, 0, 2]))))

    app_state["last_updated"] = datetime.now().strftime("%I:%M:%S %p")
    if not silent_redraw:
        render_active_view()


refresh_action_btn = tk.Button(
    footer_bar,
    text="REFRESH SENSORS",
    font=("Helvetica", 10, "bold"),
    fg="#FFFFFF",
    bg=TOYOTA_RED,
    activebackground=TOYOTA_RED_DARK,
    activeforeground="#FFFFFF",
    relief="flat",
    padx=16,
    pady=6,
    cursor="hand2",
    command=lambda: run_weather_simulation(False),
)
refresh_action_btn.pack(side="right")


# ==============================================================================
# TAB 1: OVERVIEW & INTERACTIVE HOURLY INSPECTOR
# ==============================================================================
def build_overview_tab(parent: tk.Frame, loc: dict):
    use_f = app_state["use_fahrenheit"]

    # Hero Card
    hero = tk.Frame(
        parent,
        bg=BG_CARD,
        padx=14,
        pady=8,
        highlightbackground=BORDER_SUBTLE,
        highlightthickness=1,
    )
    hero.pack(fill="x", pady=(0, 6))

    h_left = tk.Frame(hero, bg=BG_CARD)
    h_left.pack(side="left", anchor="w")

    tk.Label(
        h_left,
        text=f"{loc['name']}   •   {loc['region']}",
        font=("Helvetica", 13, "bold"),
        fg=TEXT_PRIMARY,
        bg=BG_CARD,
    ).pack(anchor="w")

    tk.Label(
        h_left,
        text=f"{loc['icon']}  {loc['condition']}   |   Elev: {loc['elevation_ft']} ft   |   Baro: {loc['pressure_inhg']:.2f} inHg",
        font=("Helvetica", 10),
        fg=TEXT_MUTED,
        bg=BG_CARD,
    ).pack(anchor="w", pady=(2, 0))

    h_right = tk.Frame(hero, bg=BG_CARD)
    h_right.pack(side="right", anchor="e")

    tk.Label(
        h_right,
        text=format_temp(loc["temp_f"], use_f),
        font=("Helvetica", 22, "bold"),
        fg=ACCENT_BLUE,
        bg=BG_CARD,
    ).pack(anchor="e")

    tk.Label(
        h_right,
        text=f"Feels {format_temp(loc['feels_like_f'], use_f)}  •  Dew {format_temp(loc['dew_point_f'], use_f)}",
        font=("Helvetica", 9),
        fg=TEXT_MUTED,
        bg=BG_CARD,
    ).pack(anchor="e")

    # 3-Column Metrics Row
    metrics = tk.Frame(parent, bg=BG_MAIN)
    metrics.pack(fill="x", pady=(0, 6))
    for col in range(3):
        metrics.columnconfigure(col, weight=1, uniform="mcols")

    c1 = tk.Frame(metrics, bg=BG_CARD, padx=12, pady=8, highlightbackground=BORDER_SUBTLE, highlightthickness=1)
    c1.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
    tk.Label(c1, text="WIND & GUSTS", font=("Helvetica", 8, "bold"), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
    tk.Label(
        c1,
        text=f"{int(round(loc['wind_mph']))} mph {loc['wind_dir']}",
        font=("Helvetica", 14, "bold"),
        fg=TEXT_PRIMARY,
        bg=BG_CARD,
    ).pack(anchor="w", pady=(2, 1))
    tk.Label(
        c1,
        text=f"Gusts {int(round(loc['gust_mph']))} mph  •  Vis {loc['visibility_mi']:.1f} mi",
        font=("Helvetica", 9),
        fg=TEXT_MUTED,
        bg=BG_CARD,
    ).pack(anchor="w")

    c2 = tk.Frame(metrics, bg=BG_CARD, padx=12, pady=8, highlightbackground=BORDER_SUBTLE, highlightthickness=1)
    c2.grid(row=0, column=1, sticky="nsew", padx=5)
    tk.Label(c2, text="PRECIP & MOISTURE", font=("Helvetica", 8, "bold"), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
    tk.Label(
        c2,
        text=f"{int(round(loc['precip_chance']))}% Chance",
        font=("Helvetica", 14, "bold"),
        fg=TEXT_PRIMARY,
        bg=BG_CARD,
    ).pack(anchor="w", pady=(2, 1))
    tk.Label(
        c2,
        text=f"Humidity {int(round(loc['humidity']))}%  •  Snow {loc['snow_rate_in_hr']:.1f} in/hr",
        font=("Helvetica", 9),
        fg=TEXT_MUTED,
        bg=BG_CARD,
    ).pack(anchor="w")

    traction = evaluate_traction_profile(loc)
    c3 = tk.Frame(metrics, bg=BG_CARD_ALT, padx=12, pady=8, highlightbackground=ACCENT_BLUE, highlightthickness=1)
    c3.grid(row=0, column=2, sticky="nsew", padx=(5, 0))
    tk.Label(c3, text="ROAD & 4WD STATUS", font=("Helvetica", 8, "bold"), fg=ACCENT_BLUE, bg=BG_CARD_ALT).pack(anchor="w")
    tk.Label(
        c3,
        text=loc["road_status"],
        font=("Helvetica", 14, "bold"),
        fg=get_road_color(loc["road_status"]),
        bg=BG_CARD_ALT,
    ).pack(anchor="w", pady=(2, 1))
    tk.Label(
        c3,
        text=f"{traction['mode']}  •  {traction['speed_cap']}",
        font=("Helvetica", 9),
        fg=TEXT_MUTED,
        bg=BG_CARD_ALT,
    ).pack(anchor="w")

    # Interactive Hourly Selector + Detail Strip
    hourly_box = tk.Frame(
        parent,
        bg=BG_CARD,
        padx=12,
        pady=8,
        highlightbackground=BORDER_SUBTLE,
        highlightthickness=1,
    )
    hourly_box.pack(fill="both", expand=True)

    sel_idx = app_state["selected_hour_idx"] % len(loc["hourly"])
    chosen_hour = loc["hourly"][sel_idx]

    top_h = tk.Frame(hourly_box, bg=BG_CARD)
    top_h.pack(fill="x", pady=(0, 5))

    tk.Label(
        top_h,
        text="HOURLY FORECAST (CLICK A SLOT TO INSPECT)",
        font=("Helvetica", 8, "bold"),
        fg=TEXT_MUTED,
        bg=BG_CARD,
    ).pack(side="left")

    tk.Label(
        top_h,
        text=f"Selected {chosen_hour['time']}: {format_temp(chosen_hour['temp_f'], use_f)}  |  Precip {chosen_hour['precip']}%  |  Wind {chosen_hour['wind']} mph",
        font=("Helvetica", 9, "bold"),
        fg=ACCENT_BLUE,
        bg=BG_CARD,
    ).pack(side="right")

    slots_row = tk.Frame(hourly_box, bg=BG_CARD)
    slots_row.pack(fill="both", expand=True)

    for idx, h in enumerate(loc["hourly"]):
        slots_row.columnconfigure(idx, weight=1, uniform="hslots")
        is_sel = idx == sel_idx
        card_bg = BG_CARD_ACTIVE if is_sel else BG_CARD_ALT
        border_c = TOYOTA_RED if is_sel else BORDER_SUBTLE

        slot_btn = tk.Button(
            slots_row,
            bg=card_bg,
            activebackground=BG_CARD_ACTIVE,
            relief="flat",
            highlightbackground=border_c,
            highlightthickness=1,
            cursor="hand2",
            pady=4,
            command=lambda i=idx: _select_hour(i),
        )
        slot_btn.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 3, 0 if idx == 4 else 3))

        tk.Label(slot_btn, text=h["time"], font=("Helvetica", 9, "bold"), fg=TEXT_MUTED, bg=card_bg).pack()
        tk.Label(
            slot_btn,
            text=f"{h['icon']} {format_temp(h['temp_f'], use_f, include_unit=False)}",
            font=("Helvetica", 11, "bold"),
            fg=TEXT_PRIMARY,
            bg=card_bg,
        ).pack(pady=1)
        tk.Label(slot_btn, text=f"{h['precip']}%  •  {h['wind']}mph", font=("Helvetica", 8), fg=ACCENT_BLUE, bg=card_bg).pack()


def _select_hour(idx: int):
    app_state["selected_hour_idx"] = idx
    render_active_view()


# ==============================================================================
# TAB 2: ROAD SURFACE, 4RUNNER TRACTION & WINTER GEAR CHECKLIST
# ==============================================================================
def build_road_4wd_tab(parent: tk.Frame, loc: dict):
    use_f = app_state["use_fahrenheit"]
    traction = evaluate_traction_profile(loc)

    split = tk.Frame(parent, bg=BG_MAIN)
    split.pack(fill="both", expand=True)
    split.columnconfigure(0, weight=3, uniform="rcols")
    split.columnconfigure(1, weight=2, uniform="rcols")

    # Left Column: Road & 4WD Guidance
    left_card = tk.Frame(
        split,
        bg=BG_CARD,
        padx=14,
        pady=10,
        highlightbackground=BORDER_SUBTLE,
        highlightthickness=1,
    )
    left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

    tk.Label(
        left_card,
        text="4RUNNER TRACTION & ROAD ADVISORY",
        font=("Helvetica", 9, "bold"),
        fg=TOYOTA_RED,
        bg=BG_CARD,
    ).pack(anchor="w")

    tk.Label(
        left_card,
        text=traction["mode"],
        font=("Helvetica", 16, "bold"),
        fg=traction["mode_color"],
        bg=BG_CARD,
    ).pack(anchor="w", pady=(4, 2))

    tk.Label(
        left_card,
        text=f"Recommended Speed: {traction['speed_cap']}   •   Following Gap: {traction['following_dist']}",
        font=("Helvetica", 9, "bold"),
        fg=TEXT_PRIMARY,
        bg=BG_CARD,
    ).pack(anchor="w", pady=(0, 4))

    tk.Label(
        left_card,
        text=f"Air Temp: {format_temp(loc['temp_f'], use_f)}   |   Est. Pavement Temp: {format_temp(loc['surface_temp_f'], use_f)}",
        font=("Helvetica", 9),
        fg=ACCENT_BLUE,
        bg=BG_CARD,
    ).pack(anchor="w", pady=(0, 6))

    tk.Label(
        left_card,
        text=loc["notes"],
        font=("Helvetica", 9),
        fg=TEXT_MUTED,
        bg=BG_CARD,
        wraplength=390,
        justify="left",
    ).pack(anchor="w", pady=(0, 8))

    # Quick Road State Selector Buttons (lets user test road reactions)
    tk.Label(
        left_card,
        text="TEST ROAD SURFACE STATE:",
        font=("Helvetica", 8, "bold"),
        fg=TEXT_MUTED,
        bg=BG_CARD,
    ).pack(anchor="w", pady=(0, 4))

    road_btn_row = tk.Frame(left_card, bg=BG_CARD)
    road_btn_row.pack(anchor="w")

    for r_state in ["CLEAR / DRY", "WET / TREATED", "SLICK SPOTS", "SNOW COVERED"]:
        is_cur = loc["road_status"].upper() == r_state
        tk.Button(
            road_btn_row,
            text=r_state,
            font=("Helvetica", 8, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ACTIVE if is_cur else BG_CARD_ALT,
            activebackground=TOYOTA_RED,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=7,
            pady=4,
            highlightbackground=ACCENT_BLUE if is_cur else BORDER_SUBTLE,
            highlightthickness=1,
            cursor="hand2",
            command=lambda s=r_state: _set_road_status(s),
        ).pack(side="left", padx=(0, 4))

    # Right Column: Interactive Winter / Trail Gear Checklist
    right_card = tk.Frame(
        split,
        bg=BG_CARD_ALT,
        padx=14,
        pady=10,
        highlightbackground=ACCENT_BLUE,
        highlightthickness=1,
    )
    right_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

    tk.Label(
        right_card,
        text="RECOVERY & WINTER KIT",
        font=("Helvetica", 9, "bold"),
        fg=ACCENT_BLUE,
        bg=BG_CARD_ALT,
    ).pack(anchor="w", pady=(0, 6))

    checked_count = sum(1 for v in app_state["gear_checks"].values() if v)
    total_count = len(app_state["gear_checks"])

    for item_name, is_checked in app_state["gear_checks"].items():
        mark = "☑" if is_checked else "☐"
        fg_c = GREEN_OK if is_checked else TEXT_MUTED
        tk.Button(
            right_card,
            text=f"{mark}  {item_name}",
            font=("Helvetica", 9, "bold" if is_checked else "normal"),
            fg=fg_c,
            bg=BG_CARD,
            activebackground=BG_CARD_ACTIVE,
            activeforeground=TEXT_PRIMARY,
            anchor="w",
            relief="flat",
            padx=8,
            pady=4,
            cursor="hand2",
            command=lambda k=item_name: _toggle_gear(k),
        ).pack(fill="x", pady=(0, 4))

    tk.Label(
        right_card,
        text=f"Kit Readiness: {checked_count}/{total_count} Packed",
        font=("Helvetica", 9, "bold"),
        fg=GREEN_OK if checked_count == total_count else AMBER_WARN,
        bg=BG_CARD_ALT,
    ).pack(anchor="w", pady=(4, 0))


def _set_road_status(new_status: str):
    loc = get_current_location()
    loc["road_status"] = new_status
    app_state["last_updated"] = datetime.now().strftime("%I:%M:%S %p")
    render_active_view()


def _toggle_gear(item_name: str):
    app_state["gear_checks"][item_name] = not app_state["gear_checks"][item_name]
    render_active_view()


# ==============================================================================
# TAB 3: INTERACTIVE SENSOR & WEATHER SIMULATOR
# ==============================================================================
def build_simulator_tab(parent: tk.Frame, loc: dict):
    sim_card = tk.Frame(
        parent,
        bg=BG_CARD,
        padx=16,
        pady=10,
        highlightbackground=BORDER_SUBTLE,
        highlightthickness=1,
    )
    sim_card.pack(fill="both", expand=True)

    tk.Label(
        sim_card,
        text=f"MANUAL SENSOR OVERRIDE — {loc['name'].upper()}",
        font=("Helvetica", 9, "bold"),
        fg=ACCENT_BLUE,
        bg=BG_CARD,
    ).pack(anchor="w", pady=(0, 6))

    # Temperature Slider
    temp_row = tk.Frame(sim_card, bg=BG_CARD)
    temp_row.pack(fill="x", pady=(0, 4))
    tk.Label(temp_row, text="Ambient Temp (°F):", font=("Helvetica", 9, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD, width=18, anchor="w").pack(side="left")
    temp_scale = tk.Scale(
        temp_row,
        from_=-15,
        to=95,
        orient="horizontal",
        bg=BG_CARD,
        fg=TEXT_PRIMARY,
        troughcolor=BG_CARD_ALT,
        highlightthickness=0,
        length=360,
    )
    temp_scale.set(int(round(loc["temp_f"])))
    temp_scale.pack(side="left", padx=(0, 8))

    # Wind Slider
    wind_row = tk.Frame(sim_card, bg=BG_CARD)
    wind_row.pack(fill="x", pady=(0, 4))
    tk.Label(wind_row, text="Wind Speed (mph):", font=("Helvetica", 9, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD, width=18, anchor="w").pack(side="left")
    wind_scale = tk.Scale(
        wind_row,
        from_=0,
        to=45,
        orient="horizontal",
        bg=BG_CARD,
        fg=TEXT_PRIMARY,
        troughcolor=BG_CARD_ALT,
        highlightthickness=0,
        length=360,
    )
    wind_scale.set(int(round(loc["wind_mph"])))
    wind_scale.pack(side="left", padx=(0, 8))

    # Visibility Slider
    vis_row = tk.Frame(sim_card, bg=BG_CARD)
    vis_row.pack(fill="x", pady=(0, 8))
    tk.Label(vis_row, text="Visibility (miles):", font=("Helvetica", 9, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD, width=18, anchor="w").pack(side="left")
    vis_scale = tk.Scale(
        vis_row,
        from_=0.5,
        to=10.0,
        resolution=0.5,
        orient="horizontal",
        bg=BG_CARD,
        fg=TEXT_PRIMARY,
        troughcolor=BG_CARD_ALT,
        highlightthickness=0,
        length=360,
    )
    vis_scale.set(loc["visibility_mi"])
    vis_scale.pack(side="left", padx=(0, 8))

    def apply_manual_values():
        loc["temp_f"] = float(temp_scale.get())
        loc["feels_like_f"] = round(loc["temp_f"] - (loc["wind_mph"] * 0.45), 1)
        loc["wind_mph"] = float(wind_scale.get())
        loc["gust_mph"] = round(loc["wind_mph"] + 6.0, 1)
        loc["visibility_mi"] = float(vis_scale.get())
        loc["surface_temp_f"] = round(loc["temp_f"] - 1.0, 1)
        app_state["last_updated"] = datetime.now().strftime("%I:%M:%S %p")
        app_state["active_tab"] = "OVERVIEW"
        render_active_view()

    tk.Button(
        sim_card,
        text="APPLY & VIEW OVERVIEW",
        font=("Helvetica", 9, "bold"),
        fg="#FFFFFF",
        bg=TOYOTA_RED,
        activebackground=TOYOTA_RED_DARK,
        activeforeground="#FFFFFF",
        relief="flat",
        padx=14,
        pady=5,
        cursor="hand2",
        command=apply_manual_values,
    ).pack(anchor="w")


# ==============================================================================
# MASTER RENDER FUNCTION
# ==============================================================================
def render_active_view():
    loc = get_current_location()
    use_f = app_state["use_fahrenheit"]

    # Update header controls & badges
    loc_cycle_btn.config(text=f"{loc['name'].split(',')[0].upper()} ▸")
    unit_toggle_btn.config(text="°F" if use_f else "°C")
    auto_btn.config(
        text="AUTO: ON" if app_state["auto_refresh"] else "AUTO: OFF",
        fg=GREEN_OK if app_state["auto_refresh"] else TEXT_MUTED,
    )
    updated_status_lbl.config(text=f"Updated {app_state['last_updated']}")

    # Highlight active tab button
    for key, btn in tab_buttons.items():
        if key == app_state["active_tab"]:
            btn.config(bg=TOYOTA_RED, fg="#FFFFFF", highlightbackground=TOYOTA_RED)
        else:
            btn.config(bg=BG_CARD, fg=TEXT_PRIMARY, highlightbackground=BORDER_SUBTLE)

    # Update alert banner
    alert_info = compute_alert_message(loc)
    alert_frame.pack_forget()
    if alert_info is not None:
        bg_c, border_c, msg = alert_info
        alert_frame.config(bg=bg_c, highlightbackground=border_c)
        alert_text_lbl.config(text=msg, bg=bg_c)
        alert_frame.pack(fill="x", pady=(0, 6), before=body_frame)

    # Rebuild body frame for selected tab
    for widget in body_frame.winfo_children():
        widget.destroy()

    current_tab = app_state["active_tab"]
    if current_tab == "ROAD_4WD":
        build_road_4wd_tab(body_frame, loc)
    elif current_tab == "SIMULATOR":
        build_simulator_tab(body_frame, loc)
    else:
        build_overview_tab(body_frame, loc)


# Initial render
root.after(50, render_active_view)
root.mainloop()