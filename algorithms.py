"""
Modul Algorithms: Implementasi Algoritma Penggantian Halaman
Berisi implementasi FIFO, LRU, Optimal, dan Clock untuk page replacement.
"""


class PageReplacementAlgorithm:
    """
    Kelas dasar untuk algoritma penggantian halaman.
    Semua algoritma harus mengimplementasikan method select_victim.
    """
    
    def __init__(self):
        """
        Inisialisasi algoritma penggantian halaman.
        """
        pass
    
    def select_victim(self, physical_memory, processes):
        """
        Memilih frame korban untuk diganti.
        Harus diimplementasikan oleh subclass.
        
        Args:
            physical_memory: Instance PhysicalMemory
            processes: Dictionary proses aktif
            
        Returns:
            int or None: Indeks frame yang dipilih sebagai korban
        """
        raise NotImplementedError("Subclass harus mengimplementasikan method select_victim")
    
    def on_page_access(self, frame_index):
        """
        Dipanggil ketika halaman diakses (untuk algoritma yang memerlukan tracking).
        
        Args:
            frame_index (int): Indeks frame yang diakses
        """
        pass
    
    def on_page_load(self, frame_index):
        """
        Dipanggil ketika halaman dimuat ke frame (untuk algoritma yang memerlukan tracking).
        
        Args:
            frame_index (int): Indeks frame yang dimuat
        """
        pass
    
    def on_page_remove(self, frame_index):
        """
        Dipanggil ketika halaman dihapus dari frame.
        
        Args:
            frame_index (int): Indeks frame yang dihapus
        """
        pass


class FIFOPageReplacement(PageReplacementAlgorithm):
    """
    Algoritma FIFO (First In, First Out) page replacement.
    Menggunakan queue untuk melacak urutan alokasi frame.
    """
    
    def __init__(self):
        """
        Inisialisasi algoritma FIFO.
        """
        super().__init__()
        self.frame_queue = []  # Queue untuk melacak urutan alokasi frame
    
    def add_frame(self, frame_index):
        """
        Menambahkan frame ke queue FIFO.
        
        Args:
            frame_index (int): Indeks frame yang ditambahkan
        """
        if frame_index not in self.frame_queue:
            self.frame_queue.append(frame_index)
    
    def remove_frame(self, frame_index):
        """
        Menghapus frame dari queue FIFO.
        
        Args:
            frame_index (int): Indeks frame yang dihapus
        """
        if frame_index in self.frame_queue:
            self.frame_queue.remove(frame_index)
    
    def select_victim(self, physical_memory, processes):
        """
        Memilih frame tertua (pertama di queue) sebagai korban.
        
        Args:
            physical_memory: Instance PhysicalMemory
            processes: Dictionary proses aktif
            
        Returns:
            int or None: Indeks frame korban
        """
        occupied_frames = physical_memory.get_occupied_frames()
        
        # Cari frame tertua yang masih terisi
        for frame_index in self.frame_queue:
            if frame_index in occupied_frames:
                return frame_index
        
        # Jika tidak ada frame di queue, kembalikan frame terisi pertama
        return occupied_frames[0] if occupied_frames else None
    
    def on_page_load(self, frame_index):
        """
        Menambahkan frame ke queue saat halaman dimuat.
        
        Args:
            frame_index (int): Indeks frame yang dimuat
        """
        self.add_frame(frame_index)
    
    def on_page_remove(self, frame_index):
        """
        Menghapus frame dari queue saat halaman dihapus.
        
        Args:
            frame_index (int): Indeks frame yang dihapus
        """
        self.remove_frame(frame_index)


