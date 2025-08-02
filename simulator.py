"""
Modul Simulator: Engine Utama Simulasi Memori Virtual
Mengelola memori fisik, proses aktif, algoritma penggantian halaman, dan statistik performa.
"""

from memory import PhysicalMemory
from page_table import ProcessControlBlock, AddressTranslator
from algorithms import FIFOPageReplacement
import time


class VirtualMemorySimulator:
    """
    Engine utama Virtual Memory Simulator.
    Mengelola memori fisik, proses aktif, algoritma penggantian halaman, dan statistik performa.
    """
    
    def __init__(self, total_frames, page_size=1024):
        """
        Inisialisasi simulator memori virtual.
        
        Args:
            total_frames (int): Jumlah total frame di memori fisik
            page_size (int): Ukuran halaman dalam byte (default: 1024)
        """
        self.physical_memory = PhysicalMemory(total_frames)
        self.processes = {}  # Dictionary proses aktif {process_id: PCB}
        self.page_size = page_size
        self.next_process_id = 1
        
        # Translator alamat
        self.address_translator = AddressTranslator(page_size)
        
        # Statistik performa
        self.page_faults = 0
        self.page_hits = 0
        self.total_accesses = 0
        
        # Algoritma penggantian halaman (default ke FIFO)
        self.replacement_algorithm = FIFOPageReplacement()
        
        # Event log untuk GUI
        self.event_log = []
        self.max_log_entries = 1000
        
        # Waktu simulasi
        self.simulation_time = 0
    
    def set_replacement_algorithm(self, algorithm):
        """
        Mengatur algoritma penggantian halaman.
        
        Args:
            algorithm: Instance dari PageReplacementAlgorithm
        """
        self.replacement_algorithm = algorithm
        self.log_event(f"Algoritma penggantian halaman diubah ke {algorithm.__class__.__name__}")
    
    def create_process(self, num_pages=None):
        """
        Membuat PCB dan Page Table baru tanpa mengalokasikan frame (demand paging).
        
        Args:
            num_pages (int): Jumlah halaman virtual untuk proses (opsional)
            
        Returns:
            int: process_id dari proses yang dibuat
        """
        process_id = self.next_process_id
        self.next_process_id += 1
        
        # Buat process control block baru
        pcb = ProcessControlBlock(process_id)
        pcb.creation_time = time.time()
        self.processes[process_id] = pcb
        
        # Log event
        pages_info = f" dengan {num_pages} halaman virtual" if num_pages else ""
        self.log_event(f"Proses {process_id} dibuat{pages_info}")
        
        return process_id
    
    def terminate_process(self, process_id):
        """
        Mencari semua frame yang ditempati oleh process_id, membebaskannya,
        dan menginvalidasi entry page table yang sesuai.
        
        Args:
            process_id (int): ID proses yang akan diterminasi
            
        Returns:
            bool: True jika berhasil, False jika proses tidak ditemukan
        """
        if process_id not in self.processes:
            self.log_event(f"Error: Proses {process_id} tidak ditemukan")
            return False
        
        pcb = self.processes[process_id]
        frames_to_free = []
        
        # Cari semua frame yang ditempati oleh proses ini
        for frame_index in self.physical_memory.get_occupied_frames():
            frame_info = self.physical_memory.get_frame_info(frame_index)
            if frame_info['process_id'] == process_id:
                frames_to_free.append(frame_index)
        
        # Bebaskan semua frame dan update algoritma penggantian halaman
        for frame_index in frames_to_free:
            self.physical_memory.deallocate_frame(frame_index)
            
            # Update algoritma penggantian halaman
            self.replacement_algorithm.on_page_remove(frame_index)
        
        # Hapus proses dari daftar proses aktif
        del self.processes[process_id]
        
        self.log_event(f"Proses {process_id} diterminasi, membebaskan {len(frames_to_free)} frame")
        return True
    
    def access_memory(self, process_id, virtual_address):
        """
        Menghitung nomor halaman, mengecek page table, dan jika halaman invalid (page fault),
        memanggil page fault handler.
        
        Args:
            process_id (int): ID proses yang mengakses memori
            virtual_address (int): Alamat virtual yang diakses
            
        Returns:
            int or None: Alamat fisik hasil translasi, atau None jika gagal
        """
        if process_id not in self.processes:
            self.log_event(f"Error: Proses {process_id} tidak ditemukan")
            return None
        
        self.total_accesses += 1
        
        # Hitung nomor halaman dan offset
        translation_info = self.address_translator.get_translation_info(virtual_address)
        page_number = translation_info['page_number']
        offset = translation_info['offset']
        
        self.log_event(f"Mengakses alamat {virtual_address} untuk P{process_id}...")
        self.log_event(f"  -> Halaman Virtual: {page_number}, Offset: {offset}")
        
        pcb = self.processes[process_id]
        pcb.last_access_time = time.time()
        
        # Cek page table
        self.log_event(f"  -> Mengecek Page Table P{process_id} untuk Halaman {page_number}...")
        physical_address, page_fault = self.address_translator.translate_address(
            virtual_address, pcb.page_table
        )
        
        if page_fault:
            # Page fault
            self.log_event(f"  -> PAGE FAULT! Halaman {page_number} tidak ada di memori.")
            self.log_event(f"  -> Menangani Page Fault...")
            
            frame_number = self.handle_page_fault(process_id, page_number)
            if frame_number is None:
                return None
            
            # Hitung ulang alamat fisik setelah halaman dimuat
            physical_address = self.address_translator.physical_address(frame_number, offset)
        else:
            # Page hit
            self.page_hits += 1
            self.log_event(f"  -> Hit! Halaman ditemukan.")
            
            # Update algoritma penggantian halaman
            frame_number = pcb.page_table.get_frame_number(page_number)
            self.replacement_algorithm.on_page_access(frame_number)
        
        self.log_event(f"  -> Alamat Fisik: {physical_address}")
        return physical_address
    
    def handle_page_fault(self, process_id, page_number):
        """
        Increment fault counter, cari frame (kosong atau dari korban yang dipilih
        algoritma penggantian halaman), muat halaman, dan update page table.
        
        Args:
            process_id (int): ID proses yang mengalami page fault
            page_number (int): Nomor halaman yang menyebabkan page fault
            
        Returns:
            int or None: Nomor frame yang dialokasikan, atau None jika gagal
        """
        self.page_faults += 1
        
        # Cari frame kosong atau pilih korban
        free_frame = self.physical_memory.find_free_frame()
        
        if free_frame is not None:
            # Gunakan frame kosong
            frame_to_use = free_frame
            self.log_event(f"  -> Menggunakan frame kosong {frame_to_use}")
        else:
            # Tidak ada frame kosong, gunakan algoritma penggantian halaman
            victim_frame = self.replacement_algorithm.select_victim(
                self.physical_memory, self.processes
            )
            
            if victim_frame is None:
                self.log_event(f"  -> Error: Tidak ada frame yang tersedia untuk penggantian")
                return None
            
            # Dapatkan info frame korban
            victim_info = self.physical_memory.get_frame_info(victim_frame)
            victim_process_id = victim_info['process_id']
            victim_page = victim_info['page_number']
            
            self.log_event(f"  -> Mengganti frame {victim_frame} (P{victim_process_id}, Halaman {victim_page})")
            
            # Invalidasi halaman korban di page table prosesnya
            if victim_process_id in self.processes:
                victim_pcb = self.processes[victim_process_id]
                victim_pcb.page_table.set_valid_bit(victim_page, False)
            
            frame_to_use = victim_frame
        
        # Alokasikan frame untuk halaman baru
        self.physical_memory.allocate_frame(frame_to_use, process_id, page_number)
        
        # Update page table proses
        pcb = self.processes[process_id]
        pcb.allocate_page(page_number, frame_to_use)
        
        # Update algoritma penggantian halaman
        self.replacement_algorithm.on_page_load(frame_to_use)
        
        self.log_event(f"  -> Halaman {page_number} dimuat ke frame {frame_to_use}")
        
        return frame_to_use
    
    def get_hit_ratio(self):
        """
        Menghitung dan mengembalikan hit ratio.
        
        Returns:
            float: Hit ratio (0.0 - 1.0)
        """
        if self.total_accesses == 0:
            return 0.0
        return self.page_hits / self.total_accesses
    
    def get_fault_ratio(self):
        """
        Menghitung dan mengembalikan fault ratio.
        
        Returns:
            float: Fault ratio (0.0 - 1.0)
        """
        if self.total_accesses == 0:
            return 0.0
        return self.page_faults / self.total_accesses
    
    def get_performance_stats(self):
        """
        Mendapatkan statistik performa lengkap.
        
        Returns:
            dict: Dictionary berisi berbagai statistik performa
        """
        return {
            'total_accesses': self.total_accesses,
            'page_hits': self.page_hits,
            'page_faults': self.page_faults,
            'hit_ratio': self.get_hit_ratio(),
            'fault_ratio': self.get_fault_ratio(),
            'active_processes': len(self.processes),
            'free_frames': self.physical_memory.get_free_frame_count(),
            'occupied_frames': len(self.physical_memory.get_occupied_frames()),
            'total_frames': self.physical_memory.total_frames
        }
    
    def log_event(self, message):
        """
        Menambahkan event ke log.
        
        Args:
            message (str): Pesan yang akan dicatat
        """
        timestamp = time.strftime("%H:%M:%S", time.localtime())
        log_entry = f"[{timestamp}] {message}"
        self.event_log.append(log_entry)
        
        # Jaga ukuran log agar tidak terlalu besar
        if len(self.event_log) > self.max_log_entries:
            self.event_log = self.event_log[-self.max_log_entries//2:]
    
    def get_recent_log(self, num_entries=20):
        """
        Mendapatkan entry log terbaru.
        
        Args:
            num_entries (int): Jumlah entry yang diinginkan
            
        Returns:
            list: Daftar entry log terbaru
        """
        return self.event_log[-num_entries:]
    
    def clear_log(self):
        """
        Menghapus event log.
        """
        self.event_log = []
        self.log_event("Log dibersihkan")
    
    def reset_statistics(self):
        """
        Mereset statistik performa.
        """
        self.page_faults = 0
        self.page_hits = 0
        self.total_accesses = 0
        self.simulation_time = 0
        self.clear_log()
        self.log_event("Statistik direset")
    
    def get_memory_usage_summary(self):
        """
        Mendapatkan ringkasan penggunaan memori.
        
        Returns:
            dict: Ringkasan penggunaan memori
        """
        memory_map = self.physical_memory.get_memory_map()
        process_usage = {}
        
        for frame in memory_map:
            if not frame['is_free']:
                process_id = frame['process_id']
                if process_id not in process_usage:
                    process_usage[process_id] = 0
                process_usage[process_id] += 1
        
        return {
            'total_frames': self.physical_memory.total_frames,
            'free_frames': self.physical_memory.get_free_frame_count(),
            'used_frames': len(self.physical_memory.get_occupied_frames()),
            'process_usage': process_usage,
            'memory_utilization': len(self.physical_memory.get_occupied_frames()) / self.physical_memory.total_frames
        }
    
    def simulate_workload(self, workload):
        """
        Menjalankan simulasi dengan workload yang diberikan.
        
        Args:
            workload (list): Daftar operasi (create_process, access_memory, terminate_process)
            
        Returns:
            dict: Hasil simulasi
        """
        start_time = time.time()
        results = []
        
        for operation in workload:
            op_type = operation['type']
            
            if op_type == 'create_process':
                process_id = self.create_process(operation.get('num_pages'))
                results.append({'operation': 'create_process', 'process_id': process_id})
                
            elif op_type == 'access_memory':
                physical_addr = self.access_memory(
                    operation['process_id'], 
                    operation['virtual_address']
                )
                results.append({
                    'operation': 'access_memory',
                    'process_id': operation['process_id'],
                    'virtual_address': operation['virtual_address'],
                    'physical_address': physical_addr,
                    'page_fault': physical_addr is None
                })
                
            elif op_type == 'terminate_process':
                success = self.terminate_process(operation['process_id'])
                results.append({
                    'operation': 'terminate_process',
                    'process_id': operation['process_id'],
                    'success': success
                })
        
        end_time = time.time()
        simulation_duration = end_time - start_time
        
        return {
            'results': results,
            'duration': simulation_duration,
            'final_stats': self.get_performance_stats(),
            'memory_usage': self.get_memory_usage_summary()
        }


class WorkloadGenerator:
    """
    Kelas untuk menghasilkan workload simulasi secara otomatis.
    """
    
    def __init__(self, simulator):
        """
        Inisialisasi generator workload.
        
        Args:
            simulator: Instance VirtualMemorySimulator
        """
        self.simulator = simulator
    
    def generate_random_workload(self, num_operations=100, num_processes=3):
        """
        Menghasilkan workload acak untuk testing.
        
        Args:
            num_operations (int): Jumlah operasi yang dihasilkan
            num_processes (int): Jumlah maksimal proses
            
        Returns:
            list: Daftar operasi workload
        """
        import random
        
        workload = []
        active_processes = []
        
        # Buat beberapa proses awal
        for i in range(min(num_processes, 3)):
            workload.append({
                'type': 'create_process',
                'num_pages': random.randint(3, 10)
            })
            active_processes.append(i + 1)
        
        # Hasilkan operasi acak
        for _ in range(num_operations):
            if active_processes:
                operation_type = random.choice(['access_memory', 'access_memory', 'access_memory', 'create_process', 'terminate_process'])
            else:
                operation_type = 'create_process'
            
            if operation_type == 'access_memory' and active_processes:
                workload.append({
                    'type': 'access_memory',
                    'process_id': random.choice(active_processes),
                    'virtual_address': random.randint(0, 10240)  # Alamat sampai 10KB
                })
                
            elif operation_type == 'create_process':
                workload.append({
                    'type': 'create_process',
                    'num_pages': random.randint(3, 8)
                })
                active_processes.append(len(active_processes) + 1)
                
            elif operation_type == 'terminate_process' and len(active_processes) > 1:
                process_to_terminate = random.choice(active_processes)
                workload.append({
                    'type': 'terminate_process',
                    'process_id': process_to_terminate
                })
                active_processes.remove(process_to_terminate)
        
        return workload
    
    def generate_sequential_workload(self, process_id, start_address=0, num_accesses=50, step=1024):
        """
        Menghasilkan workload akses sequential.
        
        Args:
            process_id (int): ID proses
            start_address (int): Alamat awal
            num_accesses (int): Jumlah akses
            step (int): Step antar alamat
            
        Returns:
            list: Daftar operasi workload
        """
        workload = []
        
        for i in range(num_accesses):
            address = start_address + (i * step)
            workload.append({
                'type': 'access_memory',
                'process_id': process_id,
                'virtual_address': address
            })
        
        return workload
    
    def generate_locality_workload(self, process_id, hot_spots, num_accesses=100):
        """
        Menghasilkan workload dengan locality of reference.
        
        Args:
            process_id (int): ID proses
            hot_spots (list): Daftar alamat yang sering diakses
            num_accesses (int): Jumlah akses
            
        Returns:
            list: Daftar operasi workload
        """
        import random
        
        workload = []
        
        for _ in range(num_accesses):
            # 80% kemungkinan akses ke hot spot, 20% acak
            if random.random() < 0.8 and hot_spots:
                base_address = random.choice(hot_spots)
                # Akses di sekitar hot spot (±512 bytes)
                address = base_address + random.randint(-512, 512)
                address = max(0, address)  # Pastikan tidak negatif
            else:
                address = random.randint(0, 10240)
            
            workload.append({
                'type': 'access_memory',
                'process_id': process_id,
                'virtual_address': address
            })
        
        return workload
