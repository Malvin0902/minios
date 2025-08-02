"""
Test file untuk Virtual Memory Simulator
Berisi unit test untuk memvalidasi implementasi.
"""

import unittest
import sys
import os

# Tambahkan direktori untuk import
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from memory import PhysicalMemory, VirtualAddressSpace
from page_table import PageTable, ProcessControlBlock, AddressTranslator
from algorithms import FIFOPageReplacement, LRUPageReplacement, ClockPageReplacement
from simulator import VirtualMemorySimulator


class TestPhysicalMemory(unittest.TestCase):
    """Test cases untuk PhysicalMemory class."""
    
    def setUp(self):
        self.memory = PhysicalMemory(10)
    
    def test_initialization(self):
        """Test inisialisasi memori fisik."""
        self.assertEqual(self.memory.total_frames, 10)
        self.assertEqual(self.memory.free_frame_count, 10)
        self.assertTrue(all(self.memory.free_bitmap))
    
    def test_find_free_frame(self):
        """Test pencarian frame kosong."""
        free_frame = self.memory.find_free_frame()
        self.assertEqual(free_frame, 0)
        
        # Alokasikan semua frame
        for i in range(10):
            self.memory.allocate_frame(i, 1, i)
        
        # Seharusnya tidak ada frame kosong
        self.assertIsNone(self.memory.find_free_frame())
    
    def test_allocate_deallocate_frame(self):
        """Test alokasi dan dealokasi frame."""
        # Alokasi frame
        success = self.memory.allocate_frame(0, 1, 5)
        self.assertTrue(success)
        self.assertEqual(self.memory.free_frame_count, 9)
        self.assertFalse(self.memory.free_bitmap[0])
        
        # Info frame
        frame_info = self.memory.get_frame_info(0)
        self.assertEqual(frame_info['process_id'], 1)
        self.assertEqual(frame_info['page_number'], 5)
        
        # Dealokasi frame
        success = self.memory.deallocate_frame(0)
        self.assertTrue(success)
        self.assertEqual(self.memory.free_frame_count, 10)
        self.assertTrue(self.memory.free_bitmap[0])
    
    def test_get_frame_lists(self):
        """Test pengambilan daftar frame."""
        # Alokasikan beberapa frame
        self.memory.allocate_frame(0, 1, 0)
        self.memory.allocate_frame(2, 1, 1)
        self.memory.allocate_frame(5, 2, 0)
        
        occupied = self.memory.get_occupied_frames()
        free = self.memory.get_free_frames()
        
        self.assertEqual(set(occupied), {0, 2, 5})
        self.assertEqual(set(free), {1, 3, 4, 6, 7, 8, 9})


class TestPageTable(unittest.TestCase):
    """Test cases untuk PageTable class."""
    
    def setUp(self):
        self.page_table = PageTable()
    
    def test_add_remove_entry(self):
        """Test penambahan dan penghapusan entry."""
        # Tambah entry
        self.page_table.add_page_entry(5, 10)
        self.assertTrue(self.page_table.is_valid(5))
        self.assertEqual(self.page_table.get_frame_number(5), 10)
        
        # Hapus entry
        self.page_table.remove_page_entry(5)
        self.assertFalse(self.page_table.is_valid(5))
        self.assertIsNone(self.page_table.get_frame_number(5))
    
    def test_valid_invalid_bit(self):
        """Test valid-invalid bit."""
        self.page_table.add_page_entry(3, 7)
        self.assertTrue(self.page_table.is_valid(3))
        
        # Set invalid
        self.page_table.set_valid_bit(3, False)
        self.assertFalse(self.page_table.is_valid(3))
        self.assertIsNone(self.page_table.get_frame_number(3))
        
        # Set valid kembali
        self.page_table.set_valid_bit(3, True)
        self.assertTrue(self.page_table.is_valid(3))
        self.assertEqual(self.page_table.get_frame_number(3), 7)


