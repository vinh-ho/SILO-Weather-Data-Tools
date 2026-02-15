#!/usr/bin/env python3
"""
Split-Plot Experimental Design GUI Application

This application provides a graphical user interface for creating customizable
split-plot experimental designs with the following features:
- Customizable hormone treatments and names
- Adjustable number of replications and temperature levels
- Color picker for different hormone treatments
- Customizable title and distance measurements
- Live preview and save functionality
"""

import json
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, ttk

import matplotlib.gridspec as gridspec
import numpy as np
import pandas as pd
from matplotlib import patches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.patches import FancyArrowPatch, Rectangle


class SplitPlotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Split-Plot Experimental Design Generator")
        self.root.geometry("1400x900")

        # Default values
        self.hormone_names = ["Control", "HP", "EBR", "MeJA"]
        self.hormone_colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4"]
        self.temperatures = ["25°C", "30°C", "35°C", "40°C", "45°C", "50°C"]
        self.replications = 4
        self.distance_meters = 2
        self.title = "Temperature × Hormone Split-Plot Experimental Design"
        self.subtitle = "Main Plots: Temperature | Subplots: Hormone Treatments"

        # Layout variables
        self.layout_data = None
        self.current_figure = None

        self.setup_gui()
        self.generate_layout()
        self.update_preview()

    def setup_gui(self):
        """Setup the GUI components"""
        # Create main container for scrollable control panel
        control_container = ttk.Frame(self.root)
        control_container.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        # Create scrollable frame for control panel
        self.setup_scrollable_control_panel(control_container)

        self.preview_frame = ttk.Frame(self.root)
        self.preview_frame.pack(
            side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10
        )

        self.setup_control_panel()
        self.setup_preview_panel()

    def setup_scrollable_control_panel(self, parent):
        """Setup scrollable control panel"""
        # Create canvas and scrollbar for scrolling (different from matplotlib canvas)
        self.scroll_canvas = tk.Canvas(parent, width=350, highlightthickness=0)
        scrollbar = ttk.Scrollbar(
            parent, orient="vertical", command=self.scroll_canvas.yview
        )
        self.scrollable_frame = ttk.Frame(self.scroll_canvas)

        # Configure scrolling
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.scroll_canvas.configure(
                scrollregion=self.scroll_canvas.bbox("all")
            ),
        )

        self.scroll_canvas.create_window(
            (0, 0), window=self.scrollable_frame, anchor="nw"
        )
        self.scroll_canvas.configure(yscrollcommand=scrollbar.set)

        # Pack canvas and scrollbar
        self.scroll_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Set the control frame to the scrollable frame
        self.control_frame = self.scrollable_frame

        # Bind mouse wheel to scroll canvas
        self.scroll_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_mousewheel(self, event):
        """Handle mouse wheel scrolling"""
        self.scroll_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def setup_control_panel(self):
        """Setup the control panel with all customization options"""
        # Title Section
        title_frame = ttk.LabelFrame(
            self.control_frame, text="Title Settings", padding="10"
        )
        title_frame.pack(fill=tk.X, pady=5)

        ttk.Label(title_frame, text="Main Title:").pack(anchor=tk.W)
        self.title_var = tk.StringVar(value=self.title)
        title_entry = ttk.Entry(title_frame, textvariable=self.title_var, width=40)
        title_entry.pack(fill=tk.X, pady=2)
        title_entry.bind("<KeyRelease>", self.on_live_update)

        ttk.Label(title_frame, text="Subtitle:").pack(anchor=tk.W, pady=(10, 0))
        self.subtitle_var = tk.StringVar(value=self.subtitle)
        subtitle_entry = ttk.Entry(
            title_frame, textvariable=self.subtitle_var, width=40
        )
        subtitle_entry.pack(fill=tk.X, pady=2)
        subtitle_entry.bind("<KeyRelease>", self.on_live_update)

        # Temperature Section
        temp_frame = ttk.LabelFrame(
            self.control_frame, text="Temperature Settings", padding="10"
        )
        temp_frame.pack(fill=tk.X, pady=5)

        ttk.Label(temp_frame, text="Number of Temperature Levels:").pack(anchor=tk.W)
        self.temp_count_var = tk.IntVar(value=len(self.temperatures))
        temp_spin = ttk.Spinbox(
            temp_frame, from_=2, to=12, textvariable=self.temp_count_var, width=10
        )
        temp_spin.pack(anchor=tk.W, pady=2)
        temp_spin.bind("<ButtonRelease-1>", self.on_temp_count_change)
        temp_spin.bind("<KeyRelease>", self.on_temp_count_change)
        self.temp_count_var.trace("w", self.on_live_update)

        ttk.Label(temp_frame, text="Temperature Values:").pack(
            anchor=tk.W, pady=(10, 0)
        )
        self.temp_frame_inner = ttk.Frame(temp_frame)
        self.temp_frame_inner.pack(fill=tk.X)
        self.temp_entries = []
        self.create_temp_entries()

        # Hormone Section
        hormone_frame = ttk.LabelFrame(
            self.control_frame, text="Hormone Settings", padding="10"
        )
        hormone_frame.pack(fill=tk.X, pady=5)

        ttk.Label(hormone_frame, text="Number of Hormone Treatments:").pack(anchor=tk.W)
        self.hormone_count_var = tk.IntVar(value=len(self.hormone_names))
        hormone_spin = ttk.Spinbox(
            hormone_frame, from_=2, to=8, textvariable=self.hormone_count_var, width=10
        )
        hormone_spin.pack(anchor=tk.W, pady=2)
        hormone_spin.bind("<ButtonRelease-1>", self.on_hormone_count_change)
        hormone_spin.bind("<KeyRelease>", self.on_hormone_count_change)
        self.hormone_count_var.trace("w", self.on_live_update)

        ttk.Label(hormone_frame, text="Hormone Names and Colors:").pack(
            anchor=tk.W, pady=(10, 0)
        )
        self.hormone_frame_inner = ttk.Frame(hormone_frame)
        self.hormone_frame_inner.pack(fill=tk.X)
        self.hormone_entries = []
        self.hormone_color_buttons = []
        self.create_hormone_entries()

        # Replication Section
        rep_frame = ttk.LabelFrame(
            self.control_frame, text="Replication Settings", padding="10"
        )
        rep_frame.pack(fill=tk.X, pady=5)

        ttk.Label(rep_frame, text="Number of Replications:").pack(anchor=tk.W)
        self.rep_var = tk.IntVar(value=self.replications)
        rep_spin = ttk.Spinbox(
            rep_frame, from_=2, to=8, textvariable=self.rep_var, width=10
        )
        rep_spin.pack(anchor=tk.W, pady=2)
        self.rep_var.trace("w", self.on_live_update)

        # Distance Section
        dist_frame = ttk.LabelFrame(
            self.control_frame, text="Distance Settings", padding="10"
        )
        dist_frame.pack(fill=tk.X, pady=5)

        ttk.Label(dist_frame, text="Distance Between Groups (meters):").pack(
            anchor=tk.W
        )
        self.distance_var = tk.DoubleVar(value=self.distance_meters)
        dist_spin = ttk.Spinbox(
            dist_frame,
            from_=0.5,
            to=10.0,
            increment=0.5,
            textvariable=self.distance_var,
            width=10,
        )
        dist_spin.pack(anchor=tk.W, pady=2)
        self.distance_var.trace("w", self.on_live_update)

        # Buttons Section
        button_frame = ttk.Frame(self.control_frame)
        button_frame.pack(fill=tk.X, pady=20)

        ttk.Button(
            button_frame, text="Update Preview", command=self.update_preview
        ).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Save Results", command=self.save_results).pack(
            fill=tk.X, pady=2
        )
        ttk.Button(button_frame, text="Load Settings", command=self.load_settings).pack(
            fill=tk.X, pady=2
        )

    def setup_preview_panel(self):
        """Setup the preview panel for matplotlib figure"""
        preview_label = ttk.Label(
            self.preview_frame, text="Preview", font=("Arial", 14, "bold")
        )
        preview_label.pack(pady=5)

        # Create matplotlib figure
        self.fig = Figure(figsize=(12, 8), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, self.preview_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def create_temp_entries(self):
        """Create entry widgets for temperature values"""
        # Destroy all existing widgets in the frame
        for widget in self.temp_frame_inner.winfo_children():
            widget.destroy()
        self.temp_entries = []

        for i in range(self.temp_count_var.get()):
            frame = ttk.Frame(self.temp_frame_inner)
            frame.pack(fill=tk.X, pady=1)

            ttk.Label(frame, text=f"T{i + 1}:", width=5).pack(side=tk.LEFT)
            entry = ttk.Entry(frame, width=10)
            entry.pack(side=tk.LEFT, padx=5)
            entry.bind("<KeyRelease>", self.on_live_update)

            if i < len(self.temperatures):
                entry.insert(0, self.temperatures[i])
            else:
                entry.insert(0, f"{25 + i * 5}°C")

            self.temp_entries.append(entry)

    def create_hormone_entries(self):
        """Create entry widgets and color buttons for hormone treatments"""
        # Destroy all existing widgets in the frame
        for widget in self.hormone_frame_inner.winfo_children():
            widget.destroy()
        self.hormone_entries = []
        self.hormone_color_buttons = []

        for i in range(self.hormone_count_var.get()):
            frame = ttk.Frame(self.hormone_frame_inner)
            frame.pack(fill=tk.X, pady=1)

            ttk.Label(frame, text=f"H{i + 1}:", width=5).pack(side=tk.LEFT)

            entry = ttk.Entry(frame, width=15)
            entry.pack(side=tk.LEFT, padx=5)
            entry.bind("<KeyRelease>", self.on_live_update)

            if i < len(self.hormone_names):
                entry.insert(0, self.hormone_names[i])
            else:
                entry.insert(0, f"Treatment{i + 1}")

            # Color button
            color = (
                self.hormone_colors[i]
                if i < len(self.hormone_colors)
                else f"#{np.random.randint(0, 255):02x}{np.random.randint(0, 255):02x}{np.random.randint(0, 255):02x}"
            )
            color_btn = tk.Button(
                frame,
                text="Color",
                bg=color,
                width=8,
                command=lambda idx=i: self.choose_color(idx),
            )
            color_btn.pack(side=tk.LEFT, padx=5)

            self.hormone_entries.append(entry)
            self.hormone_color_buttons.append(color_btn)

    def on_temp_count_change(self, event=None):
        """Handle temperature count change"""
        self.create_temp_entries()

    def on_hormone_count_change(self, event=None):
        """Handle hormone count change"""
        self.create_hormone_entries()

    def choose_color(self, index):
        """Open color picker for hormone treatment"""
        color = colorchooser.askcolor(
            title=f"Choose color for {self.hormone_entries[index].get()}"
        )
        if color[1]:  # If a color was selected
            self.hormone_color_buttons[index].config(bg=color[1])
            self.on_live_update()  # Update preview after color change

    def on_live_update(self, *args):
        """Handle live preview updates"""
        # Use after_idle to prevent too frequent updates
        if hasattr(self, "_update_scheduled"):
            self.root.after_cancel(self._update_scheduled)
        self._update_scheduled = self.root.after_idle(self._do_live_update)

    def _do_live_update(self):
        """Perform the actual live update"""
        try:
            self.generate_layout()
            self.create_split_plot_visualization()
            self.canvas.draw()
        except Exception as e:
            # Silently handle errors during live updates
            print(f"Live update error: {e}")
        finally:
            if hasattr(self, "_update_scheduled"):
                delattr(self, "_update_scheduled")

    def get_current_settings(self):
        """Get current settings from GUI"""
        # Get temperatures
        temperatures = [entry.get() for entry in self.temp_entries]

        # Get hormones and colors
        hormones = [entry.get() for entry in self.hormone_entries]
        colors = [btn.cget("bg") for btn in self.hormone_color_buttons]

        return {
            "title": self.title_var.get(),
            "subtitle": self.subtitle_var.get(),
            "temperatures": temperatures,
            "hormones": hormones,
            "colors": colors,
            "replications": self.rep_var.get(),
            "distance": self.distance_var.get(),
        }

    def generate_layout(self):
        """Generate the experimental layout based on current settings"""
        settings = self.get_current_settings()

        # Create all treatment combinations
        layout = []
        for rep in range(1, settings["replications"] + 1):
            for temp_idx, temp in enumerate(settings["temperatures"]):
                # Randomize hormone order within each temperature group
                hormone_order = list(range(len(settings["hormones"])))
                np.random.shuffle(hormone_order)

                for pos, hormone_idx in enumerate(hormone_order):
                    layout.append(
                        {
                            "replication": f"R{rep}",
                            "temperature": temp,
                            "temperature_idx": temp_idx,
                            "hormone": settings["hormones"][hormone_idx],
                            "hormone_idx": hormone_idx,
                            "position": pos,
                            "temp_label": f"T{temp_idx + 1}",
                            "hormone_label": f"H{hormone_idx + 1}",
                            "rep_label": f"R{rep}",
                        }
                    )

        self.layout_data = pd.DataFrame(layout)

    def create_split_plot_visualization(self):
        """Create the split-plot visualization"""
        self.fig.clear()
        settings = self.get_current_settings()

        # Create grid layout
        n_temps = len(settings["temperatures"])
        if n_temps <= 4:
            rows, cols = 2, 2
        elif n_temps <= 6:
            rows, cols = 3, 2
        elif n_temps <= 8:
            rows, cols = 4, 2
        else:
            rows, cols = int(np.ceil(n_temps / 3)), 3

        gs = gridspec.GridSpec(rows, cols, figure=self.fig, hspace=0.3, wspace=0.25)

        # Plot each temperature group
        for temp_idx in range(n_temps):
            if temp_idx >= rows * cols:
                break

            row = temp_idx // cols
            col = temp_idx % cols
            ax = self.fig.add_subplot(gs[row, col])

            self.plot_temperature_group(ax, temp_idx, settings)

            temp = settings["temperatures"][temp_idx]
            ax.set_title(
                f"T{temp_idx + 1}: {temp} (All Replications)",
                fontsize=12,
                fontweight="bold",
                pad=10,
            )

        # Add overall title
        main_title = settings["title"]
        if settings["subtitle"]:
            main_title += f"\n{settings['subtitle']}"

        # Adjust title position based on whether subtitle exists
        title_y = 0.97 if not settings["subtitle"] else 0.95
        self.fig.suptitle(main_title, fontsize=14, fontweight="bold", y=title_y)

        # Add legend
        self.add_legend(settings)

        # Add distance arrows
        self.add_distance_arrows(settings, rows, cols)

        # Adjust layout with better spacing to prevent overlaps
        top_margin = 0.90 if not settings["subtitle"] else 0.85
        self.fig.subplots_adjust(left=0.15, right=0.85, top=top_margin, bottom=0.15)

    def plot_temperature_group(self, ax, temp_idx, settings):
        """Plot a single temperature group"""
        # Filter data for this temperature
        temp_data = self.layout_data[self.layout_data["temperature_idx"] == temp_idx]

        # Group by replication
        reps = temp_data["replication"].unique()
        n_hormones = len(settings["hormones"])

        subplot_width = 0.8
        hormone_spacing = 0.1
        main_plot_spacing = 0.3

        for rep_idx, rep in enumerate(sorted(reps)):
            rep_data = temp_data[temp_data["replication"] == rep].sort_values(
                "position"
            )

            y_offset = rep_idx * (1.0 + main_plot_spacing)

            for idx, (_, row) in enumerate(rep_data.iterrows()):
                x = idx * (subplot_width + hormone_spacing)
                y = y_offset

                # Get color
                color = settings["colors"][row["hormone_idx"]]

                # Create rectangle
                rect = Rectangle(
                    (x, y),
                    subplot_width,
                    1.0,
                    facecolor=color,
                    alpha=0.7,
                    edgecolor="black",
                    linewidth=1,
                )
                ax.add_patch(rect)

                # Add text
                ax.text(
                    x + subplot_width / 2,
                    y + 0.5,
                    f"{row['hormone_label']}\n{row['rep_label']}",
                    ha="center",
                    va="center",
                    fontsize=9,
                    fontweight="bold",
                )

        # Set axis properties
        ax.set_xlim(-0.2, n_hormones * (subplot_width + hormone_spacing))
        ax.set_ylim(-0.2, len(reps) * (1.0 + main_plot_spacing))
        ax.set_aspect("equal")
        ax.axis("off")

    def add_legend(self, settings):
        """Add legend for hormone treatments"""
        legend_elements = []

        for i, (hormone, color) in enumerate(
            zip(settings["hormones"], settings["colors"])
        ):
            legend_elements.append(
                patches.Patch(
                    facecolor=color,
                    edgecolor="black",
                    alpha=0.7,
                    label=f"H{i + 1}: {hormone}",
                )
            )

        self.fig.legend(
            handles=legend_elements,
            loc="center left",
            bbox_to_anchor=(0.02, 0.5),
            fontsize=10,
            title="Hormone Treatments",
            title_fontsize=11,
        )

    def add_distance_arrows(self, settings, rows, cols):
        """Add distance arrows between groups"""
        distance = settings["distance"]

        if cols >= 2:
            # Horizontal arrow between columns
            arrow_h = FancyArrowPatch(
                (0.42, 0.5),
                (0.58, 0.5),
                arrowstyle="<->",
                mutation_scale=15,
                color="black",
                linewidth=1.5,
                transform=self.fig.transFigure,
            )
            self.fig.patches.append(arrow_h)

            self.fig.text(
                0.5,
                0.52,
                f"{distance}m",
                ha="center",
                va="bottom",
                fontsize=11,
                fontweight="bold",
                transform=self.fig.transFigure,
            )

        if rows >= 2:
            # Vertical arrows between rows
            arrow_v = FancyArrowPatch(
                (0.12, 0.65),
                (0.12, 0.55),
                arrowstyle="<->",
                mutation_scale=15,
                color="black",
                linewidth=1.5,
                transform=self.fig.transFigure,
            )
            self.fig.patches.append(arrow_v)

            self.fig.text(
                0.10,
                0.60,
                f"{distance}m",
                ha="right",
                va="center",
                fontsize=11,
                fontweight="bold",
                rotation=90,
                transform=self.fig.transFigure,
            )

    def update_preview(self):
        """Update the preview with current settings"""
        try:
            self.generate_layout()
            self.create_split_plot_visualization()
            self.canvas.draw()
            messagebox.showinfo("Success", "Preview updated successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Error updating preview: {str(e)}")

    def save_results(self):
        """Unified save function with multiple options"""
        # Create dialog window for save options
        save_window = tk.Toplevel(self.root)
        save_window.title("Save Results")
        save_window.geometry("400x300")
        save_window.resizable(False, False)

        # Center the window
        save_window.transient(self.root)
        save_window.grab_set()

        # Title
        ttk.Label(
            save_window, text="Choose what to save:", font=("Arial", 12, "bold")
        ).pack(pady=10)

        # Save options frame
        options_frame = ttk.Frame(save_window)
        options_frame.pack(pady=10, padx=20, fill=tk.X)

        # Quick save image button
        ttk.Button(
            options_frame,
            text="📊 Quick Save Image (PNG with timestamp)",
            command=lambda: self._quick_save_image(save_window),
        ).pack(fill=tk.X, pady=3)

        # Save image as button
        ttk.Button(
            options_frame,
            text="🖼️ Save Image As... (PNG/PDF/SVG)",
            command=lambda: self._save_image_as(save_window),
        ).pack(fill=tk.X, pady=3)

        # Export data button
        ttk.Button(
            options_frame,
            text="📋 Export Layout Data (CSV)",
            command=lambda: self._export_csv_data(save_window),
        ).pack(fill=tk.X, pady=3)

        # Save settings button
        ttk.Button(
            options_frame,
            text="⚙️ Save Settings (JSON)",
            command=lambda: self._save_json_settings(save_window),
        ).pack(fill=tk.X, pady=3)

        # Save all button
        ttk.Button(
            options_frame,
            text="💾 Save Everything (Image + Data + Settings)",
            command=lambda: self._save_everything(save_window),
        ).pack(fill=tk.X, pady=3)

        # Cancel button
        ttk.Button(options_frame, text="❌ Cancel", command=save_window.destroy).pack(
            fill=tk.X, pady=10
        )

    def _quick_save_image(self, parent_window):
        """Quick save image with timestamp"""
        try:
            import datetime

            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"splitplot_design_{timestamp}.png"

            self.fig.savefig(
                filename,
                dpi=300,
                bbox_inches="tight",
                facecolor="white",
                edgecolor="none",
            )
            messagebox.showinfo("Success", f"Image saved as {filename}")
            parent_window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Error saving image: {str(e)}")

    def _save_image_as(self, parent_window):
        """Save image with file dialog"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[
                    ("PNG files", "*.png"),
                    ("PDF files", "*.pdf"),
                    ("SVG files", "*.svg"),
                ],
                title="Save Split-Plot Visualization",
                parent=parent_window,
            )

            if filename:
                self.fig.savefig(
                    filename,
                    dpi=300,
                    bbox_inches="tight",
                    facecolor="white",
                    edgecolor="none",
                )
                messagebox.showinfo("Success", f"Image saved as {filename}")
                parent_window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Error saving image: {str(e)}")

    def _export_csv_data(self, parent_window):
        """Export layout data as CSV"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")],
                title="Export Layout Data",
                parent=parent_window,
            )

            if filename:
                self.layout_data.to_csv(filename, index=False)
                messagebox.showinfo("Success", f"Layout data exported as {filename}")
                parent_window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Error exporting data: {str(e)}")

    def _save_json_settings(self, parent_window):
        """Save settings as JSON"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json")],
                title="Save Settings",
                parent=parent_window,
            )

            if filename:
                settings = self.get_current_settings()
                with open(filename, "w") as f:
                    json.dump(settings, f, indent=2)
                messagebox.showinfo("Success", f"Settings saved as {filename}")
                parent_window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Error saving settings: {str(e)}")

    def _save_everything(self, parent_window):
        """Save image, data, and settings with timestamp"""
        try:
            import datetime

            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            base_name = f"splitplot_complete_{timestamp}"

            # Save image
            img_filename = f"{base_name}.png"
            self.fig.savefig(
                img_filename,
                dpi=300,
                bbox_inches="tight",
                facecolor="white",
                edgecolor="none",
            )

            # Save data
            csv_filename = f"{base_name}_data.csv"
            self.layout_data.to_csv(csv_filename, index=False)

            # Save settings
            json_filename = f"{base_name}_settings.json"
            settings = self.get_current_settings()
            with open(json_filename, "w") as f:
                json.dump(settings, f, indent=2)

            messagebox.showinfo(
                "Success",
                f"Complete save successful!\n\n"
                f"📊 Image: {img_filename}\n"
                f"📋 Data: {csv_filename}\n"
                f"⚙️ Settings: {json_filename}",
            )
            parent_window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Error saving everything: {str(e)}")

    def load_settings(self):
        """Load settings from a JSON file"""
        try:
            filename = filedialog.askopenfilename(
                filetypes=[("JSON files", "*.json")], title="Load Settings"
            )

            if filename:
                with open(filename, "r") as f:
                    settings = json.load(f)

                # Update GUI with loaded settings
                self.title_var.set(settings.get("title", ""))
                self.subtitle_var.set(settings.get("subtitle", ""))
                self.rep_var.set(settings.get("replications", 4))
                self.distance_var.set(settings.get("distance", 2))

                # Update temperatures
                self.temperatures = settings.get("temperatures", ["25°C"])
                self.temp_count_var.set(len(self.temperatures))
                self.create_temp_entries()

                # Update hormones
                self.hormone_names = settings.get("hormones", ["Control"])
                self.hormone_colors = settings.get("colors", ["#FF6B6B"])
                self.hormone_count_var.set(len(self.hormone_names))
                self.create_hormone_entries()

                messagebox.showinfo("Success", "Settings loaded successfully!")

        except Exception as e:
            messagebox.showerror("Error", f"Error loading settings: {str(e)}")


def main():
    """Main function to run the GUI application"""
    root = tk.Tk()
    app = SplitPlotGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
