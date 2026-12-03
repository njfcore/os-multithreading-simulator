import tkinter as tk
from tkinter import ttk, messagebox

import queue
import threading
import time

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from distribution import distribute_orders
from simulation import run_simulation


class Dashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("OS Multithreading Simulator")
        self.root.geometry("1200x920")
        self.root.minsize(1000, 760)
        self.root.configure(bg="#111827")

        self.colors = {
            "background": "#111827",
            "panel": "#1F2937",
            "panel_light": "#273449",
            "primary": "#3B82F6",
            "success": "#10B981",
            "danger": "#EF4444",
            "text": "#F9FAFB",
            "muted": "#9CA3AF",
            "border": "#374151",
            "chart_bar": "#3B82F6",
        }

        # Shared state and worker-to-GUI communication.
        self.events = queue.Queue()
        self.running = False
        self.start_time = None
        self.stop_event = None
        self.thread_status = {}
        self.current_total_orders = 0
        self.current_thread_count = 0

        self.setup_window_layout()
        self.setup_styles()

        self.create_header()
        self.create_statistics()
        self.create_controls()
        self.create_thread_table()
        self.create_performance_chart()
        self.create_log()

        self.root.after(100, self.process_events)

    # ---------------------------------------------------------
    # Window and styles
    # ---------------------------------------------------------

    def setup_window_layout(self):
        """Reserve a visible area for the table, chart, and log."""
        self.root.grid_columnconfigure(0, weight=1)

        self.root.grid_rowconfigure(0, weight=0)
        self.root.grid_rowconfigure(1, weight=0)
        self.root.grid_rowconfigure(2, weight=0)
        self.root.grid_rowconfigure(3, weight=3, minsize=190)
        self.root.grid_rowconfigure(4, weight=2, minsize=180)
        self.root.grid_rowconfigure(5, weight=1, minsize=105)

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=self.colors["panel"],
            foreground=self.colors["text"],
            fieldbackground=self.colors["panel"],
            rowheight=29,
            borderwidth=0,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Treeview.Heading",
            background=self.colors["panel_light"],
            foreground=self.colors["text"],
            font=("Segoe UI", 9, "bold"),
            relief="flat",
        )
        style.map(
            "Treeview",
            background=[("selected", self.colors["primary"])],
            foreground=[("selected", "white")],
        )
        style.configure(
            "Horizontal.TProgressbar",
            troughcolor=self.colors["panel_light"],
            background=self.colors["primary"],
            thickness=13,
            borderwidth=0,
        )

    # ---------------------------------------------------------
    # Header
    # ---------------------------------------------------------

    def create_header(self):
        header = tk.Frame(self.root, bg=self.colors["background"])
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(14, 7))

        tk.Label(
            header,
            text="OS Multithreading Simulator",
            bg=self.colors["background"],
            fg=self.colors["text"],
            font=("Segoe UI", 21, "bold"),
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Online Store Order Processing",
            bg=self.colors["background"],
            fg=self.colors["muted"],
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(2, 0))

    # ---------------------------------------------------------
    # Statistics and overall progress
    # ---------------------------------------------------------

    def create_statistics(self):
        section = tk.Frame(self.root, bg=self.colors["background"])
        section.grid(row=1, column=0, sticky="ew", padx=20, pady=5)
        section.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.total_orders_value = self.create_stat_card(
            section, 0, "Total Orders", "100"
        )
        self.threads_value = self.create_stat_card(
            section, 1, "Active Threads", "0"
        )
        self.completed_value = self.create_stat_card(
            section, 2, "Completed Orders", "0 / 100"
        )
        self.elapsed_value = self.create_stat_card(
            section, 3, "Elapsed Time", "0.00 s"
        )

        progress_frame = tk.Frame(
            section,
            bg=self.colors["background"]
        )
        progress_frame.grid(
            row=1, column=0, columnspan=4,
            sticky="ew", padx=5, pady=(8, 2)
        )

        progress_header = tk.Frame(
            progress_frame,
            bg=self.colors["background"]
        )
        progress_header.pack(fill="x", pady=(0, 5))

        tk.Label(
            progress_header,
            text="Overall Progress",
            bg=self.colors["background"],
            fg=self.colors["text"],
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")

        self.progress_percentage = tk.Label(
            progress_header,
            text="0%",
            bg=self.colors["background"],
            fg=self.colors["primary"],
            font=("Segoe UI", 10, "bold"),
        )
        self.progress_percentage.pack(side="right")

        self.progress_bar = ttk.Progressbar(
            progress_frame,
            orient="horizontal",
            mode="determinate",
            maximum=100,
            value=0,
        )
        self.progress_bar.pack(fill="x")

    def create_stat_card(self, parent, column, title, value):
        card = tk.Frame(
            parent,
            bg=self.colors["panel"],
            padx=12,
            pady=9,
        )
        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=5,
            pady=3,
        )

        tk.Label(
            card,
            text=title,
            bg=self.colors["panel"],
            fg=self.colors["muted"],
            font=("Segoe UI", 9),
        ).pack(anchor="w")

        value_label = tk.Label(
            card,
            text=value,
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Segoe UI", 17, "bold"),
        )
        value_label.pack(anchor="w", pady=(4, 0))
        return value_label

    # ---------------------------------------------------------
    # Controls
    # ---------------------------------------------------------

    def create_controls(self):
        controls = tk.Frame(
            self.root,
            bg=self.colors["panel"],
            padx=12,
            pady=10,
        )
        controls.grid(
            row=2, column=0, sticky="ew",
            padx=24, pady=7
        )

        tk.Label(
            controls,
            text="Orders:",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(0, 7))

        self.orders_input = tk.Spinbox(
            controls,
            from_=1,
            to=10000,
            width=8,
            font=("Segoe UI", 10),
        )
        self.orders_input.delete(0, "end")
        self.orders_input.insert(0, "100")
        self.orders_input.pack(side="left", padx=(0, 16))

        tk.Label(
            controls,
            text="Threads:",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(0, 7))

        self.threads_input = tk.Spinbox(
            controls,
            from_=1,
            to=150,
            width=8,
            font=("Segoe UI", 10),
        )
        self.threads_input.delete(0, "end")
        self.threads_input.insert(0, "10")
        self.threads_input.pack(side="left", padx=(0, 16))

        self.start_button = tk.Button(
            controls,
            text="Start Simulation",
            bg=self.colors["success"],
            fg="white",
            activebackground="#059669",
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=15,
            pady=7,
            cursor="hand2",
            command=self.start_simulation,
        )
        self.start_button.pack(side="left", padx=4)

        self.stop_button = tk.Button(
            controls,
            text="Stop Simulation",
            bg=self.colors["danger"],
            fg="white",
            activebackground="#DC2626",
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=15,
            pady=7,
            cursor="hand2",
            state="disabled",
            command=self.stop_simulation,
        )
        self.stop_button.pack(side="left", padx=4)

    # ---------------------------------------------------------
    # Thread table
    # ---------------------------------------------------------

    def create_thread_table(self):
        container = tk.Frame(
            self.root,
            bg=self.colors["background"],
        )
        container.grid(
            row=3, column=0, sticky="nsew",
            padx=24, pady=(5, 7)
        )
        container.grid_rowconfigure(1, weight=1)
        container.grid_columnconfigure(0, weight=1)

        tk.Label(
            container,
            text="Thread Monitoring",
            bg=self.colors["background"],
            fg=self.colors["text"],
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 6))

        table_frame = tk.Frame(
            container,
            bg=self.colors["panel"],
        )
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        columns = (
            "thread_id",
            "orders",
            "completed",
            "progress",
            "status",
            "execution_time",
        )

        self.thread_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=7,
        )

        headings = {
            "thread_id": "Thread ID",
            "orders": "Orders",
            "completed": "Completed",
            "progress": "Progress",
            "status": "Status",
            "execution_time": "Execution Time",
        }
        widths = {
            "thread_id": 85,
            "orders": 90,
            "completed": 100,
            "progress": 95,
            "status": 120,
            "execution_time": 130,
        }

        for column in columns:
            self.thread_table.heading(column, text=headings[column])
            self.thread_table.column(
                column,
                width=widths[column],
                anchor="center",
                stretch=True,
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.thread_table.yview,
        )
        self.thread_table.configure(yscrollcommand=scrollbar.set)

        self.thread_table.grid(
            row=0, column=0, sticky="nsew"
        )
        scrollbar.grid(row=0, column=1, sticky="ns")

    # ---------------------------------------------------------
    # Performance chart
    # ---------------------------------------------------------

    def create_performance_chart(self):
        chart_frame = tk.Frame(
            self.root,
            bg=self.colors["panel"],
            padx=12,
            pady=8,
        )
        chart_frame.grid(
            row=4, column=0, sticky="nsew",
            padx=24, pady=7
        )
        chart_frame.grid_rowconfigure(1, weight=1)
        chart_frame.grid_columnconfigure(0, weight=1)

        tk.Label(
            chart_frame,
            text="Thread Performance",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 3))

        self.figure = Figure(
            figsize=(9, 2.4),
            dpi=100,
            facecolor=self.colors["panel"],
        )
        self.chart_axis = self.figure.add_subplot(111)
        self.chart_canvas = FigureCanvasTkAgg(
            self.figure,
            master=chart_frame,
        )
        chart_widget = self.chart_canvas.get_tk_widget()
        chart_widget.configure(
            background=self.colors["panel"],
            highlightthickness=0,
        )
        chart_widget.grid(row=1, column=0, sticky="nsew")

        self.update_performance_chart(
            thread_ids=[],
            completed_counts=[],
        )

    def update_performance_chart(self, thread_ids, completed_counts):
        """Redraw the chart using the latest completed-order counts."""
        self.chart_axis.clear()
        self.chart_axis.set_facecolor(self.colors["panel"])

        self.chart_axis.set_title(
            "Completed Orders per Thread",
            color=self.colors["text"],
            fontsize=9,
            pad=7,
        )
        self.chart_axis.set_xlabel(
            "Thread ID",
            color=self.colors["muted"],
            fontsize=8,
        )
        self.chart_axis.set_ylabel(
            "Completed Orders",
            color=self.colors["muted"],
            fontsize=8,
        )
        self.chart_axis.tick_params(
            axis="both",
            colors=self.colors["muted"],
            labelsize=8,
        )
        self.chart_axis.grid(
            axis="y",
            alpha=0.2,
            linestyle="--",
        )
        self.chart_axis.set_axisbelow(True)

        if thread_ids:
            self.chart_axis.bar(
                thread_ids,
                completed_counts,
                color=self.colors["chart_bar"],
                width=0.65,
            )
            self.chart_axis.set_xticks(thread_ids)

            max_completed = max(completed_counts, default=0)
            self.chart_axis.set_ylim(
                0,
                max(1, max_completed + 1),
            )
        else:
            self.chart_axis.text(
                0.5,
                0.5,
                "Start a simulation to see thread performance",
                color=self.colors["muted"],
                ha="center",
                va="center",
                transform=self.chart_axis.transAxes,
                fontsize=9,
            )
            self.chart_axis.set_xticks([])
            self.chart_axis.set_yticks([])

        for spine in self.chart_axis.spines.values():
            spine.set_color(self.colors["border"])

        self.figure.tight_layout(pad=1.5)
        self.chart_canvas.draw_idle()

    def refresh_performance_chart(self):
        thread_ids = []
        completed_counts = []

        for item_id in self.thread_table.get_children():
            values = self.thread_table.item(item_id, "values")
            thread_ids.append(int(values[0]))
            completed_counts.append(int(values[2]))

        self.update_performance_chart(
            thread_ids,
            completed_counts,
        )

    # ---------------------------------------------------------
    # Log
    # ---------------------------------------------------------

    def create_log(self):
        log_frame = tk.Frame(
            self.root,
            bg=self.colors["background"],
        )
        log_frame.grid(
            row=5, column=0, sticky="nsew",
            padx=24, pady=(5, 12)
        )
        log_frame.grid_rowconfigure(1, weight=1)
        log_frame.grid_columnconfigure(0, weight=1)

        tk.Label(
            log_frame,
            text="Simulation Log",
            bg=self.colors["background"],
            fg=self.colors["text"],
            font=("Segoe UI", 11, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))

        self.log_text = tk.Text(
            log_frame,
            height=4,
            bg=self.colors["panel"],
            fg=self.colors["text"],
            insertbackground=self.colors["text"],
            font=("Consolas", 9),
            relief="flat",
            state="disabled",
            wrap="word",
        )
        self.log_text.grid(row=1, column=0, sticky="nsew")

    def add_log(self, message):
        self.log_text.config(state="normal")
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert(
            "end",
            f"[{timestamp}] {message}\n",
        )
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    # ---------------------------------------------------------
    # Start simulation
    # ---------------------------------------------------------

    def start_simulation(self):
        if self.running:
            return

        try:
            total_orders = int(self.orders_input.get())
            thread_count = int(self.threads_input.get())

            if not 1 <= total_orders <= 10000:
                raise ValueError(
                    "Orders must be between 1 and 10000."
                )
            if not 1 <= thread_count <= 150:
                raise ValueError(
                    "Threads must be between 1 and 150."
                )

        except ValueError as error:
            messagebox.showerror(
                "Invalid Input",
                str(error),
            )
            return

        distribution = distribute_orders(
            total_orders,
            thread_count,
        )

        # Reset old table rows and queued events.
        for item in self.thread_table.get_children():
            self.thread_table.delete(item)

        while True:
            try:
                self.events.get_nowait()
            except queue.Empty:
                break

        self.thread_status = {}
        self.current_total_orders = total_orders
        self.current_thread_count = thread_count

        self.total_orders_value.config(text=str(total_orders))
        self.threads_value.config(text="0")
        self.completed_value.config(text=f"0 / {total_orders}")
        self.elapsed_value.config(text="0.00 s")
        self.progress_bar["value"] = 0
        self.progress_percentage.config(text="0%")

        for thread_id, orders in enumerate(distribution, start=1):
            self.thread_table.insert(
                "",
                "end",
                iid=str(thread_id),
                values=(
                    thread_id,
                    len(orders),
                    0,
                    "0%",
                    "Waiting",
                    "-",
                ),
            )
            self.thread_status[thread_id] = "Waiting"

        self.refresh_performance_chart()

        self.running = True
        self.start_time = time.perf_counter()
        self.stop_event = threading.Event()

        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")

        self.add_log(
            f"Simulation started: {total_orders} orders, "
            f"{thread_count} threads."
        )

        simulation_thread = threading.Thread(
            target=self.run_simulation_background,
            args=(
                total_orders,
                thread_count,
                self.stop_event,
            ),
            daemon=True,
        )
        simulation_thread.start()

    # ---------------------------------------------------------
    # Background simulation
    # ---------------------------------------------------------

    def run_simulation_background(
        self,
        total_orders,
        thread_count,
        stop_event,
    ):
        try:
            total_time, thread_times = run_simulation(
                total_orders=total_orders,
                thread_count=thread_count,
                verbose=False,
                show_summary=False,
                progress_callback=self.events.put,
                stop_event=stop_event,
            )

            self.events.put({
                "event": "simulation_finished",
                "total_time": total_time,
            })

        except Exception as error:
            self.events.put({
                "event": "simulation_error",
                "message": str(error),
            })

    # ---------------------------------------------------------
    # Stop simulation
    # ---------------------------------------------------------

    def stop_simulation(self):
        if not self.running or self.stop_event is None:
            return

        self.stop_event.set()
        self.stop_button.config(state="disabled")
        self.add_log(
            "Stop requested. Waiting for active orders to finish..."
        )

    # ---------------------------------------------------------
    # GUI event processing
    # ---------------------------------------------------------

    def update_active_thread_count(self):
        active_count = sum(
            status == "Processing"
            for status in self.thread_status.values()
        )
        self.threads_value.config(text=str(active_count))

    def process_events(self):
        try:
            while True:
                event = self.events.get_nowait()
                event_type = event["event"]
                thread_id = event.get("thread_id")

                if event_type == "thread_started":
                    self.thread_status[thread_id] = "Processing"
                    self.thread_table.set(
                        str(thread_id),
                        "status",
                        "Processing",
                    )
                    self.update_active_thread_count()
                    self.add_log(f"Thread {thread_id} started.")

                elif event_type == "order_completed":
                    item_id = str(thread_id)

                    current_values = self.thread_table.item(
                        item_id,
                        "values",
                    )
                    completed = int(current_values[2]) + 1
                    total_thread_orders = int(current_values[1])

                    thread_percentage = (
                        completed / total_thread_orders * 100
                        if total_thread_orders > 0
                        else 0
                    )

                    self.thread_table.set(
                        item_id,
                        "completed",
                        completed,
                    )
                    self.thread_table.set(
                        item_id,
                        "progress",
                        f"{thread_percentage:.0f}%",
                    )

                    total_completed = sum(
                        int(
                            self.thread_table.set(
                                row_id,
                                "completed",
                            )
                        )
                        for row_id in self.thread_table.get_children()
                    )

                    percentage = (
                        total_completed / self.current_total_orders * 100
                        if self.current_total_orders > 0
                        else 0
                    )

                    self.completed_value.config(
                        text=(
                            f"{total_completed} / "
                            f"{self.current_total_orders}"
                        )
                    )
                    self.progress_bar["value"] = percentage
                    self.progress_percentage.config(
                        text=f"{percentage:.0f}%"
                    )

                    # Update the live bar chart.
                    self.refresh_performance_chart()

                elif event_type in ("thread_finished", "thread_stopped"):
                    stopped = event_type == "thread_stopped"
                    status = "Stopped" if stopped else "Completed"

                    self.thread_status[thread_id] = status
                    self.thread_table.set(
                        str(thread_id),
                        "status",
                        status,
                    )
                    self.thread_table.set(
                        str(thread_id),
                        "execution_time",
                        f"{event['elapsed_time']:.2f} s",
                    )

                    self.update_active_thread_count()
                    self.add_log(
                        f"Thread {thread_id} {status.lower()}."
                    )

                elif event_type == "simulation_finished":
                    self.running = False
                    self.elapsed_value.config(
                        text=f"{event['total_time']:.2f} s"
                    )
                    self.start_button.config(state="normal")
                    self.stop_button.config(state="disabled")

                    if self.stop_event and self.stop_event.is_set():
                        self.add_log(
                            "Simulation stopped. Completed-order progress "
                            "has been preserved."
                        )
                    else:
                        self.add_log(
                            "Simulation completed successfully."
                        )

                elif event_type == "simulation_error":
                    self.running = False
                    self.start_button.config(state="normal")
                    self.stop_button.config(state="disabled")
                    self.add_log(f"Error: {event['message']}")
                    messagebox.showerror(
                        "Simulation Error",
                        event["message"],
                    )

        except queue.Empty:
            pass

        if self.running and self.start_time is not None:
            elapsed = time.perf_counter() - self.start_time
            self.elapsed_value.config(text=f"{elapsed:.2f} s")

        self.root.after(100, self.process_events)


if __name__ == "__main__":
    root = tk.Tk()
    app = Dashboard(root)
    root.mainloop()
