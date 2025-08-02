"""
Modul Memory: Manajemen Memori Fisik dan Virtual
Menangani alokasi frame fisik, bitmap frame kosong, dan operasi dasar memori.
"""


class PhysicalMemory:
    """
    Kelas PhysicalMemory merepresentasikan memori fisik sebagai array frame.
    Setiap frame dapat menyimpan satu halaman dari proses tertentu.
    Menggunakan bitmap untuk tracking frame yang kosong/terisi.
    """
    
    def __init__(self, total_frames):
        """
        Inisialisasi memori fisik dengan jumlah frame tertentu.
        
        Args:
            total_frames (int): Jumlah total frame di memori fisik
        """
        self.total_frames = total_frames
        # Setiap frame berisi dictionary dengan process_id dan page_number
        # None menandakan frame kosong
        self.frames = [{'process_id': None, 'page_number': None} 
                      for _ in range(total_frames)]
        # Bitmap untuk tracking frame kosong (True = kosong, False = terisi)
        self.free_bitmap = [True] * total_frames
        self.free_frame_count = total_frames
    
    def find_free_frame(self):
        """
        Mencari dan mengembalikan indeks frame yang kosong.
        
        Returns:
            int or None: Indeks frame kosong, atau None jika tidak ada
        """
        for i in range(self.total_frames):
            if self.free_bitmap[i]:
                return i
        return None
    
    def allocate_frame(self, frame_index, process_id, page_number):
        """
        Mengalokasikan frame tertentu untuk proses dan halaman spesifik.
        
        Args:
            frame_index (int): Indeks frame yang akan dialokasikan
            process_id (int): ID proses yang memiliki halaman
            page_number (int): Nomor halaman virtual
            
        Returns:
            bool: True jika berhasil, False jika gagal
        """
        if frame_index < self.total_frames and self.free_bitmap[frame_index]:
            self.frames[frame_index] = {
                'process_id': process_id,
                'page_number': page_number
            }
            self.free_bitmap[frame_index] = False
            self.free_frame_count -= 1
            return True
        return False
    
    def deallocate_frame(self, frame_index):
        """
        Membebaskan frame tertentu.
        
        Args:
            frame_index (int): Indeks frame yang akan dibebaskan
            
        Returns:
            bool: True jika berhasil, False jika gagal
        """
        if frame_index < self.total_frames and not self.free_bitmap[frame_index]:
            self.frames[frame_index] = {'process_id': None, 'page_number': None}
            self.free_bitmap[frame_index] = True
            self.free_frame_count += 1
            return True
        return False
    
    def get_frame_info(self, frame_index):
        """
        Mendapatkan informasi tentang frame tertentu.
        
        Args:
            frame_index (int): Indeks frame
            
        Returns:
            dict: Informasi frame (copy), atau None jika indeks tidak valid
        """
        if frame_index < self.total_frames:
            return self.frames[frame_index].copy()
        return None
    
    def get_free_frame_count(self):
        """
        Mendapatkan jumlah frame yang kosong.
        
        Returns:
            int: Jumlah frame kosong
        """
        return self.free_frame_count
    
    def get_occupied_frames(self):
        """
        Mendapatkan daftar indeks frame yang terisi.
        
        Returns:
            list: Daftar indeks frame yang terisi
        """
        return [i for i in range(self.total_frames) if not self.free_bitmap[i]]
    
    def get_free_frames(self):
        """
        Mendapatkan daftar indeks frame yang kosong.
        
        Returns:
            list: Daftar indeks frame yang kosong
        """
        return [i for i in range(self.total_frames) if self.free_bitmap[i]]
    
    def is_frame_free(self, frame_index):
        """
        Mengecek apakah frame tertentu kosong.
        
        Args:
            frame_index (int): Indeks frame
            
        Returns:
            bool: True jika kosong, False jika terisi atau indeks tidak valid
        """
        if frame_index < self.total_frames:
            return self.free_bitmap[frame_index]
        return False
    
    def get_memory_map(self):
        """
        Mendapatkan peta lengkap memori yang menunjukkan semua alokasi frame.
        
        Returns:
            list: Daftar dictionary berisi informasi setiap frame
        """
        memory_map = []
        for i in range(self.total_frames):
            frame_info = self.frames[i].copy()
            frame_info['frame_index'] = i
            frame_info['is_free'] = self.free_bitmap[i]
            memory_map.append(frame_info)
        return memory_map


class VirtualAddressSpace:
    """
    Kelas VirtualAddressSpace merepresentasikan ruang alamat virtual untuk satu proses.
    Menangani pemetaan halaman virtual ke frame fisik.
    """
    
    def __init__(self, process_id, total_pages):
        """
        Inisialisasi ruang alamat virtual untuk proses.
        
        Args:
            process_id (int): ID proses
            total_pages (int): Jumlah halaman virtual yang dapat dialokasikan
        """
        self.process_id = process_id
        self.total_pages = total_pages
        # Daftar halaman yang sudah dialokasikan
        self.allocated_pages = []
    
    def allocate_page(self, virtual_page):
        """
        Menandai halaman virtual sebagai dialokasikan.
        
        Args:
            virtual_page (int): Nomor halaman virtual
            
        Returns:
            bool: True jika berhasil, False jika sudah dialokasikan
        """
        if virtual_page not in self.allocated_pages and virtual_page < self.total_pages:
            self.allocated_pages.append(virtual_page)
            return True
        return False
    
    def deallocate_page(self, virtual_page):
        """
        Membebaskan halaman virtual.
        
        Args:
            virtual_page (int): Nomor halaman virtual
            
        Returns:
            bool: True jika berhasil, False jika tidak dialokasikan
        """
        if virtual_page in self.allocated_pages:
            self.allocated_pages.remove(virtual_page)
            return True
        return False
    
    def is_page_allocated(self, virtual_page):
        """
        Mengecek apakah halaman virtual sudah dialokasikan.
        
        Args:
            virtual_page (int): Nomor halaman virtual
            
        Returns:
            bool: True jika dialokasikan, False jika tidak
        """
        return virtual_page in self.allocated_pages
    
    def get_allocated_pages(self):
        """
        Mendapatkan daftar halaman virtual yang dialokasikan.
        
        Returns:
            list: Daftar nomor halaman virtual yang dialokasikan
        """
        return self.allocated_pages.copy()
