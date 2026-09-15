import tkinter as tk
from tkinter import messagebox, filedialog
import customtkinter as ctk
import json
import os, sys
import tempfile
import webbrowser
import base64
from PIL import Image, ImageTk

# ============================================================
# APP SETTINGS
# ============================================================

APP_NAME = "Big Digital Pokhara - Product Label App"
STORAGE_FILE = "big_digital_tags.json"

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


# ============================================================
# FORMAT TEMPLATES (DYNAMIC)
# ============================================================

FORMATS_FILE = "big_digital_formats.json"

DEFAULT_FORMATS = {
    "1": {
        "name": "AC",
        "fields": [
            {"label": "SERIAL NO.", "default": "SA-123456"},
            {"label": "CAPACITY", "default": '43"'},
            {"label": "TYPE", "default": "SPLIT AC"},
            {"label": "COMPRESSOR", "default": "INVERTER"},
            {"label": "COLOR", "default": "MYSTIC OVERLAY RED"},
            {
                "label": "WARRANTY",
                "default": "10 YEARS (COMPRESSOR) / 1 YEAR (PRODUCT)",
            },
            {"label": "iCODE", "default": "XXXXX"},
        ],
    },
    "2": {
        "name": "Deep Freezer",
        "fields": [
            {"label": "SERIAL NO.", "default": "SA-123456"},
            {"label": "CAPACITY", "default": "192 L"},
            {"label": "TYPE", "default": "CURVED GLASS"},
            {"label": "TEMP RANGE", "default": "-10°C to +10°C"},
            {"label": "WARRANTY", "default": "5 YEARS (COMPRESSOR) / 1 YEAR (PRODUCT)"},
            {"label": "iCODE", "default": "XXXXX"},
        ],
    },
    "3": {
        "name": "Water Dispenser",
        "fields": [
            {"label": "SERIAL NO.", "default": "SA-123456"},
            {"label": "TYPE", "default": "HOT AND COLD"},
            {"label": "CAPACITY", "default": "192KG"},
            {"label": "STORAGE TANK", "default": "STAINLESS STEEL"},
            {"label": "COLOR", "default": "MYSTIC OVERLAY RED"},
            {"label": "WARRANTY", "default": "1 YEAR (PRODUCT)"},
            {"label": "iCODE", "default": "XXXXX"},
        ],
    },
    "4": {
        "name": "Refrigerator",
        "fields": [
            {"label": "SERIAL NO.", "default": "SA-123456"},
            {"label": "CAPACITY", "default": "192 L"},
            {"label": "COLOR", "default": "MYSTIC OVERLAY RED"},
            {"label": "COMPRESSOR", "default": "DIGITAL INVERTER"},
            {
                "label": "WARRANTY",
                "default": "10 YEARS (COMPRESSOR) / 1 YEAR (PRODUCT)",
            },
            {"label": "iCODE", "default": "XXXXX"},
        ],
    },
    "5": {
        "name": "Washing Machine",
        "fields": [
            {"label": "SERIAL NO.", "default": "SA-123456"},
            {"label": "CAPACITY", "default": "192KG"},
            {"label": "TYPE", "default": "FRONT LOAD"},
            {"label": "COLOR", "default": "MYSTIC OVERLAY RED"},
            {"label": "MOTOR", "default": "INVERTER"},
            {"label": "WARRANTY", "default": "10 YEARS (MOTOR) / 1 YEAR (PRODUCT)"},
            {"label": "iCODE", "default": "XXXXX"},
        ],
    },
    "6": {
        "name": "TV",
        "fields": [
            {"label": "SERIAL NO.", "default": "SA-123456"},
            {"label": "SCREEN SIZE", "default": '43"'},
            {"label": "DISPLAY TYPE", "default": "LED"},
            {"label": "SMART OS", "default": "ANDROID TV"},
            {"label": "CONNECTIVITY", "default": "WI-FI / BLUETOOTH"},
            {"label": "WARRANTY", "default": "1 YEAR (PRODUCT) / 2 YEARS (PANEL)"},
            {"label": "iCODE", "default": "XXXXX"},
        ],
    },
}


def load_formats():
    if not os.path.exists(FORMATS_FILE):
        data = json.loads(json.dumps(DEFAULT_FORMATS))
        save_formats(data)
        return data
    try:
        with open(FORMATS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, dict) or not data:
            raise ValueError("Invalid format file")
        return data
    except Exception:
        return json.loads(json.dumps(DEFAULT_FORMATS))