class LRUPageReplacement(PageReplacementAlgorithm):
    """
    Algoritma LRU (Least Recently Used) page replacement.
    Melacak urutan akses untuk memilih frame yang paling lama tidak digunakan.
    """
    
    def __init__(self):
        """
        Inisialisasi algoritma LRU.
        """
        super().__init__()
        self.access_order = []  # List untuk melacak urutan akses (terbaru di akhir)
    
    def access_frame(self, frame_index):
        """
        Memperbarui urutan akses saat frame diakses.
        
        Args:
            frame_index (int): Indeks frame yang diakses
        """
        if frame_index in self.access_order:
            self.access_order.remove(frame_index)
        self.access_order.append(frame_index)
    
    def remove_frame(self, frame_index):
        """
        Menghapus frame dari tracking akses.
        
        Args:
            frame_index (int): Indeks frame yang dihapus
        """
        if frame_index in self.access_order:
            self.access_order.remove(frame_index)
    
    def select_victim(self, physical_memory, processes):
        """
        Memilih frame yang paling lama tidak digunakan sebagai korban.
        
        Args:
            physical_memory: Instance PhysicalMemory
            processes: Dictionary proses aktif
            
        Returns:
            int or None: Indeks frame korban
        """
        occupied_frames = physical_memory.get_occupied_frames()
        
        # Cari frame yang paling lama tidak digunakan yang masih terisi
        for frame_index in self.access_order:
            if frame_index in occupied_frames:
                return frame_index
        
        # Jika tidak ada frame di access order, kembalikan frame terisi pertama
        return occupied_frames[0] if occupied_frames else None
    
    def on_page_access(self, frame_index):
        """
        Memperbarui urutan akses saat halaman diakses.
        
        Args:
            frame_index (int): Indeks frame yang diakses
        """
        self.access_frame(frame_index)
    
    def on_page_load(self, frame_index):
        """
        Menambahkan frame ke tracking saat halaman dimuat.
        
        Args:
            frame_index (int): Indeks frame yang dimuat
        """
        self.access_frame(frame_index)
    
    def on_page_remove(self, frame_index):
        """
        Menghapus frame dari tracking saat halaman dihapus.
        
        Args:
            frame_index (int): Indeks frame yang dihapus
        """
        self.remove_frame(frame_index)


class OptimalPageReplacement(PageReplacementAlgorithm):
    """
    Algoritma Optimal page replacement.
    Melihat ke depan dalam reference string untuk memilih frame yang akan digunakan
    paling jauh di masa depan.
    """
    
    def __init__(self, reference_string=None):
        """
        Inisialisasi algoritma Optimal.
        
        Args:
            reference_string (list): Daftar referensi halaman di masa depan
        """
        super().__init__()
        self.reference_string = reference_string or []
        self.current_position = 0
    
    def set_reference_string(self, reference_string):
        """
        Mengatur reference string untuk algoritma optimal.
        
        Args:
            reference_string (list): Daftar referensi halaman
        """
        self.reference_string = reference_string
        self.current_position = 0
    
    def advance_position(self):
        """
        Memajukan posisi saat ini dalam reference string.
        """
        self.current_position += 1
    
    def select_victim(self, physical_memory, processes):
        """
        Memilih frame yang akan digunakan paling jauh di masa depan.
        
        Args:
            physical_memory: Instance PhysicalMemory
            processes: Dictionary proses aktif
            
        Returns:
            int or None: Indeks frame korban
        """
        occupied_frames = physical_memory.get_occupied_frames()
        
        if not occupied_frames:
            return None
        
        # Cari frame mana yang akan diakses paling jauh di masa depan
        farthest_access = -1
        victim_frame = occupied_frames[0]
        
        for frame_index in occupied_frames:
            frame_info = physical_memory.get_frame_info(frame_index)
            process_id = frame_info['process_id']
            page_number = frame_info['page_number']
            
            # Lihat ke depan dalam reference string
            next_access = float('inf')
            for i in range(self.current_position + 1, len(self.reference_string)):
                ref_process_id, ref_page = self.reference_string[i]
                if ref_process_id == process_id and ref_page == page_number:
                    next_access = i
                    break
            
            if next_access > farthest_access:
                farthest_access = next_access
                victim_frame = frame_index
        
        return victim_frame
    
    def get_future_accesses(self, frame_index, physical_memory):
        """
        Mendapatkan kapan frame akan diakses selanjutnya.
        
        Args:
            frame_index (int): Indeks frame
            physical_memory: Instance PhysicalMemory
            
        Returns:
            list: Daftar posisi akses di masa depan
        """
        frame_info = physical_memory.get_frame_info(frame_index)
        if not frame_info:
            return []
        
        process_id = frame_info['process_id']
        page_number = frame_info['page_number']
        future_accesses = []
        
        for i in range(self.current_position + 1, len(self.reference_string)):
            ref_process_id, ref_page = self.reference_string[i]
            if ref_process_id == process_id and ref_page == page_number:
                future_accesses.append(i)
        
        return future_accesses


