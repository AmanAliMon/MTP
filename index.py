import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import time
from PIL import Image, ImageTk
import requests
from io import BytesIO
import pandas as pd
import threading
import json
import os

class CSVProcessorWithImages:
    def __init__(self, root):
        self.root = root
        self.root.title("Template Ditto")
        self.root.geometry("900x700")
        
        self.file_path = tk.StringVar()
        self.selected_option = tk.StringVar(value="temp1")
        self.progress_value = tk.DoubleVar()
        
        self.options = self.load_templates("templates.json")
        
        self.images = {}
        self.setup_ui()
        self.load_images()
    
    def load_templates(self, json_file):
        """Load templates from JSON file"""
        try:
            with open(json_file, 'r') as f:
                templates = json.load(f)
            return templates
        except Exception as e:
            print(f"Error loading templates: {e}")
            return {
                "temp1": {"name": "Blaze", "url": "https://", "image": "assets/t1.png"},
                "temp2": {"name": "Energetic", "url": "https://", "image": "assets/t2.png"},
                "Random": {"name": "Random", "url": "https://", "image": "assets/t3.png"}
            }
    
    def setup_ui(self):
        main_canvas = tk.Canvas(self.root)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=main_canvas.yview)
        scrollable_frame = ttk.Frame(main_canvas)
        
        scrollable_frame.bind("<Configure>", lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all")))
        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)
        main_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        main_canvas.bind("<MouseWheel>", lambda e: main_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        
        file_frame = ttk.LabelFrame(scrollable_frame, text="Select CSV File", padding=10)
        file_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Entry(file_frame, textvariable=self.file_path, width=50).pack(side="left", padx=5)
        ttk.Button(file_frame, text="Browse", command=self.browse_file).pack(side="left")
        
        options_frame = ttk.LabelFrame(scrollable_frame, text="Select Template", padding=10)
        options_frame.pack(fill="x", padx=10, pady=5)
        
        options_container = ttk.Frame(options_frame)
        options_container.pack(fill="both", expand=True)
        
        for key, data in self.options.items():
            card = ttk.Frame(options_container, relief="ridge", borderwidth=2, padding=15)
            card.pack(side="left", padx=15, pady=10, expand=True, fill="both")
            
            img_label = ttk.Label(card)
            img_label.pack(pady=5)
            self.images[key] = img_label
            
            rb = ttk.Radiobutton(
                card, 
                text=data["name"], 
                variable=self.selected_option, 
                value=key
            )
            rb.pack(pady=5)
            
            url_label = ttk.Label(card, text=data["url"], foreground="blue")
            url_label.pack(pady=5)
        
        progress_frame = ttk.LabelFrame(scrollable_frame, text="Progress", padding=10)
        progress_frame.pack(fill="x", padx=10, pady=5)
        
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_value, maximum=100, length=400)
        self.progress_bar.pack(pady=5)
        
        self.progress_label = ttk.Label(progress_frame, text="0%", font=("Arial", 10, "bold"))
        self.progress_label.pack()
        
        self.run_button = tk.Button(
            scrollable_frame, 
            text="▶ RUN", 
            command=self.run_processing,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 14, "bold"),
            height=2,
            width=20
        )
        self.run_button.pack(pady=20)
        
        status_frame = ttk.LabelFrame(scrollable_frame, text="Status Log", padding=10)
        status_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        status_container = ttk.Frame(status_frame)
        status_container.pack(fill="both", expand=True)
        
        self.status_text = tk.Text(status_container, height=10, wrap=tk.WORD)
        self.status_text.pack(side="left", fill="both", expand=True)
        
        status_scrollbar = ttk.Scrollbar(status_container, command=self.status_text.yview)
        status_scrollbar.pack(side="right", fill="y")
        self.status_text.config(yscrollcommand=status_scrollbar.set)
    
    def load_images(self):
        for key, data in self.options.items():
            img_path = data.get("image", "")
            if isinstance(img_path, str) and os.path.exists(img_path):
                img = tk.PhotoImage(file=img_path).subsample(10, 10)
                self.images[key].config(image=img)
                self.images[key].image = img
            elif "image_url" in data:
                try:
                    response = requests.get(data["image_url"])
                    img = Image.open(BytesIO(response.content))
                    img = img.resize((50, 50), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    self.images[key].config(image=photo)
                    self.images[key].image = photo
                except:
                    self.images[key].config(text="No Image")
            else:
                self.images[key].config(text="No Image")
    
    def browse_file(self):
        filename = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if filename:
            self.file_path.set(filename)
    
    def update_status(self, message):
        self.status_text.insert(tk.END, f"{message}\n")
        self.status_text.see(tk.END)
        self.root.update()
    
    def update_progress(self, value):
        self.progress_value.set(value)
        self.progress_label.config(text=f"{value:.1f}%")
        self.root.update()
    
    def run_processing(self):
        if not self.file_path.get():
            messagebox.showerror("Error", "Please select a CSV file")
            return
        
        self.run_button.config(state="disabled")
        thread = threading.Thread(target=self.process_csv)
        thread.start()
    
    def process_csv(self):
        try:
            from main import MainSystem
            
            def on_file_progress(percent):
                self.progress_value.set(percent)
                self.progress_label.config(text=f"{percent:.1f}%")
                self.root.update()
                self.root.update_idletasks()
                time.sleep(0.01)
            
            system = MainSystem(datapath=self.file_path.get(), template=self.selected_option.get())
            results = system.run_all(progress_callback=on_file_progress)
            
            self.update_status("Processing complete!")
            messagebox.showinfo("Success", "Processing finished successfully!")
            
        except Exception as e:
            self.update_status(f"Error: {e}")
            messagebox.showerror("Error", str(e))
        finally:
            self.run_button.config(state="normal")

if __name__ == "__main__":
    root = tk.Tk()
    app = CSVProcessorWithImages(root)
    root.mainloop()