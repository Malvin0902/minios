"""
Modul Page Table: Struktur Page Table dan Mekanisme Translasi Alamat
Menangani pemetaan alamat virtual ke alamat fisik, valid-invalid bit, dan Process Control Block.
"""


class PageTable:
    """
    Kelas Page Table untuk satu proses.
    Menggunakan dictionary untuk memetakan nomor halaman virtual ke nomor frame fisik
    dan menyertakan valid-invalid bit untuk setiap entry.
    """
    
    def __init__(self):
        """
        Inisialisasi page table kosong.
        """
        # Dictionary untuk menyimpan entry page table
        # Key: nomor halaman virtual
        # Value: dictionary dengan field 'frame_number' dan 'valid'
        self.page_entries = {}
    
    def add_page_entry(self, virtual_page, frame_number):
        """
        Menambahkan entry baru ke page table.
        
        Args:
            virtual_page (int): Nomor halaman virtual
            frame_number (int): Nomor frame fisik
        """
        self.page_entries[virtual_page] = {
            'frame_number': frame_number,
            'valid': True
        }
    
    def remove_page_entry(self, virtual_page):
        """
        Menghapus entry dari page table.
        
        Args:
            virtual_page (int): Nomor halaman virtual yang akan dihapus
        """
        if virtual_page in self.page_entries:
            del self.page_entries[virtual_page]
    
    def get_frame_number(self, virtual_page):
        """
        Mendapatkan nomor frame fisik untuk halaman virtual.
        
        Args:
            virtual_page (int): Nomor halaman virtual
            
        Returns:
            int or None: Nomor frame fisik, atau None jika page fault
        """
        if virtual_page in self.page_entries and self.page_entries[virtual_page]['valid']:
            return self.page_entries[virtual_page]['frame_number']
        return None  # Kondisi page fault
    
    def set_valid_bit(self, virtual_page, valid):
        """
        Mengatur valid bit untuk entry halaman.
        
        Args:
            virtual_page (int): Nomor halaman virtual
            valid (bool): Nilai valid bit (True/False)
        """
        if virtual_page in self.page_entries:
            self.page_entries[virtual_page]['valid'] = valid
    
    def is_valid(self, virtual_page):
        """
        Mengecek apakah halaman valid.
        
        Args:
            virtual_page (int): Nomor halaman virtual
            
        Returns:
            bool: True jika valid, False jika tidak
        """
        return (virtual_page in self.page_entries and 
                self.page_entries[virtual_page]['valid'])
    
    def get_all_entries(self):
        """
        Mendapatkan semua entry page table.
        
        Returns:
            dict: Copy dari semua entry page table
        """
        return self.page_entries.copy()
    
    def get_valid_entries(self):
        """
        Mendapatkan semua entry page table yang valid.
        
        Returns:
            dict: Dictionary berisi entry yang valid saja
        """
        valid_entries = {}
        for page, entry in self.page_entries.items():
            if entry['valid']:
                valid_entries[page] = entry.copy()
        return valid_entries