class ClockPageReplacement(PageReplacementAlgorithm):
    """
    Algoritma Clock page replacement.
    Menggunakan circular buffer dan use-bit untuk memilih korban.
    """
    
    def __init__(self, total_frames):
        """
        Inisialisasi algoritma Clock.
        
        Args:
            total_frames (int): Jumlah total frame di memori
        """
        super().__init__()
        self.total_frames = total_frames
        self.use_bits = [False] * total_frames  # Use bit untuk setiap frame
        self.clock_hand = 0  # Posisi saat ini dari jarum jam
    
    def access_frame(self, frame_index):
        """
        Mengatur use bit saat frame diakses.
        
        Args:
            frame_index (int): Indeks frame yang diakses
        """
        if frame_index < self.total_frames:
            self.use_bits[frame_index] = True
    
    def select_victim(self, physical_memory, processes):
        """
        Memilih korban menggunakan algoritma clock.
        
        Args:
            physical_memory: Instance PhysicalMemory
            processes: Dictionary proses aktif
            
        Returns:
            int or None: Indeks frame korban
        """
        occupied_frames = physical_memory.get_occupied_frames()
        
        if not occupied_frames:
            return None
        
        # Algoritma clock: sweep sampai menemukan frame dengan use_bit = 0
        attempts = 0
        max_attempts = self.total_frames * 2  # Cegah infinite loop
        
        while attempts < max_attempts:
            # Cek apakah frame saat ini terisi
            if self.clock_hand in occupied_frames:
                if not self.use_bits[self.clock_hand]:
                    # Korban ditemukan: frame terisi dengan use_bit = 0
                    victim = self.clock_hand
                    self.clock_hand = (self.clock_hand + 1) % self.total_frames
                    return victim
                else:
                    # Hapus use bit dan pindah ke frame berikutnya
                    self.use_bits[self.clock_hand] = False
            
            # Pindahkan jarum jam
            self.clock_hand = (self.clock_hand + 1) % self.total_frames
            attempts += 1
        
        # Fallback: kembalikan frame terisi pertama
        return occupied_frames[0]
    
    def on_page_access(self, frame_index):
        """
        Mengatur use bit saat halaman diakses.
        
        Args:
            frame_index (int): Indeks frame yang diakses
        """
        self.access_frame(frame_index)
    
    def on_page_load(self, frame_index):
        """
        Mengatur use bit saat halaman dimuat.
        
        Args:
            frame_index (int): Indeks frame yang dimuat
        """
        self.access_frame(frame_index)
    
    def reset_use_bit(self, frame_index):
        """
        Mereset use bit untuk frame tertentu.
        
        Args:
            frame_index (int): Indeks frame
        """
        if frame_index < self.total_frames:
            self.use_bits[frame_index] = False
    
    def get_clock_state(self):
        """
        Mendapatkan state saat ini dari algoritma clock.
        
        Returns:
            dict: Informasi state clock termasuk use bits dan posisi jarum
        """
        return {
            'clock_hand': self.clock_hand,
            'use_bits': self.use_bits.copy(),
            'total_frames': self.total_frames
        }


class AlgorithmComparator:
    """
    Kelas untuk membandingkan performa berbagai algoritma penggantian halaman.
    """
    
    def __init__(self):
        """
        Inisialisasi comparator.
        """
        self.results = {}
    
    def compare_algorithms(self, algorithms, reference_string, total_frames):
        """
        Membandingkan performa beberapa algoritma dengan reference string yang sama.
        
        Args:
            algorithms (dict): Dictionary algoritma {nama: instance}
            reference_string (list): Daftar referensi halaman
            total_frames (int): Jumlah frame yang tersedia
            
        Returns:
            dict: Hasil perbandingan untuk setiap algoritma
        """
        results = {}
        
        for name, algorithm in algorithms.items():
            # Simulasi algoritma dengan reference string
            page_faults = self._simulate_algorithm(algorithm, reference_string, total_frames)
            results[name] = {
                'page_faults': page_faults,
                'hit_ratio': 1 - (page_faults / len(reference_string)) if reference_string else 0
            }
        
        return results
    
    def _simulate_algorithm(self, algorithm, reference_string, total_frames):
        """
        Simulasi algoritma dengan reference string tertentu.
        
        Args:
            algorithm: Instance algoritma
            reference_string (list): Daftar referensi halaman
            total_frames (int): Jumlah frame yang tersedia
            
        Returns:
            int: Jumlah page fault yang terjadi
        """
        # Implementasi simulasi sederhana
        # Ini adalah template yang perlu diisi dengan logika simulasi lengkap
        page_faults = 0
        loaded_pages = set()
        
        for reference in reference_string:
            if reference not in loaded_pages:
                page_faults += 1
                if len(loaded_pages) >= total_frames:
                    # Perlu mengganti halaman (simplified)
                    loaded_pages.pop()
                loaded_pages.add(reference)
        
        return page_faults
