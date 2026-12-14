from datetime import datetime
import random
import tkinter as tk

VERSION = "v1.3"

# Initialize main window
root = tk.Tk()
root.title(f"1999 Toyota 4Runner - Diagnostics ({VERSION})")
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

# Vehicle diagnostic state (simulated sensor readings)
diag_data = {
    "coolant_f": 192,
    "battery_v": 14.1,
    "rpm": 780,
    "dtc_codes": ["No Active Codes"],
    "last_updated": datetime.now().strftime("%I:%M:%S %p"),
}


def get_coolant_status(temp_f: int) -> tuple[str, str]:
    if temp_f >= 225:
        return RED_LOW, "OVERHEATING"
    if temp_f >= 208:
        return AMBER_WARN, "WARM"
    return GREEN_OK, "NORMAL"


def get_battery_status(volts: float) -> tuple[str, str]:
    if volts < 12.2 or volts > 14.8:
        return RED_LOW, "OUT OF RANGE"
    if volts < 13.5:
        return AMBER_WARN, "LOW CHARGE"
    return GREEN_OK, "CHARGING OK"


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
    text=f"1999 TOYOTA 4RUNNER  •  DIAGNOSTICS {VERSION.upper()}",
    font=("Helvetica", 10, "bold"),
    fg=TOYOTA_RED,
    bg=BG_MAIN,
).pack(anchor="w")