class ProcessControlBlock:
    """
    Kelas Process Control Block (PCB).
    Berisi process_id dan instance dari kelas PageTable.
    Mengelola state proses dan alokasi halaman.
    """
    
    def __init__(self, process_id):
        """
        Inisialisasi PCB untuk proses baru.
        
        Args:
            process_id (int): ID unik untuk proses
        """
        self.process_id = process_id
        self.page_table = PageTable()
        self.state = "READY"  # State proses (READY, RUNNING, WAITING, TERMINATED)
        self.allocated_pages = []  # Daftar halaman virtual yang dialokasikan
        self.creation_time = None  # Waktu pembuatan proses
        self.last_access_time = None  # Waktu akses terakhir
    
    def allocate_page(self, virtual_page, frame_number):
        """
        Mengalokasikan halaman virtual ke frame fisik.
        
        Args:
            virtual_page (int): Nomor halaman virtual
            frame_number (int): Nomor frame fisik
        """
        self.page_table.add_page_entry(virtual_page, frame_number)
        if virtual_page not in self.allocated_pages:
            self.allocated_pages.append(virtual_page)
    
    def deallocate_page(self, virtual_page):
        """
        Membatalkan alokasi halaman virtual.
        
        Args:
            virtual_page (int): Nomor halaman virtual yang akan dibatalkan
        """
        self.page_table.remove_page_entry(virtual_page)
        if virtual_page in self.allocated_pages:
            self.allocated_pages.remove(virtual_page)
    
    def translate_address(self, virtual_page):
        """
        Menerjemahkan halaman virtual ke frame fisik.
        
        Args:
            virtual_page (int): Nomor halaman virtual
            
        Returns:
            int or None: Nomor frame fisik, atau None jika page fault
        """
        return self.page_table.get_frame_number(virtual_page)
    
    def get_allocated_pages(self):
        """
        Mendapatkan daftar halaman virtual yang dialokasikan.
        
        Returns:
            list: Copy dari daftar halaman yang dialokasikan
        """
        return self.allocated_pages.copy()
    
    def set_state(self, new_state):
        """
        Mengubah state proses.
        
        Args:
            new_state (str): State baru (READY, RUNNING, WAITING, TERMINATED)
        """
        valid_states = ["READY", "RUNNING", "WAITING", "TERMINATED"]
        if new_state in valid_states:
            self.state = new_state
    
    def get_page_table_info(self):
        """
        Mendapatkan informasi lengkap page table.
        
        Returns:
            dict: Informasi page table termasuk statistik
        """
        all_entries = self.page_table.get_all_entries()
        valid_entries = self.page_table.get_valid_entries()
        
        return {
            'process_id': self.process_id,
            'total_entries': len(all_entries),
            'valid_entries': len(valid_entries),
            'allocated_pages': len(self.allocated_pages),
            'page_table': all_entries
        }


class AddressTranslator:
    """
    Kelas untuk menangani translasi alamat virtual ke alamat fisik.
    Menghitung page number dan offset dari alamat virtual.
    """
    
    def __init__(self, page_size=1024):
        """
        Inisialisasi translator dengan ukuran halaman.
        
        Args:
            page_size (int): Ukuran halaman dalam byte (default: 1024)
        """
        self.page_size = page_size
    
    def virtual_to_page_offset(self, virtual_address):
        """
        Memecah alamat virtual menjadi nomor halaman dan offset.
        
        Args:
            virtual_address (int): Alamat virtual
            
        Returns:
            tuple: (page_number, offset)
        """
        page_number = virtual_address // self.page_size
        offset = virtual_address % self.page_size
        return page_number, offset
    
    def physical_address(self, frame_number, offset):
        """
        Menghitung alamat fisik dari nomor frame dan offset.
        
        Args:
            frame_number (int): Nomor frame fisik
            offset (int): Offset dalam halaman
            
        Returns:
            int: Alamat fisik
        """
        return frame_number * self.page_size + offset
    
    def translate_address(self, virtual_address, page_table):
        """
        Menerjemahkan alamat virtual ke alamat fisik menggunakan page table.
        
        Args:
            virtual_address (int): Alamat virtual yang akan diterjemahkan
            page_table (PageTable): Page table yang digunakan untuk translasi
            
        Returns:
            tuple: (physical_address, page_fault_occurred)
                  physical_address adalah int atau None jika page fault
                  page_fault_occurred adalah bool
        """
        page_number, offset = self.virtual_to_page_offset(virtual_address)
        frame_number = page_table.get_frame_number(page_number)
        
        if frame_number is None:
            # Page fault terjadi
            return None, True
        
        # Translasi berhasil
        physical_addr = self.physical_address(frame_number, offset)
        return physical_addr, False
    
    def get_translation_info(self, virtual_address):
        """
        Mendapatkan informasi detail tentang translasi alamat.
        
        Args:
            virtual_address (int): Alamat virtual
            
        Returns:
            dict: Informasi translasi termasuk page number dan offset
        """
        page_number, offset = self.virtual_to_page_offset(virtual_address)
        
        return {
            'virtual_address': virtual_address,
            'page_number': page_number,
            'offset': offset,
            'page_size': self.page_size
        }
