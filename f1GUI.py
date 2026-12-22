import mysql.connector
import tkinter as tk
from tkinter import messagebox, ttk
from decimal import Decimal, InvalidOperation

DB_NAME = "Formula1"

ROLE_BY_USER = {
    "db_admin": "admin",
    "root": "admin",
    "data_analyst": "analyst",
    "standard_user": "standard",
}

DROPDOWNS = [
    ("Season", "SELECT Season FROM view_seasons ORDER BY Season"),
    ("Event", "SELECT EventName FROM view_events ORDER BY EventName"),
    ("Session", "SELECT SessionType FROM view_sessions ORDER BY SessionType"),
    ("Driver","SELECT DriverName FROM view_drivers ORDER BY DriverName"),
    ("Stint","SELECT StintNumber FROM view_stints ORDER BY StintNumber"),
    ("Lap","SELECT LapNumber FROM view_laps ORDER BY LapNumber"),
    ("Compound","SELECT Compound FROM view_compounds ORDER BY Compound"),
]

PUBLIC_FILTER_SQL = """
    SELECT Season, EventName, CircuitName, SessionType, DriverName, DriverNumber, LapNumber, LapDuration, Compound, TireAge
    FROM public_lap_details
    WHERE (%(season)s IS NULL OR Season = %(season)s)
        AND (%(event)s IS NULL OR EventName = %(event)s)
        AND (%(session)s IS NULL OR SessionType = %(session)s)
        AND (%(driver)s IS NULL OR DriverName = %(driver)s)
        AND (%(lap)s IS NULL OR LapNumber = %(lap)s)
        AND (%(compound)s IS NULL OR Compound = %(compound)s)
        AND (%(stint)s IS NULL OR StintNumber = %(stint)s)
    ORDER BY Season, EventName, SessionType, DriverName, LapNumber
    LIMIT 1000
"""

ADMIN_UPDATE_LAP_SQL = """
    UPDATE Laps l
    JOIN Stints sti ON sti.StintID = l.StintID
    JOIN Sessions se ON se.SessionID = sti.SessionID
    JOIN SessionTypes stp ON stp.SessionTypeID = se.SessionTypeID
    JOIN Events e ON e.EventID = se.EventID
    JOIN Seasons s ON s.SeasonID = e.SeasonID
    SET l.LapDuration = %s
    WHERE s.Season = %s AND e.EventName = %s AND stp.SessionType = %s AND sti.DriverNumber = %s AND l.LapNumber = %s
"""
ADMIN_INSERT_DRIVER_SQL = "INSERT INTO Drivers (DriverNumber, DriverName) VALUES (%s, %s)"

COLUMNS = ("Season", "Event", "Circuit", "Session", "Driver", "Driver Number", "Lap Number", "Lap Duration", "Compound", "Tire Age")