tk.Label(
    header_left,
    text="ENGINE & SYSTEM DIAGNOSTICS",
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
    text="● SYSTEM READY",
    font=("Helvetica", 10, "bold"),
    fg=GREEN_OK,
    bg=BG_CARD,
    padx=12,
    pady=4,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
status_badge.pack(anchor="e")

# --- Optional Alert Banner ---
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

# --- Top Row: Coolant, Battery, and Engine RPM ---
top_grid = tk.Frame(container, bg=BG_MAIN)
top_grid.pack(fill="x", pady=(0, 10))
top_grid.columnconfigure(0, weight=1, uniform="diag_cols")
top_grid.columnconfigure(1, weight=1, uniform="diag_cols")
top_grid.columnconfigure(2, weight=1, uniform="diag_cols")

# Card 1: Coolant Temp
coolant_card = tk.Frame(
    top_grid,
    bg=BG_CARD,
    padx=16,
    pady=14,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
coolant_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

tk.Label(
    coolant_card,
    text="COOLANT TEMP",
    font=("Helvetica", 9, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
).pack(anchor="w")

coolant_val_label = tk.Label(
    coolant_card,
    text="192 °F",
    font=("Helvetica", 20, "bold"),
    fg=GREEN_OK,
    bg=BG_CARD,
)
coolant_val_label.pack(anchor="w", pady=(6, 2))

coolant_sub_label = tk.Label(
    coolant_card,
    text="NORMAL",
    font=("Helvetica", 9, "bold"),
    fg=GREEN_OK,
    bg=BG_CARD,
)
coolant_sub_label.pack(anchor="w")

# Card 2: Battery Voltage
battery_card = tk.Frame(
    top_grid,
    bg=BG_CARD,
    padx=16,
    pady=14,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
battery_card.grid(row=0, column=1, sticky="nsew", padx=6)

tk.Label(
    battery_card,
    text="BATTERY / ALTERNATOR",
    font=("Helvetica", 9, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
).pack(anchor="w")

battery_val_label = tk.Label(
    battery_card,
    text="14.1 V",
    font=("Helvetica", 20, "bold"),
    fg=GREEN_OK,
    bg=BG_CARD,
)
battery_val_label.pack(anchor="w", pady=(6, 2))

battery_sub_label = tk.Label(
    battery_card,
    text="CHARGING OK",
    font=("Helvetica", 9, "bold"),
    fg=GREEN_OK,
    bg=BG_CARD,
)
battery_sub_label.pack(anchor="w")

# Card 3: Engine RPM
rpm_card = tk.Frame(
    top_grid,
    bg=BG_CARD,
    padx=16,
    pady=14,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
rpm_card.grid(row=0, column=2, sticky="nsew", padx=(6, 0))

tk.Label(
    rpm_card,
    text="ENGINE SPEED",
    font=("Helvetica", 9, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
).pack(anchor="w")

rpm_val_label = tk.Label(
    rpm_card,
    text="780 RPM",
    font=("Helvetica", 20, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD,
)
rpm_val_label.pack(anchor="w", pady=(6, 2))

rpm_sub_label = tk.Label(
    rpm_card,
    text="IDLE / CRUISE",
    font=("Helvetica", 9, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
)
rpm_sub_label.pack(anchor="w")

# --- Trouble Codes Card ---
dtc_card = tk.Frame(
    container,
    bg=BG_CARD_ALT,
    padx=18,
    pady=14,
    highlightbackground=ACCENT_BLUE,
    highlightthickness=1,
)
dtc_card.pack(fill="x", pady=(0, 10))

dtc_header = tk.Frame(dtc_card, bg=BG_CARD_ALT)
dtc_header.pack(fill="x")

tk.Label(
    dtc_header,
    text="OBD-II TROUBLE CODES (DTC)",
    font=("Helvetica", 9, "bold"),
    fg=ACCENT_BLUE,
    bg=BG_CARD_ALT,
).pack(side="left")


def clear_codes():
    diag_data["dtc_codes"] = ["No Active Codes"]
    diag_data["last_updated"] = datetime.now().strftime("%I:%M:%S %p")
    refresh_display()


clear_btn = tk.Button(
    dtc_header,
    text="CLEAR CODES",
    font=("Helvetica", 8, "bold"),
    bg=BG_CARD,
    fg=ACCENT_BLUE,
    activebackground=BORDER_SUBTLE,
    activeforeground=TEXT_PRIMARY,
    relief="flat",
    padx=8,
    pady=2,
    cursor="hand2",
    command=clear_codes,
)
clear_btn.pack(side="right")

dtc_val_label = tk.Label(
    dtc_card,
    text="No Active Codes",
    font=("Helvetica", 14, "bold"),
    fg=GREEN_OK,
    bg=BG_CARD_ALT,
    anchor="w",
    justify="left",
)
dtc_val_label.pack(anchor="w", pady=(6, 0))


def update_alert_banner(coolant: int, volts: float, has_faults: bool):
    alert_banner.pack_forget()
    if coolant >= 225 or volts < 12.2 or volts > 14.8:
        alert_banner.config(bg="#2A1215", highlightbackground=RED_LOW)
        alert_label.config(
            text="⚠ CRITICAL SENSOR ALERT: Check coolant temperature and charging voltage immediately.",
            bg="#2A1215",
            fg="#FCA5A5",
        )
        alert_banner.pack(fill="x", pady=(0, 8), before=top_grid)
    elif coolant >= 208 or volts < 13.5 or has_faults:
        alert_banner.config(bg="#291E0B", highlightbackground=AMBER_WARN)
        alert_label.config(
            text="⚡ DIAGNOSTIC NOTICE: Elevated reading or active trouble code detected.",
            bg="#291E0B",
            fg="#FDE68A",
        )
        alert_banner.pack(fill="x", pady=(0, 8), before=top_grid)


def refresh_display():
    coolant = int(diag_data["coolant_f"])
    volts = float(diag_data["battery_v"])
    rpm = int(diag_data["rpm"])
    codes = diag_data["dtc_codes"]

    coolant_color, coolant_state = get_coolant_status(coolant)
    battery_color, battery_state = get_battery_status(volts)
    rpm_state = "IDLE" if rpm <= 950 else ("CRUISE" if rpm <= 2400 else "HIGH RPM")

    coolant_val_label.config(text=f"{coolant} °F", fg=coolant_color)
    coolant_sub_label.config(text=coolant_state, fg=coolant_color)

    battery_val_label.config(text=f"{volts:.1f} V", fg=battery_color)
    battery_sub_label.config(text=battery_state, fg=battery_color)

    rpm_val_label.config(text=f"{rpm} RPM")
    rpm_sub_label.config(text=rpm_state)

    has_faults = not (len(codes) == 1 and codes[0] == "No Active Codes")
    dtc_val_label.config(
        text="  •  ".join(codes),
        fg=AMBER_WARN if has_faults else GREEN_OK,
    )

    any_warning = (
        has_faults
        or coolant >= 208
        or volts < 13.5
        or volts > 14.8
    )
    status_badge.config(
        text="● CHECK ALERT" if any_warning else "● SYSTEM READY",
        fg=AMBER_WARN if any_warning else GREEN_OK,
    )
    updated_label.config(text=f"Scanned {diag_data['last_updated']}")
    update_alert_banner(coolant, volts, has_faults)


def simulate_diag_refresh():
    # Replace this block with real OBD-II / sensor reads
    diag_data["coolant_f"] = max(175, min(230, diag_data["coolant_f"] + random.randint(-3, 5)))
    diag_data["battery_v"] = round(
        max(11.8, min(15.0, diag_data["battery_v"] + random.uniform(-0.3, 0.3))), 1
    )
    diag_data["rpm"] = max(650, min(3400, diag_data["rpm"] + random.choice([-150, -50, 0, 100, 350])))
    diag_data["dtc_codes"] = random.choice([
        ["No Active Codes"],
        ["No Active Codes"],
        ["P0171 (System Too Lean)"],
        ["P0300 (Random Misfire)", "P0115 (ECT Sensor)"],
    ])
    diag_data["last_updated"] = datetime.now().strftime("%I:%M:%S %p")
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
    text="SCAN SENSORS",
    font=("Helvetica", 11, "bold"),
    bg=TOYOTA_RED,
    fg="#FFFFFF",
    activebackground=TOYOTA_RED_DARK,
    activeforeground="#FFFFFF",
    relief="flat",
    padx=18,
    pady=8,
    cursor="hand2",
    command=simulate_diag_refresh,
)
refresh_btn.pack(side="right")

refresh_display()
root.mainloop()