def save_formats(data):
    with open(FORMATS_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


# ============================================================
# PRICE ALPHA CODE
# ============================================================


def number_to_alpha(num_str):
    mapping = {
        "0": "0",
        "1": "G",
        "2": "R",
        "3": "I",
        "4": "H",
        "5": "A",
        "6": "E",
        "7": "L",
        "8": "C",
        "9": "T",
    }

    return "".join(mapping.get(ch, "?") for ch in num_str)


# ============================================================
# STORAGE
# ============================================================


def load_storage():

    if not os.path.exists(STORAGE_FILE):
        return {}

    try:

        with open(STORAGE_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except Exception:

        return {}


def save_storage(data):

    with open(STORAGE_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


# ============================================================
# MAIN APPLICATION
# ============================================================


class BigDigitalApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("Big Digital LabelPro")
        if getattr(sys, "frozen", False):
            # Running from PyInstaller bundle
            base_path = sys._MEIPASS
        else:
            # Running from source
            base_path = os.path.dirname(os.path.abspath(__file__))

        icon_path = os.path.join(base_path, "icon.ico")

        try:
            self.iconbitmap(icon_path)
        except Exception as e:
            print(f"Icon load failed: {e}")

        # Logo used in both the live preview and printed labels.
        self.logo_path = os.path.join(base_path, "logo.jpeg")
        self.logo_image = None
        self.logo_tk_image = None
        self.logo_data_uri = None
        self.load_logo()

        self.geometry("1800x1000")

        self.minsize(1500, 850)

        self.formats = load_formats()
        self.current_format = str(sorted(self.formats.keys(), key=lambda x: int(x))[0])

        self.saved_tags = load_storage()

        self.fields = {}

        # ====================================================
        # PREVIEW SIZE
        #
        # IMPORTANT:
        # This is ONLY the on-screen preview size.
        #
        # Printing remains exactly:
        # 105mm x 148mm = A6
        # ====================================================

        self.label_width = 455
        self.label_height = 640

        self.create_header()

        self.create_format_selector()

        self.create_workspace()

        self.select_format(self.current_format)

        self.update_saved_tags()

    # ========================================================
    # TAG LOGO
    # ========================================================

    def load_logo(self):
        """Load logo.jpeg from the application folder."""
        try:
            with Image.open(self.logo_path) as img:
                self.logo_image = img.convert("RGBA").copy()

            with open(self.logo_path, "rb") as logo_file:
                encoded = base64.b64encode(logo_file.read()).decode("ascii")

            ext = os.path.splitext(self.logo_path)[1].lower()
            mime = "image/png" if ext == ".png" else "image/jpeg"
            self.logo_data_uri = f"data:{mime};base64,{encoded}"

        except Exception as error:
            self.logo_image = None
            self.logo_data_uri = None
            print(f"Logo load failed: {error}")

    def get_preview_logo(self, max_width, max_height):
        """Return a resized PhotoImage while keeping the logo aspect ratio."""
        if self.logo_image is None:
            return None

        image = self.logo_image.copy()
        image.thumbnail((max_width, max_height), Image.LANCZOS)
        self.logo_tk_image = ImageTk.PhotoImage(image)
        return self.logo_tk_image

    # ========================================================
    # HEADER
    # ========================================================

    def create_header(self):

        header = ctk.CTkFrame(self, fg_color="#000000", corner_radius=0, height=85)

        header.pack(fill="x")

        header.pack_propagate(False)

        brand = ctk.CTkLabel(
            header,
            text="BIG DIGITAL POKHARA",
            text_color="#fce303",
            font=("Arial", 32, "bold"),
        )

        brand.pack(side="left", padx=30, pady=10)

        subtitle = ctk.CTkLabel(
            header,
            text="Product Label Management System",
            text_color="#cccccc",
            font=("Arial", 15),
        )

        subtitle.pack(side="left", padx=10)

    # ========================================================
    # FORMAT SELECTOR
    # ========================================================

    def create_format_selector(self):

        frame = ctk.CTkFrame(self, fg_color="white")
        frame.pack(fill="x", padx=20, pady=(15, 5))

        title_row = ctk.CTkFrame(frame, fg_color="transparent")
        title_row.pack(fill="x")

        ctk.CTkLabel(
            title_row,
            text="SELECT FORMAT",
            font=("Arial", 20, "bold"),
            text_color="black",
        ).pack(side="left", padx=15, pady=10)

        ctk.CTkButton(
            title_row,
            text="+ ADD / EDIT FORMATS",
            command=self.open_format_manager,
            width=170,
            height=36,
            fg_color="#000000",
            hover_color="#333333",
            text_color="#FFFFFF",
        ).pack(side="right", padx=15, pady=8)

        self.format_buttons_frame = ctk.CTkScrollableFrame(
            frame, height=65, orientation="horizontal", fg_color="transparent"
        )
        self.format_buttons_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.format_buttons = {}
        self.refresh_format_buttons()

    def refresh_format_buttons(self):
        for widget in self.format_buttons_frame.winfo_children():
            widget.destroy()

        self.format_buttons = {}

        for i, format_id in enumerate(
            sorted(self.formats.keys(), key=lambda x: int(x))
        ):
            button = ctk.CTkButton(
                self.format_buttons_frame,
                text=self.formats[format_id]["name"],
                width=130,
                height=45,
                command=lambda fid=format_id: self.select_format(fid),
                fg_color="#000000",  # black background
                hover_color="#569477",  # slightly lighter black
                text_color="#fce303",  # yellow text
                corner_radius=8,  # rounded edges
                border_width=3,  # thin border
                border_color="#21211C",
                font=("Montserrat", 14, "bold"),
            )
            button.grid(row=0, column=i, padx=5, pady=3)
            self.format_buttons[str(format_id)] = button

    def open_format_manager(self):
        win = ctk.CTkToplevel(self)
        win.title("Manage Formats")
        win.geometry("800x650")
        win.transient(self)
        win.grab_set()
        win.lift()
        win.focus_force()
        win.attributes("-topmost", True)

        left = ctk.CTkFrame(win, width=220)
        left.pack(side="left", fill="y", padx=(10, 5), pady=10)
        left.pack_propagate(False)

        right = ctk.CTkScrollableFrame(win, fg_color="white")
        right.pack(side="left", fill="both", expand=True, padx=(5, 10), pady=10)

        state = {"id": None, "rows": []}

        list_frame = ctk.CTkScrollableFrame(left)
        list_frame.pack(fill="both", expand=True, padx=8, pady=8)

        def clear_editor():
            for w in right.winfo_children():
                w.destroy()
            state["rows"] = []

        def refresh_list():
            for w in list_frame.winfo_children():
                w.destroy()
            for fid in sorted(self.formats.keys(), key=lambda x: int(x)):
                ctk.CTkButton(
                    list_frame,
                    text=self.formats[fid]["name"],
                    command=lambda x=fid: load_format(x),
                    fg_color="#000000",
                    hover_color="#333333",
                    text_color="#fce303",
                ).pack(fill="x", pady=3)

        def add_row(label="", value="", before_warranty=False):
            row = ctk.CTkFrame(right, fg_color="transparent")
            row.grid_columnconfigure(0, weight=1)
            row.grid_columnconfigure(1, weight=1)

            a = ctk.CTkEntry(row, placeholder_text="Label")
            a.insert(0, label)
            a.grid(row=0, column=0, padx=3, sticky="ew")

            b = ctk.CTkEntry(row, placeholder_text="Default Value")
            b.insert(0, value)
            b.grid(row=0, column=1, padx=3, sticky="ew")

            ctk.CTkButton(
                row,
                text="X",
                width=35,
                command=lambda r=row: remove_row(r),
                fg_color="#000000",
                hover_color="#333333",
                text_color="#FFFFFF",
            ).grid(row=0, column=2, padx=3)

            new_item = (row, a, b)

            if before_warranty:
                warranty_item = next(
                    (
                        item
                        for item in state["rows"]
                        if item[1].get().strip().upper() == "WARRANTY"
                    ),
                    None,
                )

                if warranty_item:
                    row.pack(before=warranty_item[0], fill="x", pady=3)
                    warranty_index = state["rows"].index(warranty_item)
                    state["rows"].insert(warranty_index, new_item)
                else:
                    row.pack(fill="x", pady=3)
                    state["rows"].append(new_item)
            else:
                row.pack(fill="x", pady=3)
                state["rows"].append(new_item)

        def remove_row(row):
            row.destroy()
            state["rows"] = [x for x in state["rows"] if x[0] != row]

        def load_format(fid):
            state["id"] = str(fid)
            clear_editor()

            ctk.CTkLabel(
                right,
                text="FORMAT NAME",
                font=("Arial", 16, "bold"),
                text_color="black",
            ).pack(anchor="w", pady=(5, 3))
            name = ctk.CTkEntry(right, height=38)
            name.insert(0, self.formats[state["id"]]["name"])
            name.pack(fill="x", pady=(0, 12))
            state["name"] = name

            ctk.CTkLabel(
                right,
                text="LABEL / DEFAULT VALUE",
                font=("Arial", 15, "bold"),
                text_color="black",
            ).pack(anchor="w")

            for field in self.formats[state["id"]].get("fields", []):
                add_row(field.get("label", ""), field.get("default", ""))

            ctk.CTkButton(
                right,
                text="+ ADD FIELD",
                command=lambda: add_row(before_warranty=True),
                fg_color="#000000",
                hover_color="#333333",
                text_color="#FFFFFF",
            ).pack(anchor="w", pady=8)

            def save_current():
                fields = []
                for _, label_entry, value_entry in state["rows"]:
                    label = label_entry.get().strip()
                    value = value_entry.get().strip()
                    if label:
                        fields.append({"label": label, "default": value})

                if not state["name"].get().strip() or not fields:
                    messagebox.showwarning(
                        "Required",
                        "Enter a format name and at least one field.",
                        parent=win,
                    )
                    return

                self.formats[state["id"]] = {
                    "name": state["name"].get().strip(),
                    "fields": fields,
                }
                save_formats(self.formats)
                self.refresh_format_buttons()
                refresh_list()

                if str(self.current_format) == str(state["id"]):
                    self.select_format(state["id"])

                messagebox.showinfo("Saved", "Format saved successfully.", parent=win)
                win.grab_release()
                win.destroy()

            ctk.CTkButton(
                right,
                text="SAVE FORMAT",
                command=save_current,
                fg_color="#00A000",
                hover_color="#628977",
                text_color="#FFFFFF",
            ).pack(anchor="w", pady=10)

            def delete_current():
                fid = state.get("id")
                if fid is None or str(fid) not in self.formats:
                    messagebox.showwarning(
                        "Delete Format", "Please select a format to delete.", parent=win
                    )
                    return

                if len(self.formats) <= 1:
                    messagebox.showwarning(
                        "Cannot Delete", "At least one format must remain.", parent=win
                    )
                    return

                answer = messagebox.askyesno(
                    "Delete Format",
                    f'Delete format "{self.formats[str(fid)]["name"]}"?',
                    parent=win,
                )

                if not answer:
                    return

                del self.formats[str(fid)]
                save_formats(self.formats)

                remaining_ids = sorted(self.formats.keys(), key=lambda x: int(x))
                self.current_format = str(remaining_ids[0])

                self.refresh_format_buttons()
                self.select_format(self.current_format)

                messagebox.showinfo(
                    "Deleted", "Format deleted successfully.", parent=win
                )
                win.grab_release()
                win.destroy()

            ctk.CTkButton(
                right,
                text="DELETE FORMAT",
                command=delete_current,
                fg_color="#b00000",
                hover_color="#850000",
                text_color="#FFFFFF",
            ).pack(anchor="w", pady=5)

        def new_format():
            nums = [int(x) for x in self.formats.keys() if str(x).isdigit()]
            fid = str(max(nums, default=0) + 1)

            # Every new format starts with a fixed basic structure:
            # SERIAL NO. -> custom fields -> WARRANTY -> iCODE
            self.formats[fid] = {
                "name": f"New Format {fid}",
                "fields": [
                    {"label": "SERIAL NO.", "default": "SA-123456"},
                    {"label": "WARRANTY", "default": "10 YEARS / 2 YEARS"},
                    {"label": "iCODE", "default": "XXXXX"},
                ],
            }

            save_formats(self.formats)
            refresh_list()
            load_format(fid)

        ctk.CTkButton(
            left,
            text="+ NEW FORMAT",
            command=new_format,
            fg_color="#00A000",
            hover_color="#007A00",
            text_color="#FFFFFF",
        ).pack(fill="x", padx=8, pady=8)

        def close_manager():
            try:
                win.grab_release()
            except Exception:
                pass
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", close_manager)

        refresh_list()
        load_format(str(self.current_format))

    # ========================================================
    # WORKSPACE
    # ========================================================

    def create_workspace(self):
        workspace = ctk.CTkFrame(self, fg_color="transparent")
        workspace.pack(fill="both", expand=True, padx=25, pady=10)

        # LEFT = Saved Tags
        workspace.columnconfigure(0, weight=0)

        # CENTER = Preview
        workspace.columnconfigure(1, weight=1)

        # RIGHT = Price Calculator
        workspace.columnconfigure(2, weight=0)

        workspace.rowconfigure(0, weight=1)

        self.create_sidebar(workspace)

        self.create_preview(workspace)

        self.create_price_calculator(workspace)

    # ========================================================
    # SIDEBAR
    # ========================================================

    def create_sidebar(self, parent):

        self.sidebar = ctk.CTkFrame(
            parent, width=300, fg_color="white", corner_radius=10
        )

        self.sidebar.grid(row=0, column=0, sticky="ns", padx=(0, 15))

        self.sidebar.grid_propagate(False)

        title = ctk.CTkLabel(
            self.sidebar,
            text="Saved Tags",
            text_color="#111111",
            font=("Arial", 22, "bold"),
        )

        title.pack(anchor="w", padx=18, pady=(18, 15))

        self.tag_frames = {}
        self.tag_status = {}
        self.tag_format = {}

        for i in range(1, 5):

            frame = ctk.CTkFrame(
                self.sidebar,
                fg_color="#fafafa",
                border_width=1,
                border_color="#dddddd",
                corner_radius=7,
            )

            frame.pack(fill="x", padx=15, pady=5)

            self.tag_frames[i] = frame

            top = ctk.CTkFrame(frame, fg_color="transparent")

            top.pack(fill="x", padx=8, pady=(7, 0))

            name = ctk.CTkLabel(
                top, text=f"Tag {i}", text_color="#111111", font=("Arial", 16, "bold")
            )

            name.pack(side="left")

            status = ctk.CTkLabel(
                top, text="Empty", text_color="#777777", font=("Arial", 14, "bold")
            )

            status.pack(side="right")

            self.tag_status[i] = status

            format_label = ctk.CTkLabel(
                frame,
                text="No format selected",
                text_color="#666666",
                font=("Arial", 13, "bold"),
            )

            format_label.pack(anchor="w", padx=8, pady=(3, 5))

            self.tag_format[i] = format_label

            buttons = ctk.CTkFrame(frame, fg_color="transparent")

            buttons.pack(fill="x", padx=7, pady=(0, 7))

            # SAVE
            ctk.CTkButton(
                buttons,
                text="Save",
                height=36,
                fg_color="#087f23",
                hover_color="#06661c",
                font=("Arial", 13, "bold"),
                command=lambda x=i: self.save_tag(x),
            ).pack(side="left", expand=True, fill="x", padx=2)

            # LOAD
            ctk.CTkButton(
                buttons,
                text="Load",
                height=36,
                fg_color="#111111",
                hover_color="#333333",
                text_color="#fce303",
                font=("Arial", 13, "bold"),
                command=lambda x=i: self.load_tag(x),
            ).pack(side="left", expand=True, fill="x", padx=2)

            # DELETE
            ctk.CTkButton(
                buttons,
                text="Delete",
                height=36,
                fg_color="#b00000",
                hover_color="#850000",
                font=("Arial", 13, "bold"),
                command=lambda x=i: self.delete_tag(x),
            ).pack(side="left", expand=True, fill="x", padx=2)

        # PRINT BUTTON
        ctk.CTkButton(
            self.sidebar,
            text="PRINT 4 SAVED TAGS ON A4",
            height=50,
            fg_color="#087f23",
            hover_color="#06661c",
            font=("Arial", 14, "bold"),
            command=self.print_four_tags,
        ).pack(fill="x", padx=15, pady=(20, 5))

        # CLEAR BUTTON
        ctk.CTkButton(
            self.sidebar,
            text="CLEAR ALL TAGS",
            height=50,
            fg_color="#b00000",
            hover_color="#850000",
            font=("Arial", 14, "bold"),
            command=self.clear_all_tags,
        ).pack(fill="x", padx=15, pady=5)

        # SAVE A4 PRINT SHEET
        # Saves the same 2x2 A6 layout used by the Print button as a PDF.
        ctk.CTkButton(
            self.sidebar,
            text="SAVE A4 PRINT SHEET",
            height=50,
            fg_color="#0057b8",
            hover_color="#00438f",
            font=("Arial", 14, "bold"),
            command=self.save_a4_print_sheet,
        ).pack(fill="x", padx=15, pady=5)

    # ========================================================
    # PREVIEW
    # ========================================================

    def create_preview(self, parent):

        preview = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)

        preview.grid(row=0, column=1, sticky="nsew", padx=(0, 15))

        preview.rowconfigure(1, weight=1)

        preview.columnconfigure(0, weight=1)

        # ====================================================
        # PREVIEW HEADER
        # ====================================================

        header = ctk.CTkFrame(preview, fg_color="transparent")

        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(12, 8))

        title = ctk.CTkLabel(
            header,
            text="Live A6 Preview",
            text_color="#111111",
            font=("Arial", 23, "bold"),
        )

        title.pack(side="left")

        self.current_format_label = ctk.CTkLabel(
            header,
            text="Format 1",
            fg_color="#000000",
            text_color="#fce303",
            corner_radius=6,
            font=("Arial", 14, "bold"),
            padx=16,
            pady=8,
        )

        self.current_format_label.pack(side="right")

        # ====================================================
        # GRAY PREVIEW AREA
        # ====================================================

        preview_container = ctk.CTkFrame(preview, fg_color="#dddddd", corner_radius=8)

        preview_container.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))

        preview_container.grid_rowconfigure(0, weight=1)

        preview_container.grid_columnconfigure(0, weight=1)

        self.preview_canvas = tk.Canvas(
            preview_container, bg="#dddddd", highlightthickness=0
        )

        self.preview_canvas.grid(row=0, column=0, sticky="nsew")

        # ====================================================
        # LARGE ON-SCREEN PREVIEW
        #
        # IMPORTANT:
        # This ONLY affects the visual preview.
        #
        # Printing remains:
        # 105mm x 148mm A6
        # ====================================================

        self.label_width = 670

        self.label_height = int(self.label_width * 148 / 105)

        self.label_frame = tk.Frame(
            self.preview_canvas,
            width=self.label_width,
            height=self.label_height,
            bg="white",
            bd=1,
            relief="solid",
        )

        self.label_frame.pack_propagate(False)

        self.preview_window = self.preview_canvas.create_window(
            0, 0, window=self.label_frame, anchor="nw"
        )

        self.preview_canvas.bind("<Configure>", self.center_label)

    # ========================================================
    # PRICE CALCULATOR
    # ========================================================

    def create_price_calculator(self, parent):

        self.calculator = ctk.CTkFrame(
            parent, width=330, fg_color="white", corner_radius=10
        )

        self.calculator.grid(row=0, column=2, sticky="ns")

        self.calculator.grid_propagate(False)

        # ====================================================
        # TITLE
        # ====================================================

        title = ctk.CTkLabel(
            self.calculator,
            text="Price Calculator",
            text_color="#111111",
            font=("Arial", 22, "bold"),
        )

        title.pack(anchor="w", padx=20, pady=(20, 5))

        subtitle = ctk.CTkLabel(
            self.calculator,
            text="Calculate final selling price with VAT",
            text_color="#666666",
            font=("Arial", 12),
        )

        subtitle.pack(anchor="w", padx=20, pady=(0, 20))

        # ====================================================
        # SELLING PRICE
        # ====================================================

        ctk.CTkLabel(
            self.calculator,
            text="Selling Price",
            text_color="#111111",
            font=("Arial", 14, "bold"),
        ).pack(anchor="w", padx=20, pady=(5, 5))

        self.calc_selling_price = ctk.CTkEntry(
            self.calculator,
            height=42,
            font=("Arial", 15),
            placeholder_text="Enter selling price",
        )

        self.calc_selling_price.pack(fill="x", padx=20, pady=(0, 15))

        # ====================================================
        # DISCOUNT
        # ====================================================

        ctk.CTkLabel(
            self.calculator,
            text="Discount",
            text_color="#111111",
            font=("Arial", 14, "bold"),
        ).pack(anchor="w", padx=20, pady=(0, 5))

        self.discount_choice = ctk.StringVar(value="No")

        discount_frame = ctk.CTkFrame(self.calculator, fg_color="transparent")

        discount_frame.pack(fill="x", padx=20, pady=(0, 10))

        ctk.CTkRadioButton(
            discount_frame,
            text="Yes",
            variable=self.discount_choice,
            value="Yes",
            font=("Arial", 13),
            command=self.toggle_discount,
        ).pack(side="left", padx=(0, 20))

        ctk.CTkRadioButton(
            discount_frame,
            text="No",
            variable=self.discount_choice,
            value="No",
            font=("Arial", 13),
            command=self.toggle_discount,
        ).pack(side="left")

        # ====================================================
        # DISCOUNT %
        # ====================================================

        self.discount_label = ctk.CTkLabel(
            self.calculator,
            text="Discount Percentage",
            text_color="#111111",
            font=("Arial", 14, "bold"),
        )

        self.discount_label.pack(anchor="w", padx=20, pady=(5, 5))

        self.calc_discount = ctk.CTkEntry(
            self.calculator,
            height=42,
            font=("Arial", 15),
            placeholder_text="Example: 10",
        )

        self.calc_discount.pack(fill="x", padx=20, pady=(0, 15))

        # ====================================================
        # CALCULATE BUTTON
        # ====================================================

        ctk.CTkButton(
            self.calculator,
            text="CALCULATE PRICE",
            height=48,
            fg_color="#000000",
            hover_color="#333333",
            text_color="#fce303",
            font=("Arial", 14, "bold"),
            command=self.calculate_final_price,
        ).pack(fill="x", padx=20, pady=(5, 20))

        # ====================================================
        # RESULTS BOX
        # ====================================================

        result_box = ctk.CTkFrame(
            self.calculator,
            fg_color="#f5f5f5",
            corner_radius=8,
            border_width=1,
            border_color="#dddddd",
        )

        result_box.pack(fill="x", padx=20, pady=(0, 15))

        # Price after discount

        ctk.CTkLabel(
            result_box,
            text="Price After Discount",
            text_color="#555555",
            font=("Arial", 12, "bold"),
        ).pack(anchor="w", padx=15, pady=(12, 2))

        self.result_discount_price = ctk.CTkLabel(
            result_box,
            text="Rs. 0.00",
            text_color="#111111",
            font=("Arial", 17, "bold"),
        )

        self.result_discount_price.pack(anchor="w", padx=15, pady=(0, 10))

        # VAT

        ctk.CTkLabel(
            result_box,
            text="VAT (13%)",
            text_color="#555555",
            font=("Arial", 12, "bold"),
        ).pack(anchor="w", padx=15, pady=(0, 2))

        self.result_vat = ctk.CTkLabel(
            result_box,
            text="Rs. 0.00",
            text_color="#111111",
            font=("Arial", 17, "bold"),
        )

        self.result_vat.pack(anchor="w", padx=15, pady=(0, 10))

        # Final Price

        ctk.CTkLabel(
            result_box,
            text="FINAL PRICE",
            text_color="#087f23",
            font=("Arial", 13, "bold"),
        ).pack(anchor="w", padx=15, pady=(0, 2))

        self.result_final_price = ctk.CTkLabel(
            result_box,
            text="Rs. 0.00",
            text_color="#087f23",
            font=("Arial", 24, "bold"),
        )

        self.result_final_price.pack(anchor="w", padx=15, pady=(0, 12))

        # ====================================================
        # ALPHA CODE
        # ====================================================

        alpha_box = ctk.CTkFrame(self.calculator, fg_color="#000000", corner_radius=8)

        alpha_box.pack(fill="x", padx=20, pady=(0, 20))

        ctk.CTkLabel(
            alpha_box,
            text="PRICE ALPHA CODE",
            text_color="#fce303",
            font=("Arial", 12, "bold"),
        ).pack(pady=(12, 2))

        self.result_alpha = ctk.CTkLabel(
            alpha_box, text="-----", text_color="white", font=("Arial", 27, "bold")
        )

        self.result_alpha.pack(pady=(0, 12))

        # ====================================================
        # USE PRICE IN LABEL
        # ====================================================

        ctk.CTkButton(
            self.calculator,
            text="USE FINAL ICODE IN LABEL",
            height=48,
            fg_color="#087f23",
            hover_color="#06661c",
            font=("Arial", 13, "bold"),
            command=self.use_calculated_price,
        ).pack(fill="x", padx=20, pady=5)

        # Discount starts disabled

        self.toggle_discount()

    # ========================================================
    # TOGGLE DISCOUNT
    # ========================================================

    def toggle_discount(self):

        if self.discount_choice.get() == "Yes":

            self.discount_label.configure(text_color="#111111")

            self.calc_discount.configure(state="normal")

        else:

            self.discount_label.configure(text_color="#999999")

            self.calc_discount.delete(0, "end")

            self.calc_discount.configure(state="disabled")

    # ========================================================
    # CALCULATE FINAL PRICE
    # ========================================================

    def calculate_final_price(self):

        try:

            selling_price = float(
                self.calc_selling_price.get().replace(",", "").strip()
            )

            if selling_price < 0:

                raise ValueError

            discount_percent = 0.0

            if self.discount_choice.get() == "Yes":

                discount_text = self.calc_discount.get().strip()

                if not discount_text:

                    messagebox.showwarning(
                        "Discount Required", "Please enter the discount percentage."
                    )

                    return

                discount_percent = float(discount_text)

                if discount_percent < 0 or discount_percent > 100:

                    messagebox.showwarning(
                        "Invalid Discount", "Discount must be between 0% and 100%."
                    )

                    return

            # =================================================
            # DISCOUNT
            # =================================================

            discount_amount = (discount_percent / 100) * selling_price

            price_after_discount = selling_price - discount_amount

            # =================================================
            # VAT
            # =================================================

            vat = 0.13 * price_after_discount

            final_price = price_after_discount + vat

            # =================================================
            # ALPHA CODE
            # =================================================

            total_str = str(int(round(final_price)))

            alpha_code = number_to_alpha(total_str)

            # =================================================
            # DISPLAY RESULTS
            # =================================================

            self.result_discount_price.configure(
                text=f"Rs. {price_after_discount:,.2f}"
            )

            self.result_vat.configure(text=f"Rs. {vat:,.2f}")

            self.result_final_price.configure(text=f"Rs. {final_price:,.2f}")

            self.result_alpha.configure(text=alpha_code)

            # Save calculated value for button

            self.calculated_final_price = final_price
            self.calculated_alpha_code = alpha_code

        except ValueError:

            messagebox.showerror(
                "Invalid Price",
                "Please enter valid numbers for the selling price and discount.",
            )

    # ========================================================
    # USE ALPHA CODE IN LABEL
    # ========================================================

    def use_calculated_price(self):

        if not hasattr(self, "calculated_alpha_code"):

            messagebox.showwarning(
                "Calculate First", "Please calculate the price first."
            )

            return

        alpha_code = self.calculated_alpha_code

        # Find the iCODE field
        specifications = self.get_format_fields(self.current_format)

        for index, (label_name, default_value) in enumerate(specifications):

            if label_name == "iCODE":

                key = f"spec_{index}"

                if key in self.fields:

                    widget = self.fields[key]

                    # iCODE is normally an Entry
                    if isinstance(widget, tk.Text):

                        widget.delete("1.0", "end")
                        widget.insert("1.0", alpha_code)

                    else:

                        widget.delete(0, "end")
                        widget.insert(0, alpha_code)

                break

        messagebox.showinfo(
            "iCODE Updated", f"Alpha code {alpha_code} has been inserted into iCODE."
        )

    # ========================================================
    # CENTER ACTUAL TAG
    # ========================================================

    def center_label(self, event=None):

        canvas_width = self.preview_canvas.winfo_width()

        canvas_height = self.preview_canvas.winfo_height()

        label_width = self.label_width

        label_height = self.label_height

        x = (canvas_width - label_width) // 2

        y = (canvas_height - label_height) // 2

        x = max(5, x)

        y = max(5, y)

        self.preview_canvas.coords(self.preview_window, x, y)

    # ========================================================
    # SELECT FORMAT
    # ========================================================

    def get_format_name(self, format_number):
        return self.formats[str(format_number)]["name"]

    def get_format_fields(self, format_number):
        return [
            (field.get("label", ""), field.get("default", ""))
            for field in self.formats[str(format_number)].get("fields", [])
        ]

    def select_format(self, format_number):

        format_number = str(format_number)
        self.current_format = format_number

        for i, button in self.format_buttons.items():
            if str(i) == format_number:
                button.configure(fg_color="#000000", text_color="#fce303")
            else:
                button.configure(fg_color="#eeeeee", text_color="#111111")

        self.current_format_label.configure(text=self.get_format_name(format_number))
        self.build_label(format_number)

    def build_label(self, format_number, existing_data=None):

        # ====================================================
        # CLEAR PREVIOUS PREVIEW
        # ====================================================

        for widget in self.label_frame.winfo_children():
            widget.destroy()

        self.fields = {}

        # ====================================================
        # HEADER
        # ====================================================

        header = tk.Frame(self.label_frame, bg="black", height=165)

        header.pack(fill="x")
        header.pack_propagate(False)

        preview_logo = self.get_preview_logo(
            self.label_width - 70,
            145,
        )

        if preview_logo:
            logo_label = tk.Label(
                header,
                image=preview_logo,
                bg="black",
                bd=0,
            )
            logo_label.image = preview_logo
            logo_label.pack(expand=True, fill="both", padx=25, pady=10)
        else:
            # Fallback if logo.png is missing.
            tk.Label(
                header,
                text="LOGO NOT FOUND",
                bg="black",
                fg="white",
                font=("Arial", 20, "bold"),
            ).pack(expand=True)

        # ====================================================
        # PRICE
        # ====================================================

        price_value = "Rs. 33,999"

        if existing_data:
            price_value = existing_data.get("price", price_value)

        price = tk.Entry(
            self.label_frame,
            justify="center",
            font=("Arial", 50, "bold"),
            relief="flat",
            bd=0,
        )

        price.insert(0, price_value)

        price.pack(fill="x", padx=25, pady=(25, 9))

        self.fields["price"] = price

        # ====================================================
        # DIVIDER
        # ====================================================

        tk.Frame(self.label_frame, height=3, bg="black").pack(
            fill="x", padx=25, pady=10
        )

        # ====================================================
        # PRODUCT NAME
        # ====================================================

        product_name_value = "SAMSUNG"

        if existing_data:
            product_name_value = existing_data.get("product_name", product_name_value)

        product_name = tk.Entry(
            self.label_frame,
            justify="center",
            font=("Arial", 39, "bold"),
            relief="flat",
            bd=0,
        )

        product_name.insert(0, product_name_value)

        product_name.pack(fill="x", padx=25, pady=(7, 7))

        self.fields["product_name"] = product_name

        # ====================================================
        # MODEL
        # ====================================================

        model_value = "RR2OC2Z226R/IM"

        if existing_data:
            model_value = existing_data.get("model", model_value)

        model = tk.Entry(
            self.label_frame,
            justify="center",
            font=("Arial", 16, "bold"),
            relief="flat",
            bd=0,
        )

        model.insert(0, model_value)

        model.pack(fill="x", padx=25, pady=(0, 12))

        self.fields["model"] = model

        # ====================================================
        # DIVIDER
        # ====================================================

        tk.Frame(self.label_frame, height=3, bg="black").pack(fill="x", padx=25, pady=7)

        # ====================================================
        # SPECIFICATIONS
        # ====================================================

        specifications = self.get_format_fields(format_number)

        # Container for specification rows
        # This helps the lower section visually occupy more
        # of the available preview space.

        details_frame = tk.Frame(self.label_frame, bg="white")

        details_frame.pack(fill="both", expand=True, padx=30, pady=(5, 15))

        # ====================================================
        # CREATE SPECIFICATION ROWS
        # ====================================================

        for index, (label_text, default_value) in enumerate(specifications):

            row = tk.Frame(details_frame, bg="white")

            row.pack(fill="x", pady=10)

            # ------------------------------------------------
            # SPECIFICATION LABEL
            # ------------------------------------------------

            label = tk.Label(
                row,
                text=label_text,
                bg="white",
                fg="black",
                font=("Arial", 18, "bold"),
                width=13,
                anchor="nw",
            )

            label.pack(side="left", anchor="nw")

            # ------------------------------------------------
            # COLON
            # ------------------------------------------------

            colon = tk.Label(
                row, text=":", bg="white", fg="black", font=("Arial", 18, "bold")
            )

            colon.pack(side="left", padx=0, anchor="nw")

            # ------------------------------------------------
            # VALUE
            # ------------------------------------------------

            key = f"spec_{index}"

            value = default_value

            if existing_data:

                saved_specs = existing_data.get("specifications", {})

                value = saved_specs.get(key, default_value)

            value = str(value)

            # =================================================
            # WARRANTY
            # =================================================

            if label_text == "WARRANTY":

                warranty_parts = [
                    part.strip() for part in value.split("/") if part.strip()
                ]

                warranty_text = "\n".join(warranty_parts)

                entry = tk.Text(
                    row,
                    height=max(2, len(warranty_parts)),
                    font=("Arial", 18, "bold"),
                    relief="flat",
                    bd=0,
                    bg="white",
                    fg="black",
                    wrap="none",
                    padx=0,
                    pady=0,
                )

                entry.insert("1.0", warranty_text)

                entry.pack(side="left", fill="x", expand=True, anchor="nw", padx=(2, 0))

                self.fields[key] = entry

            # =================================================
            # OTHER SPECIFICATIONS
            # =================================================

            else:

                value = value.replace("\n", " / ")

                entry = tk.Entry(
                    row,
                    font=("Arial", 18, "bold"),
                    relief="flat",
                    bd=0,
                    bg="white",
                    fg="black",
                )

                entry.insert(0, value)

                entry.pack(side="left", fill="x", expand=True, padx=(2, 0))

                self.fields[key] = entry

        # ====================================================
        # CENTER PREVIEW
        # ====================================================

        self.center_label()

    # ========================================================
    # GET LABEL DATA
    # ========================================================

    def get_label_data(self):

        data = {
            "format": str(self.current_format),
            "price": self.get_widget_text(self.fields["price"]),
            "product_name": self.get_widget_text(self.fields["product_name"]),
            "model": self.get_widget_text(self.fields["model"]),
            "specifications": {},
        }

        for key in self.fields:

            if key.startswith("spec_"):

                data["specifications"][key] = self.get_widget_text(self.fields[key])

        return data

    # ========================================================
    # GET TEXT
    # ========================================================

    def get_widget_text(self, widget):

        if isinstance(widget, tk.Text):

            return widget.get("1.0", "end-1c")

        return widget.get()

    # ========================================================
    # SAVE TAG
    # ========================================================

    def save_tag(self, slot):

        data = self.get_label_data()

        self.saved_tags[str(slot)] = data

        save_storage(self.saved_tags)

        self.update_saved_tags()

        messagebox.showinfo("Tag Saved", f"Tag {slot} saved successfully.")

    # ========================================================
    # LOAD TAG
    # ========================================================

    def load_tag(self, slot):

        data = self.saved_tags.get(str(slot))

        if not data:

            messagebox.showwarning("Empty Tag", f"Tag {slot} is empty.")

            return

        format_number = str(data.get("format", self.current_format))

        self.current_format = format_number

        for i, button in self.format_buttons.items():

            if i == format_number:

                button.configure(fg_color="#000000", text_color="#fce303")

            else:

                button.configure(fg_color="#eeeeee", text_color="#111111")

        self.current_format_label.configure(text=self.get_format_name(format_number))

        self.build_label(format_number, data)

    # ========================================================
    # DELETE TAG
    # ========================================================

    def delete_tag(self, slot):

        if str(slot) not in self.saved_tags:

            return

        answer = messagebox.askyesno("Delete Tag", f"Delete Tag {slot}?")

        if not answer:

            return

        del self.saved_tags[str(slot)]

        save_storage(self.saved_tags)

        self.update_saved_tags()

    # ========================================================
    # UPDATE SAVED TAGS
    # ========================================================

    def update_saved_tags(self):

        for i in range(1, 5):

            data = self.saved_tags.get(str(i))

            if data:

                self.tag_status[i].configure(text="✓ Saved", text_color="#087f23")

                format_number = data.get("format", 1)

                self.tag_format[i].configure(text=self.get_format_name(format_number))

                self.tag_frames[i].configure(border_color="#087f23")

            else:

                self.tag_status[i].configure(text="Empty", text_color="#777777")

                self.tag_format[i].configure(text="No format selected")

                self.tag_frames[i].configure(border_color="#dddddd")

    # ========================================================
    # CLEAR ALL
    # ========================================================

    def clear_all_tags(self):

        if not self.saved_tags:

            return

        answer = messagebox.askyesno("Clear All Tags", "Delete all 4 saved tags?")

        if not answer:

            return

        self.saved_tags = {}

        save_storage(self.saved_tags)

        self.update_saved_tags()

    # ========================================================
    # PRINT
    # ========================================================

    def print_four_tags(self):
        if not self.saved_tags:
            messagebox.showwarning("No Tags", "No saved tags found.")
            return

        html = self.create_print_html()

        try:
            temp_dir = tempfile.gettempdir()
            html_path = os.path.join(temp_dir, "big_digital_print.html")

            with open(html_path, "w", encoding="utf-8") as file:
                file.write(html)

            # ====================================================
            # TRY GOOGLE CHROME FIRST
            # ====================================================
            chrome_paths = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                os.path.expandvars(
                    r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
                ),
            ]

            chrome_path = None
            for path in chrome_paths:
                if os.path.exists(path):
                    chrome_path = path
                    break

            if chrome_path:
                webbrowser.register(
                    "chrome", None, webbrowser.BackgroundBrowser(chrome_path)
                )
                browser = webbrowser.get("chrome")
            else:
                # Fallback: use default system browser
                browser = webbrowser.get()

            browser.open("file:///" + html_path.replace("\\", "/"))

            messagebox.showinfo(
                "Print",
                "The A4 print sheet has been opened in your browser.\n\n"
                "Press Ctrl + P and select A4 paper with 0 margins.",
            )

        except Exception as error:
            messagebox.showerror("Print Error", str(error))

    # ========================================================
    # SAVE A4 PRINT SHEET AS PDF
    # ========================================================

    def save_a4_print_sheet(self):
        """Save the exact A4/2x2-A6 print layout as a PDF."""

        if not self.saved_tags:
            messagebox.showwarning("No Tags", "No saved tags found.")
            return

        html = self.create_print_html()

        file_path = filedialog.asksaveasfilename(
            title="Save A4 Print Sheet",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile="big_digital_A4_print_sheet.pdf",
        )

        if not file_path:
            return

        try:
            temp_dir = tempfile.gettempdir()
            html_path = os.path.join(temp_dir, "big_digital_save_print.html")

            with open(html_path, "w", encoding="utf-8") as file:
                file.write(html)

            chrome_paths = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                os.path.expandvars(
                    r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
                ),
            ]

            chrome_path = next(
                (path for path in chrome_paths if os.path.exists(path)), None
            )

            if not chrome_path:
                messagebox.showerror(
                    "Chrome Not Found",
                    "Google Chrome could not be found on this computer.\n\n"
                    "Chrome is required to create the PDF with the exact A4/A6 dimensions.",
                )
                return

            # Chrome prints the HTML using the @page A4 definition in create_print_html().
            # --no-pdf-header-footer prevents browser headers/footers from changing the layout.
            command = [
                chrome_path,
                "--headless=new",
                "--disable-gpu",
                "--no-pdf-header-footer",
                f"--print-to-pdf={file_path}",
                "file:///" + html_path.replace("\\", "/"),
            ]

            import subprocess

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=60,
            )

            if result.returncode != 0 or not os.path.exists(file_path):
                error_text = (
                    result.stderr.strip()
                    or result.stdout.strip()
                    or "Unknown Chrome error."
                )
                messagebox.showerror("PDF Save Error", error_text)
                return

            messagebox.showinfo(
                "A4 Print Sheet Saved",
                "The 4-tag A4 print sheet has been saved successfully.\n\n"
                "Each tag remains 105mm x 148mm (A6).\n"
                "When printing later, choose A4 paper and Actual Size / 100%.",
            )

        except Exception as error:
            messagebox.showerror("PDF Save Error", str(error))

    # ========================================================
    # CREATE PRINT HTML
    #
    # THIS SECTION CONTROLS PRINTING ONLY.
    #
    # A6 remains exactly 105mm x 148mm.
    # ========================================================

    def create_print_html(self):

        labels = ""

        for i in range(1, 5):

            data = self.saved_tags.get(str(i))

            if not data:

                labels += "<div></div>"

                continue

            labels += self.generate_html_label(data)

        return f"""
<!DOCTYPE html>

<html>

<head>

<meta charset="UTF-8">

<style>

@page {{
    size: A4 portrait;
    margin: 0;
}}

* {{
    box-sizing: border-box;
}}

body {{
    margin: 0;
    padding: 0;
}}

.sheet {{
    width: 210mm;
    height: 297mm;

    display: grid;

    grid-template-columns:
        105mm 105mm;

    grid-template-rows:
        148mm 148mm;
}}

.label {{
    width: 105mm;
    height: 148mm;

    overflow: hidden;

    background: white;

    font-family:
        Arial,
        Helvetica,
        sans-serif;

    display: flex;

    flex-direction: column;
}}

.header {{
    height: 38mm;
    background: black;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}}

.logo {{
    display: block;
    max-width: 90mm;
    max-height: 34mm;
    width: auto;
    height: auto;
    object-fit: contain;
}}

.price {{
    text-align: center;
    font-size: 42px;
    font-weight: 900;
    padding-top: 4mm;
    white-space: nowrap;
}}

.divider {{
    border-top: 2px dotted black;
    margin: 3mm 5mm;
}}

.product {{
    text-align: center;
    font-size: 28px;
    font-weight: 900;
    margin-top: 1mm;
    white-space: nowrap;
}}

.model {{
    text-align: center;
    font-size: 11px;
    font-weight: 900;
    margin-top: 1mm;
    white-space: nowrap;
}}

.details {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;

    padding: 2mm 5mm 5mm 5mm;
}}

.row {{
    display: flex;
    width: 100%;

    font-size: 13px;
    font-weight: 900;

    margin: 0;
    padding: 1.5mm 0;

    align-items: flex-start;
}}

.warranty-row {{
    align-items: flex-start;
}}

.warranty-value {{
    flex: 1;
    white-space: normal;
    overflow: visible;
    line-height: 1.3;
}}

.warranty-line {{
    display: block;
    white-space: nowrap;
    line-height: 1.3;
}}

.label-name {{
    width: 29mm;
    flex-shrink: 0;
}}

.colon {{
    width: 2.5mm;
    flex-shrink: 0;
}}
.value,
.warranty-value {{
    margin-left: 0;
    padding-left: 0;
}}
.value {{
    flex: 1;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: clip;
}}

</style>

</head>

<body>

<div class="sheet">

{labels}

</div>

</body>

</html>
"""

    # ========================================================
    # PRINT LOGO
    # ========================================================

    def get_print_logo_html(self):
        """Return the embedded logo so printing works from the temporary HTML file."""
        if self.logo_data_uri:
            return f'<img class="logo" src="{self.logo_data_uri}" alt="Logo">'

        return '<div style="color:white;font-weight:bold;">LOGO NOT FOUND</div>'

    # ========================================================
    # GENERATE HTML LABEL
    # ========================================================

    def generate_html_label(self, data):

        format_number = str(data.get("format", self.current_format))

        specifications = self.get_format_fields(format_number)

        rows = ""

        saved_specs = data.get("specifications", {})

        for index, (label, default) in enumerate(specifications):

            value = saved_specs.get(f"spec_{index}", default)

            value = str(value)

            # =================================================
            # WARRANTY = TWO SEPARATE PRINT LINES
            # =================================================

            if label == "WARRANTY":

                warranty_parts = [
                    part.strip()
                    for part in value.replace("\n", "/").split("/")
                    if part.strip()
                ]

                warranty_html = ""

                for part in warranty_parts:

                    warranty_html += f"""
                        <div class="warranty-line">
                            {part}
                        </div>
                    """

                rows += f"""
                    <div class="row warranty-row">

                        <div class="label-name">
                            {label}
                        </div>

                        <div class="colon">
                            :
                        </div>

                        <div class="warranty-value">
                            {warranty_html}
                        </div>

                    </div>
                """

            # =================================================
            # ALL OTHER SPECIFICATIONS
            # =================================================

            else:

                value = value.replace("\n", " / ")

                rows += f"""
                    <div class="row">

                        <div class="label-name">
                            {label}
                        </div>

                        <div class="colon">
                            :
                        </div>

                        <div class="value">
                            {value}
                        </div>

                    </div>
                """

        return f"""
        <div class="label">

            <div class="header">
                {self.get_print_logo_html()}
            </div>

            <div class="price">
                {data.get(
                    "price",
                    "Rs. 33,999"
                )}
            </div>

            <div class="divider"></div>

            <div class="product">
                {data.get(
                    "product_name",
                    "SAMSUNG"
                )}
            </div>

            <div class="model">
                {data.get(
                    "model",
                    "RR2OC2Z226R/IM"
                )}
            </div>

            <div class="divider"></div>

            <div class="details">

                {rows}

            </div>

        </div>
        """


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":
    app = BigDigitalApp()
    app.mainloop()
