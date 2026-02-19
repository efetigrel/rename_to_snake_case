import os
import re
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import threading

def turkish_to_ascii(text):
    """Mapping for Turkish characters to ASCII equivalents"""
    mapping = {
        'ö': 'o', 'ü': 'u', 'ğ': 'g', 'ş': 's', 'ç': 'c', 'ı': 'i',
        'Ö': 'o', 'Ü': 'u', 'Ğ': 'g', 'Ş': 's', 'Ç': 'c', 'İ': 'i'
    }
    for char, replacement in mapping.items():
        text = text.replace(char, replacement)
    return text

def to_snake_case(filename):
    """Converts a filename to snake_case, handling Turkish characters and extensions."""
    # Separate name and extension
    name, ext = os.path.splitext(filename)
    
    # Handle Turkish specific lowercase for İ and I before general lower()
    name = name.replace('İ', 'i').replace('I', 'i')
    
    # Turkish to ASCII for other characters
    name = turkish_to_ascii(name)
    
    # Convert to lowercase
    name = name.lower()
    
    # Replace non-alphanumeric (except underscores/dash) with space
    name = re.sub(r'[^a-z0-9]', ' ', name)
    
    # Strip leading/trailing spaces and replace internal spaces/dashes with underscores
    name = name.strip()
    name = re.sub(r'[\s-]+', '_', name)
    
    # Handle multiple underscores
    name = re.sub(r'_+', '_', name)
    
    return f"{name}{ext.lower()}"

def get_unique_name(directory, filename):
    """Finds a unique filename in the directory to avoid overwriting existing files."""
    name, ext = os.path.splitext(filename)
    counter = 1
    unique_name = filename
    while os.path.exists(os.path.join(directory, unique_name)):
        unique_name = f"{name}_{counter}{ext}"
        counter += 1
    return unique_name

class SnakeCaseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dosya İsimlerini Düzenle (snake_case)")
        self.root.geometry("600x500")
        
        # Directory selection
        tk.Label(root, text="Klasör Seçin:", font=("Arial", 10, "bold")).pack(pady=(10, 0))
        
        self.dir_frame = tk.Frame(root)
        self.dir_frame.pack(fill="x", padx=20, pady=5)
        
        self.dir_path = tk.StringVar()
        self.dir_entry = tk.Entry(self.dir_frame, textvariable=self.dir_path)
        self.dir_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        self.browse_btn = tk.Button(self.dir_frame, text="Gözat", command=self.browse_directory)
        self.browse_btn.pack(side="right")
        
        # Options frame
        self.options_frame = tk.Frame(root)
        self.options_frame.pack(pady=5)

        self.recursive_var = tk.BooleanVar(value=True)
        self.recursive_check = tk.Checkbutton(self.options_frame, text="Alt klasörleri de dahil et", variable=self.recursive_var)
        self.recursive_check.pack(side="left", padx=10)
        
        self.rename_dirs_var = tk.BooleanVar(value=True)
        self.rename_dirs_check = tk.Checkbutton(self.options_frame, text="Klasörleri de yeniden adlandır", variable=self.rename_dirs_var)
        self.rename_dirs_check.pack(side="left", padx=10)
        
        # Buttons
        self.btn_frame = tk.Frame(root)
        self.btn_frame.pack(pady=10)
        
        self.preview_btn = tk.Button(self.btn_frame, text="Önizleme Listele", command=self.preview_changes, width=15, bg="#e1e1e1")
        self.preview_btn.pack(side="left", padx=5)
        
        self.run_btn = tk.Button(self.btn_frame, text="İşlemi Başlat", command=self.start_rename, width=15, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.run_btn.pack(side="left", padx=5)
        
        # Log area
        log_label_frame = tk.Frame(root)
        log_label_frame.pack(fill="x", padx=20)
        tk.Label(log_label_frame, text="İşlem Kayıtları:", font=("Arial", 9)).pack(side="left")
        tk.Button(log_label_frame, text="Temizle", command=lambda: self.log_area.delete(1.0, tk.END), font=("Arial", 8)).pack(side="right")

        self.log_area = scrolledtext.ScrolledText(root, height=15, font=("Consolas", 9))
        self.log_area.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        # Status bar
        self.status_var = tk.StringVar(value="Hazır")
        self.status_bar = tk.Label(root, textvariable=self.status_var, bd=1, relief="sunken", anchor="w")
        self.status_bar.pack(side="bottom", fill="x")

    def browse_directory(self):
        directory = filedialog.askdirectory()
        if directory:
            self.dir_path.set(os.path.normpath(directory))

    def log(self, message):
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)

    def preview_changes(self):
        directory = self.dir_path.get()
        if not directory or not os.path.exists(directory):
            messagebox.showerror("Hata", "Lütfen geçerli bir klasör seçin.")
            return
            
        self.log_area.delete(1.0, tk.END)
        self.log("--- ÖNİZLEME BAŞLADI ---")
        
        count = 0
        if self.recursive_var.get():
            # For preview, we don't need topdown=False but it's fine
            for root_dir, dirs, files in os.walk(directory):
                # Check files
                for filename in files:
                    if filename.lower() == 'desktop.ini': continue
                    new_name = to_snake_case(filename)
                    if new_name != filename:
                        self.log(f"[Dosya] {filename} -> {new_name}")
                        count += 1
                # Check directories
                if self.rename_dirs_var.get():
                    for dirname in dirs:
                        new_name = to_snake_case(dirname)
                        if new_name != dirname:
                            self.log(f"[Klasör] {dirname} -> {new_name}")
                            count += 1
        else:
            items = os.listdir(directory)
            for item in items:
                item_path = os.path.join(directory, item)
                if os.path.isfile(item_path):
                    if item.lower() == 'desktop.ini': continue
                    new_name = to_snake_case(item)
                    if new_name != item:
                        self.log(f"[Dosya] {item} -> {new_name}")
                        count += 1
                elif os.path.isdir(item_path) and self.rename_dirs_var.get():
                    new_name = to_snake_case(item)
                    if new_name != item:
                        self.log(f"[Klasör] {item} -> {new_name}")
                        count += 1
                        
        if count == 0:
            self.log("Değiştirilecek dosya veya klasör bulunamadı.")
        else:
            self.log(f"\nToplam {count} değişiklik yapılabilir.")

    def start_rename(self):
        directory = self.dir_path.get()
        if not directory or not os.path.exists(directory):
            messagebox.showerror("Hata", "Lütfen geçerli bir klasör seçin.")
            return
            
        if not messagebox.askyesno("Onay", "Seçili alandaki dosya/klasör isimleri snake_case formatına dönüştürülecek. Emin misiniz?"):
            return
            
        self.run_btn.config(state="disabled")
        self.preview_btn.config(state="disabled")
        self.log_area.delete(1.0, tk.END)
        self.log("--- İŞLEM BAŞLADI ---")
        self.status_var.set("İşleniyor...")
        
        threading.Thread(target=self.rename_process, args=(directory,), daemon=True).start()

    def rename_process(self, directory):
        renamed_count = 0
        error_count = 0
        
        try:
            if self.recursive_var.get():
                # Use topdown=False so we rename files/subfolders before the parent folder
                for root_dir, dirs, files in os.walk(directory, topdown=False):
                    # Files first
                    for filename in files:
                        res = self.perform_rename(root_dir, filename, is_dir=False)
                        if res == True: renamed_count += 1
                        elif res == False: error_count += 1
                    
                    # Then Directories
                    if self.rename_dirs_var.get():
                        for dirname in dirs:
                            # Avoid renaming the root directory itself if it matches the start directory
                            # although walk usually gives subdirs here
                            res = self.perform_rename(root_dir, dirname, is_dir=True)
                            if res == True: renamed_count += 1
                            elif res == False: error_count += 1
            else:
                items = os.listdir(directory)
                for item in items:
                    item_path = os.path.join(directory, item)
                    if os.path.isdir(item_path):
                        if self.rename_dirs_var.get():
                            res = self.perform_rename(directory, item, is_dir=True)
                            if res == True: renamed_count += 1
                            elif res == False: error_count += 1
                    else:
                        res = self.perform_rename(directory, item, is_dir=False)
                        if res == True: renamed_count += 1
                        elif res == False: error_count += 1
        except Exception as e:
            self.root.after(0, lambda: self.log(f"KRİTİK HATA: {e}"))
            
        self.root.after(0, self.finish_process, renamed_count, error_count)

    def perform_rename(self, directory, item_name, is_dir=False):
        if not is_dir and item_name.lower() == 'desktop.ini':
            return None
            
        old_path = os.path.join(directory, item_name)
        
        # Clean up leftovers (only for files)
        if not is_dir and item_name.endswith('.tmp_rename'):
            actual_name = item_name[:-11]
            if not os.path.exists(os.path.join(directory, actual_name)):
                try:
                    os.rename(old_path, os.path.join(directory, actual_name))
                    item_name = actual_name
                    old_path = os.path.join(directory, item_name)
                except: return False
            else:
                return False

        new_name = to_snake_case(item_name)
        
        if new_name == item_name:
            return None
            
        new_path = os.path.join(directory, new_name)
        
        try:
            # Case change check for Windows
            if old_path.lower() == new_path.lower():
                temp_name = item_name + ".tmp_rename"
                temp_path = os.path.join(directory, temp_name)
                os.rename(old_path, temp_path)
                os.rename(temp_path, new_path)
                item_type = "Klasör" if is_dir else "Dosya"
                self.root.after(0, lambda t=item_type, f=item_name, n=new_name: self.log(f"[{t}] Değiştirildi (Vaka): {f} -> {n}"))
                return True
            else:
                if os.path.exists(new_path):
                    unique_name = get_unique_name(directory, new_name)
                    new_path = os.path.join(directory, unique_name)
                    new_name = unique_name
                
                os.rename(old_path, new_path)
                item_type = "Klasör" if is_dir else "Dosya"
                self.root.after(0, lambda t=item_type, f=item_name, n=new_name: self.log(f"[{t}] Değiştirildi: {f} -> {n}"))
                return True
        except Exception as e:
            self.root.after(0, lambda f=item_name, err=e: self.log(f"HATA ({f}): {err}"))
            return False

    def finish_process(self, renamed, errors):
        self.log(f"\n--- İŞLEM TAMAMLANDI ---\nBaşarılı: {renamed}\nHatalı: {errors}")
        self.status_var.set("Tamamlandı")
        self.run_btn.config(state="normal")
        self.preview_btn.config(state="normal")
        messagebox.showinfo("Bitti", f"İşlem tamamlandı.\n{renamed} dosya yeniden adlandırıldı.")

if __name__ == "__main__":
    root = tk.Tk()
    app = SnakeCaseApp(root)
    root.mainloop()
