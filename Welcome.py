from datetime import datetime
import tkinter as tk

# Initialize main window
root = tk.Tk()
root.title("1999 Toyota 4Runner - Infotainment")
root.geometry("800x480")
root.configure(bg="#141417")  # Deep carbon-gray background

# Global variables
driver_name = "Driver"
name_entry = None


# Safe clock updater
def update_clock(label):
    if label.winfo_exists():
        current_time = datetime.now().strftime("%I:%M %p  •  %A, %B %d")
        label.config(text=current_time)
        root.after(1000, lambda: update_clock(label))


# Function to show the Main Dashboard
def show_dashboard():
    global driver_name, name_entry

    entered_text = name_entry.get().strip()
    if entered_text:
        driver_name = entered_text

    for widget in root.winfo_children():
        widget.destroy()

    # Bold Toyota Red Top & Bottom Accent Bars
    top_bar = tk.Frame(root, bg="#EB0A1E", height=8)
    top_bar.pack(fill="x", side="top")

    bottom_bar = tk.Frame(root, bg="#EB0A1E", height=4)
    bottom_bar.pack(fill="x", side="bottom")

    # Main Container
    main_frame = tk.Frame(root, bg="#141417")
    main_frame.pack(expand=True, fill="both", padx=60, pady=35)

    # Personalized Header
    dash_title = tk.Label(
        main_frame,
        text=f"🏔️ Welcome back, {driver_name}",
        font=("Helvetica", 26, "bold"),
        fg="#FFFFFF",
        bg="#141417",
        anchor="w",
    )
    dash_title.pack(anchor="w", pady=(0, 4))

    vehicle_sub = tk.Label(
        main_frame,
        text="1999 TOYOTA 4RUNNER  •  3RD GEN SYSTEM ONLINE",
        font=("Helvetica", 12, "bold"),
        fg="#EB0A1E",  # Red sub-header
        bg="#141417",
        anchor="w",
    )
    vehicle_sub.pack(anchor="w", pady=(0, 24))

    # Dashboard Status Card with Red Border
    card = tk.Frame(
        main_frame,
        bg="#1E1E24",
        padx=24,
        pady=18,
        highlightbackground="#EB0A1E",
        highlightthickness=1,
    )
    card.pack(fill="x", pady=(0, 24))

    dash_status = tk.Label(
        card,
        text="🟢 All Systems Normal  •  4WD Ready  •  Climate Active",
        font=("Helvetica", 14, "bold"),
        fg="#4ADE80",
        bg="#1E1E24",
        anchor="w",
    )
    dash_status.pack(anchor="w", pady=(0, 6))

    dash_clock = tk.Label(
        card, font=("Helvetica", 12), fg="#A1A1AA", bg="#1E1E24", anchor="w"
    )
    dash_clock.pack(anchor="w")
    update_clock(dash_clock)

    # Return Button with Red Accent Border
    back_btn = tk.Button(
        main_frame,
        text="🔒 Lock & Switch Profile",
        font=("Helvetica", 12, "bold"),
        bg="#27272F",
        fg="#FFFFFF",
        activebackground="#EB0A1E",
        activeforeground="white",
        padx=20,
        pady=10,
        relief="flat",
        highlightbackground="#EB0A1E",
        highlightthickness=1,
        cursor="hand2",
        command=show_welcome,
    )
    back_btn.pack(anchor="w")


# Function to show the Welcome Screen
def show_welcome():
    global name_entry

    for widget in root.winfo_children():
        widget.destroy()

    # Bold Toyota Red Top & Bottom Accent Bars
    top_bar = tk.Frame(root, bg="#EB0A1E", height=8)
    top_bar.pack(fill="x", side="top")

    bottom_bar = tk.Frame(root, bg="#EB0A1E", height=4)
    bottom_bar.pack(fill="x", side="bottom")

    # Main Container
    main_frame = tk.Frame(root, bg="#141417")
    main_frame.pack(expand=True, fill="both", padx=60, pady=25)

    # Header section
    title_label = tk.Label(
        main_frame,
        text="🚙 1999 Toyota 4Runner",
        font=("Helvetica", 24, "bold"),
        fg="#FFFFFF",
        bg="#141417",
        anchor="w",
    )
    title_label.pack(anchor="w", pady=(0, 2))

    subtitle_label = tk.Label(
        main_frame,
        text="DRIVER & PASSENGER WELCOME CONSOLE",
        font=("Helvetica", 11, "bold"),
        fg="#EB0A1E",  # Red sub-header
        bg="#141417",
        anchor="w",
    )
    subtitle_label.pack(anchor="w", pady=(0, 14))

    # Friendly Safety Reminder Card
    seatbelt_card = tk.Frame(
        main_frame,
        bg="#1E1E24",
        padx=18,
        pady=10,
        highlightbackground="#38BDF8",
        highlightthickness=1,
    )
    seatbelt_card.pack(fill="x", pady=(0, 16))

    seatbelt_label = tk.Label(
        seatbelt_card,
        text="🛡️ Friendly Reminder: Please buckle up for a safe ride.",
        font=("Helvetica", 11, "bold"),
        fg="#38BDF8",
        bg="#1E1E24",
        anchor="w",
    )
    seatbelt_label.pack(anchor="w")

    # Input Container Box with Red Border
    input_card = tk.Frame(
        main_frame,
        bg="#1E1E24",
        padx=20,
        pady=14,
        highlightbackground="#EB0A1E",
        highlightthickness=1,
    )
    input_card.pack(fill="x", pady=(0, 16))

    prompt_label = tk.Label(
        input_card,
        text="Enter Driver Name:",
        font=("Helvetica", 12, "bold"),
        fg="#FFFFFF",
        bg="#1E1E24",
        anchor="w",
    )
    prompt_label.pack(anchor="w", pady=(0, 6))

    name_entry = tk.Entry(
        input_card,
        font=("Helvetica", 14),
        bg="#27272F",
        fg="#FFFFFF",
        insertbackground="#EB0A1E",  # Red typing cursor
        relief="flat",
        highlightbackground="#3F3F46",
        highlightthickness=1,
    )
    name_entry.pack(fill="x", ipady=6, pady=(0, 6))

    if driver_name != "Driver":
        name_entry.insert(0, driver_name)

    # Bottom bar layout (Clock on left, Start button on right)
    bottom_frame = tk.Frame(main_frame, bg="#141417")
    bottom_frame.pack(fill="x", pady=(2, 0))

    time_label = tk.Label(
        bottom_frame, font=("Helvetica", 11), fg="#A1A1AA", bg="#141417"
    )
    time_label.pack(side="left")
    update_clock(time_label)

    # Toyota Red "Start Driving" Button
    start_btn = tk.Button(
        bottom_frame,
        text="🚀 Start Driving",
        font=("Helvetica", 13, "bold"),
        bg="#EB0A1E",
        fg="white",
        activebackground="#B91C1C",
        activeforeground="white",
        padx=24,
        pady=8,
        relief="flat",
        cursor="hand2",
        command=show_dashboard,
    )
    start_btn.pack(side="right")


# Start on welcome screen
show_welcome()

# Run main application loop
root.mainloop()