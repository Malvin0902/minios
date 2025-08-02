"""
Modul GUI: Antarmuka Pengguna untuk Visualisasi Memori Virtual
Menggunakan tkinter untuk membuat interface interaktif dengan kontrol panel,
memory map, dan panel statistik.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import random
import threading
import time

from simulator import VirtualMemorySimulator, WorkloadGenerator
from algorithms import FIFOPageReplacement, LRUPageReplacement, OptimalPageReplacement, ClockPageReplacement


class VirtualMemoryGUI:
    """
    GUI untuk Virtual Memory System Design & Implementation simulator.
    Menampilkan kontrol panel, memory map, dan panel detail/statistik.
    """
    
    def __init__(self, simulator=None):
        """
        Inisialisasi GUI simulator memori virtual.
        
        Args:
            simulator: Instance VirtualMemorySimulator (opsional)
        """
        # Buat simulator jika tidak diberikan
        if simulator is None:
            self.simulator = VirtualMemorySimulator(total_frames=16, page_size=1024)
        else:
            self.simulator = simulator
        
        # Setup GUI
        self.root = tk.Tk()
        self.root.title("Virtual Memory System Design & Implementation")
        self.root.geometry("1400x900")
        self.root.minsize(1200, 800)
        
        # Warna untuk proses yang berbeda
        self.process_colors = [
            "#FFB6C1", "#87CEEB", "#98FB98", "#DDA0DD", "#F0E68C",
            "#FFA07A", "#20B2AA", "#87CEFA", "#DEB887", "#FF69B4",
            "#F0F8FF", "#E6E6FA", "#FFF8DC", "#F5DEB3", "#D3D3D3"
        ]
        
        # Komponen GUI
        self.memory_frame_labels = []
        self.page_table_tree = None
        self.log_text = None
        self.stats_labels = {}
        self.animation_running = False
        
        # Workload generator
        self.workload_generator = WorkloadGenerator(self.simulator)
        
        self.setup_gui()
        self.update_all_displays()
    
    def setup_gui(self):
        """
        Setup layout utama GUI.
        """
        # Container utama dengan scrollbar
        main_canvas = tk.Canvas(self.root)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=main_canvas.yview)
        scrollable_frame = ttk.Frame(main_canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        
        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)
        
        # Layout utama
        main_frame = ttk.Frame(scrollable_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Panel kiri: Kontrol dan Memory Map
        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Panel kanan: Detail dan Statistik
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # Setup panel individual
        self.setup_control_panel(left_frame)
        self.setup_memory_map(left_frame)
        self.setup_details_panel(right_frame)
        self.setup_stats_panel(right_frame)
        self.setup_log_panel(right_frame)
        self.setup_workload_panel(right_frame)
        
        # Pack canvas dan scrollbar
        main_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def setup_control_panel(self, parent):
        """
        Setup panel kontrol untuk manajemen proses dan akses memori.
        """
        control_frame = ttk.LabelFrame(parent, text="Control Panel", padding=10)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Manajemen proses
        process_frame = ttk.LabelFrame(control_frame, text="Process Management", padding=5)
        process_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Buat proses
        create_frame = ttk.Frame(process_frame)
        create_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(create_frame, text="Jumlah Halaman:").pack(side=tk.LEFT)
        self.pages_entry = ttk.Entry(create_frame, width=10)
        self.pages_entry.pack(side=tk.LEFT, padx=(5, 10))
        self.pages_entry.insert(0, "5")
        
        ttk.Button(create_frame, text="Buat Proses", 
                  command=self.create_process).pack(side=tk.LEFT, padx=5)
        
        # Terminasi proses
        terminate_frame = ttk.Frame(process_frame)
        terminate_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(terminate_frame, text="Process ID:").pack(side=tk.LEFT)
        self.terminate_entry = ttk.Entry(terminate_frame, width=10)
        self.terminate_entry.pack(side=tk.LEFT, padx=(5, 10))
        
        ttk.Button(terminate_frame, text="Terminasi Proses", 
                  command=self.terminate_process).pack(side=tk.LEFT, padx=5)
        
        # Akses memori
        memory_frame = ttk.LabelFrame(control_frame, text="Memory Access", padding=5)
        memory_frame.pack(fill=tk.X, pady=(0, 10))
        
        access_controls = ttk.Frame(memory_frame)
        access_controls.pack(fill=tk.X, pady=2)
        
        ttk.Label(access_controls, text="Process ID:").pack(side=tk.LEFT)
        self.process_id_entry = ttk.Entry(access_controls, width=10)
        self.process_id_entry.pack(side=tk.LEFT, padx=(5, 10))
        
        ttk.Label(access_controls, text="Alamat Virtual:").pack(side=tk.LEFT)
        self.address_entry = ttk.Entry(access_controls, width=10)
        self.address_entry.pack(side=tk.LEFT, padx=(5, 10))
        
        ttk.Button(access_controls, text="Akses Memori", 
                  command=self.access_memory).pack(side=tk.LEFT, padx=5)
        
        # Algoritma penggantian halaman
        algorithm_frame = ttk.LabelFrame(control_frame, text="Page Replacement Algorithm", padding=5)
        algorithm_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.algorithm_var = tk.StringVar(value="FIFO")
        algorithm_combo = ttk.Combobox(algorithm_frame, textvariable=self.algorithm_var,
                                     values=["FIFO", "LRU", "Optimal", "Clock"],
                                     state="readonly", width=15)
        algorithm_combo.pack(side=tk.LEFT, pady=2)
        algorithm_combo.bind("<<ComboboxSelected>>", self.change_algorithm)
        
        # Tombol kontrol
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="Reset Statistik", 
                  command=self.reset_statistics).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Hapus Log", 
                  command=self.clear_log).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Akses Acak", 
                  command=self.generate_random_access).pack(side=tk.LEFT, padx=5)
    
    def setup_memory_map(self, parent):
        """
        Setup tampilan memory map visual.
        """
        memory_frame = ttk.LabelFrame(parent, text="Physical Memory Map", padding=10)
        memory_frame.pack(fill=tk.BOTH, expand=True)
        
        # Info memori
        info_frame = ttk.Frame(memory_frame)
        info_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.memory_info_label = ttk.Label(info_frame, text="", font=('Arial', 10))
        self.memory_info_label.pack()
        
        # Grid frame
        self.memory_grid = ttk.Frame(memory_frame)
        self.memory_grid.pack(fill=tk.BOTH, expand=True)
        
        self.draw_memory_map()
    
    def setup_details_panel(self, parent):
        """
        Setup panel detail dengan visualisasi page table.
        """
        details_frame = ttk.LabelFrame(parent, text="Page Table Details", padding=10)
        details_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Pemilihan proses untuk page table
        selection_frame = ttk.Frame(details_frame)
        selection_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(selection_frame, text="Tampilkan Page Table untuk Proses:").pack(side=tk.LEFT)
        self.page_table_process_var = tk.StringVar()
        self.page_table_combo = ttk.Combobox(selection_frame, 
                                           textvariable=self.page_table_process_var,
                                           state="readonly", width=10)
        self.page_table_combo.pack(side=tk.LEFT, padx=(5, 10))
        self.page_table_combo.bind("<<ComboboxSelected>>", self.update_page_table_display)
        
        ttk.Button(selection_frame, text="Refresh", 
                  command=self.update_page_table_display).pack(side=tk.LEFT)
        
        # Tampilan page table
        self.visualize_page_table(details_frame)
    
    def setup_stats_panel(self, parent):
        """
        Setup panel statistik performa.
        """
        stats_frame = ttk.LabelFrame(parent, text="Performance Statistics", padding=10)
        stats_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Frame untuk statistik dalam 2 kolom
        stats_grid = ttk.Frame(stats_frame)
        stats_grid.pack(fill=tk.X)
        
        # Kolom kiri
        left_stats = ttk.Frame(stats_grid)
        left_stats.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Kolom kanan
        right_stats = ttk.Frame(stats_grid)
        right_stats.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # Buat label statistik
        self.stats_labels['faults'] = ttk.Label(left_stats, text="Page Faults: 0", font=('Arial', 10))
        self.stats_labels['faults'].pack(anchor=tk.W, pady=2)
        
        self.stats_labels['hits'] = ttk.Label(left_stats, text="Page Hits: 0", font=('Arial', 10))
        self.stats_labels['hits'].pack(anchor=tk.W, pady=2)
        
        self.stats_labels['ratio'] = ttk.Label(left_stats, text="Hit Ratio: 0.00%", font=('Arial', 10))
        self.stats_labels['ratio'].pack(anchor=tk.W, pady=2)
        
        self.stats_labels['processes'] = ttk.Label(right_stats, text="Proses Aktif: 0", font=('Arial', 10))
        self.stats_labels['processes'].pack(anchor=tk.W, pady=2)
        
        self.stats_labels['free_frames'] = ttk.Label(right_stats, text="Frame Kosong: 0", font=('Arial', 10))
        self.stats_labels['free_frames'].pack(anchor=tk.W, pady=2)
        
        self.stats_labels['total_accesses'] = ttk.Label(right_stats, text="Total Akses: 0", font=('Arial', 10))
        self.stats_labels['total_accesses'].pack(anchor=tk.W, pady=2)
    
    def setup_log_panel(self, parent):
        """
        Setup panel log real-time.
        """
        log_frame = ttk.LabelFrame(parent, text="Real-time Log", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Buat scrolled text widget untuk log
        self.log_text = scrolledtext.ScrolledText(log_frame, height=12, width=50, 
                                                 font=('Courier', 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)
    
    def setup_workload_panel(self, parent):
        """
        Setup panel untuk simulasi workload otomatis.
        """
        workload_frame = ttk.LabelFrame(parent, text="Workload Simulation", padding=10)
        workload_frame.pack(fill=tk.X)
        
        # Kontrol workload
        control_frame = ttk.Frame(workload_frame)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(control_frame, text="Operasi:").pack(side=tk.LEFT)
        self.workload_ops_entry = ttk.Entry(control_frame, width=8)
        self.workload_ops_entry.pack(side=tk.LEFT, padx=(5, 10))
        self.workload_ops_entry.insert(0, "50")
        
        ttk.Button(control_frame, text="Simulasi Acak", 
                  command=self.run_random_simulation).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(control_frame, text="Stop Simulasi", 
                  command=self.stop_simulation).pack(side=tk.LEFT, padx=5)
    
    def draw_memory_map(self):
        """
        Membuat grid widget Label yang merepresentasikan frame fisik.
        """
        # Hapus frame yang ada
        for widget in self.memory_grid.winfo_children():
            widget.destroy()
        self.memory_frame_labels = []
        
        total_frames = self.simulator.physical_memory.total_frames
        
        # Hitung dimensi grid (usahakan persegi)
        cols = int((total_frames ** 0.5)) + 1
        rows = (total_frames + cols - 1) // cols
        
        for i in range(total_frames):
            row = i // cols
            col = i % cols
            
            frame_label = tk.Label(self.memory_grid, text=f"Frame {i}\\nKOSONG", 
                                 relief=tk.RAISED, borderwidth=2, width=12, height=3,
                                 bg="lightgray", font=('Arial', 8))
            frame_label.grid(row=row, column=col, padx=1, pady=1)
            
            # Bind event untuk klik
            frame_label.bind("<Button-1>", lambda e, idx=i: self.on_frame_click(idx))
            
            self.memory_frame_labels.append(frame_label)
    
    def visualize_page_table(self, parent):
        """
        Menampilkan isi page table dalam format yang jelas.
        """
        # Buat treeview untuk page table
        columns = ('Halaman #', 'Frame #', 'Valid Bit')
        self.page_table_tree = ttk.Treeview(parent, columns=columns, show='headings', height=8)
        
        # Definisikan heading
        for col in columns:
            self.page_table_tree.heading(col, text=col)
            self.page_table_tree.column(col, width=80, anchor=tk.CENTER)
        
        # Tambahkan scrollbar
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.page_table_tree.yview)
        self.page_table_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack treeview dan scrollbar
        tree_frame = ttk.Frame(parent)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        self.page_table_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def update_memory_map(self):
        """
        Update tampilan memory map.
        """
        memory_map = self.simulator.physical_memory.get_memory_map()
        
        for i, frame_info in enumerate(memory_map):
            if i < len(self.memory_frame_labels):
                label = self.memory_frame_labels[i]
                
                if frame_info['is_free']:
                    label.config(text=f"Frame {i}\\nKOSONG", bg="lightgray")
                else:
                    process_id = frame_info['process_id']
                    page_number = frame_info['page_number']
                    
                    # Gunakan warna berbeda untuk proses berbeda
                    color_index = (process_id - 1) % len(self.process_colors)
                    bg_color = self.process_colors[color_index]
                    
                    label.config(text=f"Frame {i}\\nP{process_id}-Hal{page_number}", 
                               bg=bg_color)
        
        # Update info memori
        stats = self.simulator.get_memory_usage_summary()
        info_text = f"Total: {stats['total_frames']} | Kosong: {stats['free_frames']} | Terpakai: {stats['used_frames']} | Utilisasi: {stats['memory_utilization']:.1%}"
        self.memory_info_label.config(text=info_text)
    
    def update_page_table_display(self, event=None):
        """
        Update tampilan page table untuk proses yang dipilih.
        """
        # Hapus item yang ada
        for item in self.page_table_tree.get_children():
            self.page_table_tree.delete(item)
        
        process_id_str = self.page_table_process_var.get()
        if not process_id_str:
            return
        
        try:
            process_id = int(process_id_str)
            if process_id in self.simulator.processes:
                pcb = self.simulator.processes[process_id]
                page_entries = pcb.page_table.get_all_entries()
                
                for page_num, entry in sorted(page_entries.items()):
                    frame_num = entry['frame_number']
                    valid = "Ya" if entry['valid'] else "Tidak"
                    
                    self.page_table_tree.insert('', tk.END, values=(page_num, frame_num, valid))
        except ValueError:
            pass
    
    def update_stats_display(self):
        """
        Update tampilan statistik performa.
        """
        stats = self.simulator.get_performance_stats()
        
        self.stats_labels['faults'].config(text=f"Page Faults: {stats['page_faults']}")
        self.stats_labels['hits'].config(text=f"Page Hits: {stats['page_hits']}")
        self.stats_labels['ratio'].config(text=f"Hit Ratio: {stats['hit_ratio']*100:.2f}%")
        self.stats_labels['processes'].config(text=f"Proses Aktif: {stats['active_processes']}")
        self.stats_labels['free_frames'].config(text=f"Frame Kosong: {stats['free_frames']}")
        self.stats_labels['total_accesses'].config(text=f"Total Akses: {stats['total_accesses']}")
    
    def update_log_display(self):
        """
        Update tampilan log real-time.
        """
        recent_log = self.simulator.get_recent_log(30)
        
        self.log_text.delete(1.0, tk.END)
        for entry in recent_log:
            self.log_text.insert(tk.END, entry + "\\n")
        
        # Auto-scroll ke bawah
        self.log_text.see(tk.END)
    
    def update_process_combo(self):
        """
        Update combo box pemilihan proses.
        """
        process_ids = [str(pid) for pid in self.simulator.processes.keys()]
        self.page_table_combo['values'] = process_ids
        
        # Jika seleksi saat ini tidak valid lagi, hapus
        current = self.page_table_process_var.get()
        if current not in process_ids:
            self.page_table_process_var.set('')
    
    def update_all_displays(self):
        """
        Update semua tampilan GUI.
        """
        self.update_memory_map()
        self.update_stats_display()
        self.update_log_display()
        self.update_process_combo()
        self.update_page_table_display()
    
    # Callback untuk kontrol panel
    def create_process(self):
        """
        Membuat proses baru.
        """
        try:
            num_pages = int(self.pages_entry.get())
            if num_pages <= 0:
                raise ValueError("Jumlah halaman harus positif")
            
            process_id = self.simulator.create_process(num_pages)
            messagebox.showinfo("Berhasil", f"Proses {process_id} dibuat dengan {num_pages} halaman")
            
            self.update_all_displays()
            
        except ValueError as e:
            messagebox.showerror("Error", f"Input tidak valid: {e}")
    
    def terminate_process(self):
        """
        Menghentikan proses.
        """
        try:
            process_id = int(self.terminate_entry.get())
            success = self.simulator.terminate_process(process_id)
            
            if success:
                messagebox.showinfo("Berhasil", f"Proses {process_id} diterminasi")
            else:
                messagebox.showerror("Error", f"Proses {process_id} tidak ditemukan")
            
            self.update_all_displays()
            
        except ValueError:
            messagebox.showerror("Error", "Process ID tidak valid")
    
    def access_memory(self):
        """
        Mengakses memori pada alamat virtual yang ditentukan.
        """
        try:
            process_id = int(self.process_id_entry.get())
            virtual_address = int(self.address_entry.get())
            
            if virtual_address < 0:
                raise ValueError("Alamat virtual harus non-negatif")
            
            physical_address = self.simulator.access_memory(process_id, virtual_address)
            
            if physical_address is not None:
                messagebox.showinfo("Akses Memori", 
                                  f"Alamat Virtual {virtual_address} -> Alamat Fisik {physical_address}")
            else:
                messagebox.showerror("Error", "Akses memori gagal")
            
            self.update_all_displays()
            
        except ValueError as e:
            messagebox.showerror("Error", f"Input tidak valid: {e}")
    
    def change_algorithm(self, event=None):
        """
        Mengubah algoritma penggantian halaman.
        """
        algorithm = self.algorithm_var.get()
        
        if algorithm == "FIFO":
            self.simulator.set_replacement_algorithm(FIFOPageReplacement())
        elif algorithm == "LRU":
            self.simulator.set_replacement_algorithm(LRUPageReplacement())
        elif algorithm == "Optimal":
            self.simulator.set_replacement_algorithm(OptimalPageReplacement())
        elif algorithm == "Clock":
            total_frames = self.simulator.physical_memory.total_frames
            self.simulator.set_replacement_algorithm(ClockPageReplacement(total_frames))
        
        self.update_log_display()
    
    def reset_statistics(self):
        """
        Reset statistik performa.
        """
        self.simulator.reset_statistics()
        self.update_all_displays()
        messagebox.showinfo("Berhasil", "Statistik direset")
    
    def clear_log(self):
        """
        Hapus tampilan log.
        """
        self.simulator.clear_log()
        self.update_log_display()
    
    def generate_random_access(self):
        """
        Generate akses memori acak untuk testing.
        """
        if not self.simulator.processes:
            messagebox.showwarning("Peringatan", "Tidak ada proses aktif. Buat proses terlebih dahulu.")
            return
        
        # Pilih proses dan alamat acak
        process_id = random.choice(list(self.simulator.processes.keys()))
        virtual_address = random.randint(0, 10240)  # Alamat acak sampai 10KB
        
        self.process_id_entry.delete(0, tk.END)
        self.process_id_entry.insert(0, str(process_id))
        
        self.address_entry.delete(0, tk.END)
        self.address_entry.insert(0, str(virtual_address))
        
        self.access_memory()
    
    def on_frame_click(self, frame_index):
        """
        Handle klik pada frame memori.
        """
        frame_info = self.simulator.physical_memory.get_frame_info(frame_index)
        
        if frame_info['is_free']:
            info = f"Frame {frame_index}: KOSONG"
        else:
            info = f"Frame {frame_index}: Proses {frame_info['process_id']}, Halaman {frame_info['page_number']}"
        
        messagebox.showinfo("Informasi Frame", info)
    
    def run_random_simulation(self):
        """
        Menjalankan simulasi workload acak.
        """
        if self.animation_running:
            return
        
        try:
            num_operations = int(self.workload_ops_entry.get())
            if num_operations <= 0:
                raise ValueError("Jumlah operasi harus positif")
            
            self.animation_running = True
            
            # Jalankan simulasi di thread terpisah
            def run_simulation():
                workload = self.workload_generator.generate_random_workload(num_operations, 3)
                
                for operation in workload:
                    if not self.animation_running:
                        break
                    
                    # Eksekusi operasi
                    if operation['type'] == 'create_process':
                        self.simulator.create_process(operation['num_pages'])
                    elif operation['type'] == 'access_memory':
                        self.simulator.access_memory(operation['process_id'], operation['virtual_address'])
                    elif operation['type'] == 'terminate_process':
                        self.simulator.terminate_process(operation['process_id'])
                    
                    # Update GUI di main thread
                    self.root.after(0, self.update_all_displays)
                    
                    # Delay untuk animasi
                    time.sleep(0.5)
                
                self.animation_running = False
            
            thread = threading.Thread(target=run_simulation)
            thread.daemon = True
            thread.start()
            
        except ValueError as e:
            messagebox.showerror("Error", f"Input tidak valid: {e}")
    
    def stop_simulation(self):
        """
        Menghentikan simulasi yang sedang berjalan.
        """
        self.animation_running = False
    
    def run(self):
        """
        Memulai GUI main loop.
        """
        self.root.mainloop()


def main():
    """
    Fungsi utama untuk menjalankan Virtual Memory Simulator.
    1. Buat instance Simulator engine
    2. Buat dan build main GUI window
    3. Mulai tkinter main event loop
    """
    
    # Buat simulator dengan 16 frame dan ukuran halaman 1KB
    simulator = VirtualMemorySimulator(total_frames=16, page_size=1024)
    
    # Buat dan jalankan GUI
    gui = VirtualMemoryGUI(simulator)
    
    # Buat beberapa proses awal untuk demonstrasi
    simulator.create_process(5)  # Proses 1 dengan 5 halaman
    simulator.create_process(3)  # Proses 2 dengan 3 halaman
    
    # Update tampilan GUI
    gui.update_all_displays()
    
    # Mulai GUI
    gui.run()


if __name__ == "__main__":
    # Jalankan versi GUI
    main()