class TestProcessControlBlock(unittest.TestCase):
    """Test cases untuk ProcessControlBlock class."""
    
    def setUp(self):
        self.pcb = ProcessControlBlock(1)
    
    def test_initialization(self):
        """Test inisialisasi PCB."""
        self.assertEqual(self.pcb.process_id, 1)
        self.assertEqual(self.pcb.state, "READY")
        self.assertEqual(len(self.pcb.allocated_pages), 0)
    
    def test_allocate_deallocate_page(self):
        """Test alokasi dan dealokasi halaman."""
        # Alokasi
        self.pcb.allocate_page(5, 10)
        self.assertIn(5, self.pcb.allocated_pages)
        self.assertEqual(self.pcb.translate_address(5), 10)
        
        # Dealokasi
        self.pcb.deallocate_page(5)
        self.assertNotIn(5, self.pcb.allocated_pages)
        self.assertIsNone(self.pcb.translate_address(5))


class TestAddressTranslator(unittest.TestCase):
    """Test cases untuk AddressTranslator class."""
    
    def setUp(self):
        self.translator = AddressTranslator(1024)
    
    def test_virtual_to_page_offset(self):
        """Test pemecahan alamat virtual."""
        page, offset = self.translator.virtual_to_page_offset(2500)
        self.assertEqual(page, 2)
        self.assertEqual(offset, 452)
        
        page, offset = self.translator.virtual_to_page_offset(1024)
        self.assertEqual(page, 1)
        self.assertEqual(offset, 0)
    
    def test_physical_address(self):
        """Test perhitungan alamat fisik."""
        physical = self.translator.physical_address(3, 100)
        self.assertEqual(physical, 3 * 1024 + 100)
    
    def test_translate_address(self):
        """Test translasi alamat lengkap."""
        page_table = PageTable()
        page_table.add_page_entry(2, 5)
        
        # Translasi berhasil
        physical, page_fault = self.translator.translate_address(2500, page_table)
        self.assertFalse(page_fault)
        self.assertEqual(physical, 5 * 1024 + 452)
        
        # Page fault
        physical, page_fault = self.translator.translate_address(3500, page_table)
        self.assertTrue(page_fault)
        self.assertIsNone(physical)


class TestPageReplacementAlgorithms(unittest.TestCase):
    """Test cases untuk algoritma penggantian halaman."""
    
    def setUp(self):
        self.memory = PhysicalMemory(3)
        self.processes = {}
        
        # Setup memori dengan beberapa frame terisi
        self.memory.allocate_frame(0, 1, 0)
        self.memory.allocate_frame(1, 1, 1)
        self.memory.allocate_frame(2, 2, 0)
    
    def test_fifo_algorithm(self):
        """Test algoritma FIFO."""
        fifo = FIFOPageReplacement()
        
        # Tambah frame ke queue
        fifo.add_frame(0)
        fifo.add_frame(1)
        fifo.add_frame(2)
        
        # Pilih korban (seharusnya frame 0 - yang pertama)
        victim = fifo.select_victim(self.memory, self.processes)
        self.assertEqual(victim, 0)
    
    def test_lru_algorithm(self):
        """Test algoritma LRU."""
        lru = LRUPageReplacement()
        
        # Simulasi akses
        lru.access_frame(0)  # Frame 0 diakses pertama
        lru.access_frame(1)  # Frame 1 diakses kedua
        lru.access_frame(2)  # Frame 2 diakses ketiga
        lru.access_frame(0)  # Frame 0 diakses lagi (menjadi terbaru)
        
        # Sekarang urutan LRU: 1, 2, 0
        # Frame 1 adalah yang paling lama tidak digunakan
        victim = lru.select_victim(self.memory, self.processes)
        self.assertEqual(victim, 1)
    
    def test_clock_algorithm(self):
        """Test algoritma Clock."""
        clock = ClockPageReplacement(3)
        
        # Set use bits
        clock.use_bits[0] = True
        clock.use_bits[1] = False  # Ini yang akan dipilih
        clock.use_bits[2] = True
        
        clock.clock_hand = 1  # Mulai dari frame 1
        
        victim = clock.select_victim(self.memory, self.processes)
        self.assertEqual(victim, 1)


