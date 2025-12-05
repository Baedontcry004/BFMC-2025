import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class UAVControlApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("UAV Control Panel")
        self.geometry("900x500")
        self.resizable(False, False)

        # ===== STATE =====
        self.connected = False
        self.armed = False
        self.in_air = False

        # ===== LAYOUT =====
        self.create_styles()
        self.create_connection_frame()
        self.create_basic_control_frame()
        self.create_attitude_frame()
        self.create_console_frame()

        self.bind_shortcuts()

    # ================== UI BUILDERS ==================
    def create_styles(self):
        style = ttk.Style(self)
        style.configure("TButton", padding=5, font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 14, "bold"))
        style.configure("Section.TLabelframe.Label", font=("Segoe UI", 11, "bold"))

    def create_connection_frame(self):
        frame = ttk.LabelFrame(self, text="Connection", style="Section.TLabelframe")
        frame.place(x=10, y=10, width=260, height=120)

        ttk.Label(frame, text="Port / Address:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_address = ttk.Entry(frame)
        self.entry_address.insert(0, "udp:127.0.0.1:14550")  # ví dụ MAVLink
        self.entry_address.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(frame, text="Baud / Mode:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.entry_baud = ttk.Entry(frame)
        self.entry_baud.insert(0, "57600")
        self.entry_baud.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        frame.columnconfigure(1, weight=1)

        btn_connect = ttk.Button(frame, text="Connect", command=self.toggle_connection)
        btn_connect.grid(row=2, column=0, padx=5, pady=8, sticky="ew")

        btn_quit = ttk.Button(frame, text="Quit", command=self.on_quit)
        btn_quit.grid(row=2, column=1, padx=5, pady=8, sticky="ew")

    def create_basic_control_frame(self):
        frame = ttk.LabelFrame(self, text="Basic Flight Control", style="Section.TLabelframe")
        frame.place(x=10, y=140, width=260, height=200)

        self.btn_arm = ttk.Button(frame, text="Arm", command=self.toggle_arm)
        self.btn_arm.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        self.btn_takeoff = ttk.Button(frame, text="Takeoff", command=self.takeoff, state="disabled")
        self.btn_takeoff.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        self.btn_land = ttk.Button(frame, text="Land", command=self.land, state="disabled")
        self.btn_land.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

        self.btn_rtl = ttk.Button(frame, text="RTL (Return Home)", command=self.rtl, state="disabled")
        self.btn_rtl.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(frame, text="Target Altitude (m):").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.altitude_var = tk.DoubleVar(value=10.0)
        spin_alt = ttk.Spinbox(frame, from_=1.0, to=100.0, textvariable=self.altitude_var, increment=1.0, width=7)
        spin_alt.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)

        # Status
        self.label_status = ttk.Label(frame, text="Status: DISCONNECTED", foreground="red")
        self.label_status.grid(row=3, column=0, columnspan=2, padx=5, pady=8, sticky="w")

    def create_attitude_frame(self):
        frame = ttk.LabelFrame(self, text="Manual Attitude / Velocity", style="Section.TLabelframe")
        frame.place(x=280, y=10, width=300, height=330)

        # Throttle
        ttk.Label(frame, text="Throttle (%)").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.throttle_var = tk.DoubleVar(value=0)
        throttle_scale = ttk.Scale(
            frame, from_=100, to=0, variable=self.throttle_var, command=self.on_throttle_change
        )
        throttle_scale.grid(row=1, column=0, padx=5, pady=5, sticky="ns")

        # Pitch / Roll / Yaw sliders
        sub = ttk.Frame(frame)
        sub.grid(row=0, column=1, rowspan=3, padx=10, pady=5, sticky="nsew")

        ttk.Label(sub, text="Pitch (°)").grid(row=0, column=0, sticky="w")
        self.pitch_var = tk.DoubleVar(value=0)
        pitch_scale = ttk.Scale(sub, from_=30, to=-30, variable=self.pitch_var, command=self.on_attitude_change)
        pitch_scale.grid(row=1, column=0, padx=5, pady=3, sticky="ew")

        ttk.Label(sub, text="Roll (°)").grid(row=2, column=0, sticky="w")
        self.roll_var = tk.DoubleVar(value=0)
        roll_scale = ttk.Scale(sub, from_=30, to=-30, variable=self.roll_var, command=self.on_attitude_change)
        roll_scale.grid(row=3, column=0, padx=5, pady=3, sticky="ew")

        ttk.Label(sub, text="Yaw Rate (°/s)").grid(row=4, column=0, sticky="w")
        self.yaw_var = tk.DoubleVar(value=0)
        yaw_scale = ttk.Scale(sub, from_=60, to=-60, variable=self.yaw_var, command=self.on_attitude_change)
        yaw_scale.grid(row=5, column=0, padx=5, pady=3, sticky="ew")

        sub.columnconfigure(0, weight=1)

        # Center button
        btn_center = ttk.Button(frame, text="Center (0,0,0)", command=self.reset_attitude)
        btn_center.grid(row=3, column=0, columnspan=2, padx=5, pady=10, sticky="ew")

        # Hint keyboard
        hint = (
            "Keyboard:\n"
            "W/S: Pitch\n"
            "A/D: Roll\n"
            "Q/E: Yaw\n"
            "PageUp/Down: Throttle"
        )
        ttk.Label(frame, text=hint, justify="left").grid(row=4, column=0, columnspan=2, padx=5, pady=5, sticky="w")

        frame.rowconfigure(2, weight=1)
        frame.columnconfigure(1, weight=1)

    def create_console_frame(self):
        frame = ttk.LabelFrame(self, text="Console / Telemetry (mock)", style="Section.TLabelframe")
        frame.place(x=590, y=10, width=300, height=330)

        self.text_console = tk.Text(frame, height=15, state="disabled", font=("Consolas", 9))
        self.text_console.pack(fill="both", expand=True, padx=5, pady=5)

        btn_clear = ttk.Button(frame, text="Clear", command=self.clear_console)
        btn_clear.pack(padx=5, pady=5, anchor="e")

    # ================== LOGIC ==================
    def bind_shortcuts(self):
        # attitude controls
        self.bind("<w>", lambda e: self.adjust_pitch(2))
        self.bind("<s>", lambda e: self.adjust_pitch(-2))
        self.bind("<a>", lambda e: self.adjust_roll(-2))
        self.bind("<d>", lambda e: self.adjust_roll(2))
        self.bind("<q>", lambda e: self.adjust_yaw(-5))
        self.bind("<e>", lambda e: self.adjust_yaw(5))
        self.bind("<Prior>", lambda e: self.adjust_throttle(5))     # PageUp
        self.bind("<Next>", lambda e: self.adjust_throttle(-5))     # PageDown

        # basic control
        self.bind("<F1>", lambda e: self.toggle_arm())
        self.bind("<F2>", lambda e: self.takeoff())
        self.bind("<F3>", lambda e: self.land())
        self.bind("<F4>", lambda e: self.rtl())

    def toggle_connection(self):
        if not self.connected:
            address = self.entry_address.get()
            baud = self.entry_baud.get()
            # TẠM THỜI: giả lập kết nối, sau này m gắn code MAVLink/ROS2 vào đây
            self.connected = True
            self.log(f"[INFO] Connected to {address} @ {baud}")
            self.label_status.configure(text="Status: CONNECTED", foreground="green")
        else:
            self.connected = False
            self.armed = False
            self.in_air = False
            self.log("[INFO] Disconnected")
            self.label_status.configure(text="Status: DISCONNECTED", foreground="red")
            self.update_buttons_state()

    def toggle_arm(self):
        if not self.connected:
            self.warn("Not connected to UAV.")
            return

        self.armed = not self.armed
        state = "ARMED" if self.armed else "DISARMED"
        self.btn_arm.configure(text="Disarm" if self.armed else "Arm")
        self.log(f"[CMD] {state}")

        if self.armed:
            self.btn_takeoff.configure(state="normal")
        else:
            self.in_air = False
            self.btn_takeoff.configure(state="disabled")
            self.btn_land.configure(state="disabled")
            self.btn_rtl.configure(state="disabled")

        self.update_buttons_state()

    def takeoff(self):
        if not self.connected:
            self.warn("Not connected to UAV.")
            return
        if not self.armed:
            self.warn("UAV not armed.")
            return
        if self.in_air:
            self.warn("Already in air.")
            return

        alt = self.altitude_var.get()
        self.in_air = True
        self.log(f"[CMD] TAKEOFF to {alt:.1f} m")
        self.btn_land.configure(state="normal")
        self.btn_rtl.configure(state="normal")
        self.update_buttons_state()

    def land(self):
        if not self.connected:
            self.warn("Not connected to UAV.")
            return
        if not self.in_air:
            self.warn("UAV already on ground.")
            return

        self.in_air = False
        self.log("[CMD] LAND")
        self.btn_land.configure(state="disabled")
        self.btn_rtl.configure(state="disabled")
        self.update_buttons_state()

    def rtl(self):
        if not self.connected:
            self.warn("Not connected to UAV.")
            return
        if not self.in_air:
            self.warn("UAV not in air.")
            return

        self.log("[CMD] RTL (Return To Launch)")
        # ở đây thực tế sẽ gửi lệnh RTL

    def on_throttle_change(self, _value):
        self.log_status_line()

    def on_attitude_change(self, _value):
        self.log_status_line()

    def reset_attitude(self):
        self.pitch_var.set(0)
        self.roll_var.set(0)
        self.yaw_var.set(0)
        self.log("[INFO] Attitude reset to 0,0,0")

    def adjust_pitch(self, delta):
        self.pitch_var.set(max(-30, min(30, self.pitch_var.get() + delta)))
        self.log_status_line()

    def adjust_roll(self, delta):
        self.roll_var.set(max(-30, min(30, self.roll_var.get() + delta)))
        self.log_status_line()

    def adjust_yaw(self, delta):
        self.yaw_var.set(max(-60, min(60, self.yaw_var.get() + delta)))
        self.log_status_line()

    def adjust_throttle(self, delta):
        self.throttle_var.set(max(0, min(100, self.throttle_var.get() + delta)))
        self.log_status_line()

    def log_status_line(self):
        msg = (
            f"[MANUAL] Thr={self.throttle_var.get():5.1f}% | "
            f"Pitch={self.pitch_var.get():5.1f}° | "
            f"Roll={self.roll_var.get():5.1f}° | "
            f"YawRate={self.yaw_var.get():5.1f}°/s"
        )
        self.log(msg, timestamp=False)

    def update_buttons_state(self):
        if not self.connected:
            self.btn_arm.configure(state="disabled")
            self.btn_takeoff.configure(state="disabled")
            self.btn_land.configure(state="disabled")
            self.btn_rtl.configure(state="disabled")
        else:
            self.btn_arm.configure(state="normal")
            if self.armed and not self.in_air:
                self.btn_takeoff.configure(state="normal")
            if self.in_air:
                self.btn_land.configure(state="normal")
                self.btn_rtl.configure(state="normal")

    # ================== UTILS ==================
    def log(self, message: str, timestamp: bool = True):
        self.text_console.configure(state="normal")
        if timestamp:
            now = datetime.now().strftime("%H:%M:%S")
            self.text_console.insert("end", f"[{now}] {message}\n")
        else:
            self.text_console.insert("end", f"{message}\n")
        self.text_console.see("end")
        self.text_console.configure(state="disabled")

    def clear_console(self):
        self.text_console.configure(state="normal")
        self.text_console.delete("1.0", "end")
        self.text_console.configure(state="disabled")

    def warn(self, msg):
        messagebox.showwarning("Warning", msg)
        self.log(f"[WARN] {msg}")

    def on_quit(self):
        self.destroy()


if __name__ == "__main__":
    app = UAVControlApp()
    app.mainloop()