class F1GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Formula 1 Database")
        self.root.geometry("800x600")
        self.db_conn = None
        self.role = None
        self.db_user = None
        self.dropdowns = {}

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.show_login()

    def show_login ( self ):
        self.login_frame = tk.Frame ( self.root )
        self.login_frame.pack ( pady = 40, padx = 40 )

        tk.Label ( self.login_frame, text = "Username:", font = ( "Arial", 12, "bold" ) ).pack()
        self.username_entry = tk.Entry(self.login_frame, font=("Arial", 11)) 
        self.username_entry.pack(pady=5) 
        self.username_entry.insert(0, "root")  # Default username

        tk.Label(self.login_frame, text="Password:", font=("Arial", 11, "bold")).pack() 
        self.password_entry = tk.Entry(self.login_frame, show="*", font=("Arial", 11)) 
        self.password_entry.pack(pady=5) 

        tk.Button( 
            self.login_frame, 
            text="Secure Login", 
            command=self.connect_to_db, 
            width=15 
        ).pack(pady=(15, 5))

        tk.Button( 
            self.login_frame, 
            text="Exit", 
            command=self.on_closing, 
            width=15 
        ).pack(pady=5)

    def connect_to_db(self):

        try:
            self.db_conn = mysql.connector.connect (

                host="localhost",
                user=self.username_entry.get(),
                password=self.password_entry.get(),
                database=DB_NAME

            )
            cursor = self.db_conn.cursor()
            try:
                cursor.execute("SELECT CURRENT_USER()")
                self.db_user = cursor.fetchone()[0].split("@")[0]
            finally:
                cursor.close()
            self.role = ROLE_BY_USER.get(self.db_user, "standard")
            self.login_frame.destroy()
            self.show_dashboard()
        except mysql.connector.Error as err:
            messagebox.showerror("Authentication Error", f"Login Failed:\n{err}")

    def load_options(self, query):
        cursor = self.db_conn.cursor()
        try:
            cursor.execute(query)
            values = [str(row[0]) for row in cursor.fetchall()]
        finally:
            cursor.close()
        return ["All"] + values

    def selected(self, label, as_int=False):
        """Return None for 'All', otherwise the chosen value."""
        value = self.dropdowns[label].get()
        if value in ('All', ''):
            return None
        return int(value) if as_int else value

    def fetch_data(self):
        values = {
            "season": self.selected("Season", as_int=True),
            "event": self.selected("Event"),
            "session": self.selected("Session"),
            "driver": self.selected("Driver"),
            "lap": self.selected("Lap", as_int=True),
            "compound": self.selected("Compound"),
            "stint": self.selected("Stint", as_int=True),
        }
        try:
            cursor = self.db_conn.cursor()
            try:
                if self.role in ("admin", "analyst"):
                    cursor.callproc("gui_filter", (
                        values["season"], values["event"], values["session"],
                        values["driver"], values["lap"], values["compound"],
                        values["stint"],
                    ))
                    rows = [r for res in cursor.stored_results() for r in res.fetchall()]
                else:
                    cursor.execute(PUBLIC_FILTER_SQL, values)
                    rows = cursor.fetchall()
            finally:
                cursor.close()
        except mysql.connector.Error as err:
            messagebox.showerror("Fetch Error", f"Cannot fetch data:\n{err}")
            return

        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in rows:
            self.tree.insert("", "end", values=row)


    def show_dashboard(self):
        self.root.geometry("1024x768")
        self.root.minsize(950, 650)

        self.dashboard_frame = tk.Frame(self.root)
        self.dashboard_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ttk.Label(
            self.dashboard_frame,
            text=f"Logged in as {self.db_user}  |  Role: {self.role}",
            font=("Arial", 10, "bold"),
        ).pack(anchor="w", padx=10)

        notebook = ttk.Notebook(self.dashboard_frame)
        notebook.pack(fill="both", expand=True)

        data_tab = tk.Frame(notebook)
        notebook.add(data_tab, text="Lap Data")
        self.build_data_tab(data_tab)

        if self.role in ("admin", "analyst"):
            manage_tab = tk.Frame(notebook)
            notebook.add(manage_tab, text="Manage Data")
            self.build_manage_tab(manage_tab)

    def build_data_tab(self, parent):
        filter_frame = ttk.LabelFrame(parent, text="Filter Lap Data")
        filter_frame.pack(fill="x", padx=10, pady=10)

        for index, (label, query) in enumerate(DROPDOWNS):
            row = index // 4
            grid_col = (index % 4) * 2

            ttk.Label(filter_frame, text=label).grid(row=row, column=grid_col, padx=5, pady=5)

            combo = ttk.Combobox(filter_frame, values=self.load_options(query), state="readonly", width=22)
            combo.set("All")
            combo.grid(row=row, column=grid_col + 1, padx=5, pady=5)
            self.dropdowns[label] = combo

        ttk.Button(filter_frame, text="Fetch Data", command=self.fetch_data).grid(row=1, column=6, padx=10, pady=5)

        table_frame = tk.Frame(parent)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.tree = ttk.Treeview(table_frame, columns=COLUMNS, show="headings")
        for name in COLUMNS:
            self.tree.heading(name, text=name)
            self.tree.column(name, width=100, anchor="center")

        yscroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=yscroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        yscroll.pack(side="right", fill="y")

    def build_manage_tab(self, parent):
        how = ("directly with parameterized SQL" if self.role == "admin" else "through stored procedures")
        ttk.Label(parent, text=f"Changes are made {how}.",font=("Arial", 10, "italic")).pack(anchor="w", padx=10, pady=(10, 0))

        upd = ttk.LabelFrame(parent, text="Update Lap Time (select a row on the Lap Data tab first)")
        upd.pack(fill="x", padx=10, pady=10)

        self.lap_vars = {}
        for i, name in enumerate(["Season", "Event", "Session", "Driver Number", "Lap Number"]):
            ttk.Label(upd, text=name).grid(row=0, column=i, padx=5, pady=2)
            var = tk.StringVar()
            ttk.Entry(upd, textvariable=var, state="readonly", width=20).grid(
                row=1, column=i, padx=5, pady=2)
            self.lap_vars[name] = var

        ttk.Button(upd, text="Use Selected Row",command=self.load_selected_row).grid(row=2, column=0, padx=5, pady=8)
        ttk.Label(upd, text="New Lap Duration (s)").grid(row=2, column=1, padx=5)
        self.duration_entry = ttk.Entry(upd, width=15)
        self.duration_entry.grid(row=2, column=2, padx=5)
        ttk.Button(upd, text="Update Lap",command=self.update_lap_time).grid(row=2, column=3, padx=5)

        add = ttk.LabelFrame(parent, text="Add Driver")
        add.pack(fill="x", padx=10, pady=10)

        ttk.Label(add, text="Driver Number").grid(row=0, column=0, padx=5, pady=5)
        self.new_number_entry = ttk.Entry(add, width=10)
        self.new_number_entry.grid(row=0, column=1, padx=5)
        ttk.Label(add, text="Driver Code").grid(row=0, column=2, padx=5)
        self.new_code_entry = ttk.Entry(add, width=10)
        self.new_code_entry.grid(row=0, column=3, padx=5)
        ttk.Button(add, text="Add Driver",command=self.add_driver).grid(row=0, column=4, padx=10)

    def load_selected_row(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("No Selection", "Select a row on the Lap Data tab first.")
            return
        row = self.tree.item(selection[0], "values")
        self.lap_vars["Season"].set(row[0])
        self.lap_vars["Event"].set(row[1])
        self.lap_vars["Session"].set(row[3])
        self.lap_vars["Driver Number"].set(row[5])
        self.lap_vars["Lap Number"].set(row[6])

    def update_lap_time(self):
        try:
            season = int(self.lap_vars["Season"].get())
            event = self.lap_vars["Event"].get()
            session = self.lap_vars["Session"].get()
            driver_number = int(self.lap_vars["Driver Number"].get())
            lap = int(self.lap_vars["Lap Number"].get())
            duration = Decimal(self.duration_entry.get().strip())
        except (ValueError, InvalidOperation):
            messagebox.showwarning("Invalid Input","Select a row and enter a numeric lap duration.")
            return
        if not (0 < duration <= 600):
            messagebox.showwarning("Invalid Input", "Duration must be between 0 and 600 seconds.")
            return

        try:
            cursor = self.db_conn.cursor()
            try:
                if self.role == "admin":
                    cursor.execute(ADMIN_UPDATE_LAP_SQL,(duration, season, event, session, driver_number, lap))
                    if cursor.rowcount == 0:
                        self.db_conn.rollback()
                        messagebox.showinfo("No Change", "No lap updated (not found, or value unchanged).")
                        return
                else:
                    cursor.callproc("sp_update_lap_time_by_key",(season, event, session, driver_number, lap, duration))
                self.db_conn.commit()
            finally:
                cursor.close()
        except mysql.connector.Error as err:
            self.db_conn.rollback()
            messagebox.showerror("Update Error", f"Update failed:\n{err.msg}")
            return

        messagebox.showinfo("Success", "Lap time updated.")
        self.fetch_data()

    def add_driver(self):
        try:
            number = int(self.new_number_entry.get().strip())
        except ValueError:
            messagebox.showwarning("Invalid Input", "Driver number must be a whole number.")
            return
        code = self.new_code_entry.get().strip().upper()
        if not code or len(code) > 5:
            messagebox.showwarning("Invalid Input", "Enter a driver code of 1 to 5 characters.")
            return

        try:
            cursor = self.db_conn.cursor()
            try:
                if self.role == "admin":
                    cursor.execute(ADMIN_INSERT_DRIVER_SQL, (number, code))
                else:
                    cursor.callproc("sp_add_driver", (number, code))
                    self.db_conn.commit()
            finally:
                cursor.close()
        except mysql.connector.Error as err:
            self.db_conn.rollback()
            messagebox.showerror("Insert Error", f"Insert failed:\n{err.msg}")
            return

        messagebox.showinfo("Success", f"Driver {code} (#{number}) added.")
        self.dropdowns["Driver"]["values"] = self.load_options(DROPDOWNS[3][1])

    def on_closing(self): 
        if self.db_conn and self.db_conn.is_connected(): 
            self.db_conn.close() 
            print("Database connection safely closed.") 
        self.root.destroy() 

if __name__ == "__main__": 
        root = tk.Tk() 
        app = F1GUI(root) 
        root.mainloop()