class TestVirtualMemorySimulator(unittest.TestCase):
    """Test cases untuk VirtualMemorySimulator."""
    
    def setUp(self):
        self.simulator = VirtualMemorySimulator(total_frames=5, page_size=1024)
    
    def test_create_terminate_process(self):
        """Test pembuatan dan penghentian proses."""
        # Buat proses
        process_id = self.simulator.create_process(3)
        self.assertEqual(process_id, 1)
        self.assertIn(process_id, self.simulator.processes)
        
        # Terminasi proses
        success = self.simulator.terminate_process(process_id)
        self.assertTrue(success)
        self.assertNotIn(process_id, self.simulator.processes)
    
    def test_memory_access(self):
        """Test akses memori dan page fault handling."""
        # Buat proses
        process_id = self.simulator.create_process(5)
        
        # Akses pertama harus menyebabkan page fault
        initial_faults = self.simulator.page_faults
        physical_addr = self.simulator.access_memory(process_id, 0)
        
        self.assertIsNotNone(physical_addr)
        self.assertEqual(self.simulator.page_faults, initial_faults + 1)
        
        # Akses kedua ke halaman yang sama seharusnya hit
        initial_hits = self.simulator.page_hits
        physical_addr2 = self.simulator.access_memory(process_id, 100)
        
        self.assertIsNotNone(physical_addr2)
        self.assertEqual(self.simulator.page_hits, initial_hits + 1)
    
    def test_page_replacement(self):
        """Test penggantian halaman saat memori penuh."""
        # Buat proses
        process_id = self.simulator.create_process(10)
        
        # Isi semua frame (5 frame tersedia)
        for i in range(5):
            addr = i * 1024
            self.simulator.access_memory(process_id, addr)
        
        # Pastikan semua frame terisi
        self.assertEqual(self.simulator.physical_memory.get_free_frame_count(), 0)
        
        # Akses halaman baru harus menyebabkan penggantian
        initial_faults = self.simulator.page_faults
        self.simulator.access_memory(process_id, 5 * 1024)
        
        # Seharusnya terjadi page fault dan penggantian
        self.assertEqual(self.simulator.page_faults, initial_faults + 1)
        self.assertEqual(self.simulator.physical_memory.get_free_frame_count(), 0)
    
    def test_statistics(self):
        """Test perhitungan statistik."""
        process_id = self.simulator.create_process(3)
        
        # Beberapa akses
        self.simulator.access_memory(process_id, 0)     # Page fault
        self.simulator.access_memory(process_id, 0)     # Hit
        self.simulator.access_memory(process_id, 1024)  # Page fault
        
        stats = self.simulator.get_performance_stats()
        
        self.assertEqual(stats['total_accesses'], 3)
        self.assertEqual(stats['page_faults'], 2)
        self.assertEqual(stats['page_hits'], 1)
        self.assertAlmostEqual(stats['hit_ratio'], 1/3, places=2)


def run_tests():
    """Menjalankan semua test."""
    print("Menjalankan test untuk Virtual Memory Simulator...")
    print("=" * 50)
    
    # Buat test suite
    test_classes = [
        TestPhysicalMemory,
        TestPageTable,
        TestProcessControlBlock,
        TestAddressTranslator,
        TestPageReplacementAlgorithms,
        TestVirtualMemorySimulator
    ]
    
    total_tests = 0
    total_passed = 0
    
    for test_class in test_classes:
        print(f"\nTesting {test_class.__name__}...")
        
        suite = unittest.TestLoader().loadTestsFromTestCase(test_class)
        result = unittest.TextTestRunner(verbosity=0, stream=open(os.devnull, 'w')).run(suite)
        
        tests_run = result.testsRun
        failures = len(result.failures)
        errors = len(result.errors)
        passed = tests_run - failures - errors
        
        total_tests += tests_run
        total_passed += passed
        
        if failures == 0 and errors == 0:
            print(f"  ✓ Semua {tests_run} test passed")
        else:
            print(f"  ✗ {passed}/{tests_run} test passed")
            for failure in result.failures:
                print(f"    FAIL: {failure[0]}")
            for error in result.errors:
                print(f"    ERROR: {error[0]}")
    
    print("\n" + "=" * 50)
    print(f"Total: {total_passed}/{total_tests} test passed")
    
    if total_passed == total_tests:
        print("🎉 Semua test berhasil!")
        return True
    else:
        print("❌ Ada test yang gagal!")
        return False


if __name__ == "__main__":
    run_tests()
