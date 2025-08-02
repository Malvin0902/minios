"""
Main file untuk Virtual Memory Simulator
Menjalankan simulator memori virtual dengan GUI interaktif.
"""

import sys
import os

# Menambahkan direktori saat ini ke path untuk import modul
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gui import VirtualMemoryGUI, main as gui_main
from simulator import VirtualMemorySimulator
from algorithms import FIFOPageReplacement, LRUPageReplacement, OptimalPageReplacement, ClockPageReplacement


def run_command_line_demo():
    """
    Demo simulator dalam mode command line untuk testing tanpa GUI.
    """
    print("=== Virtual Memory Simulator Demo ===")
    print()
    
    # Buat simulator dengan 8 frame
    simulator = VirtualMemorySimulator(total_frames=8, page_size=1024)
    
    print(f"Simulator dibuat dengan {simulator.physical_memory.total_frames} frame")
    print(f"Ukuran halaman: {simulator.page_size} bytes")
    print()
    
    # Buat beberapa proses
    print("1. Membuat proses...")
    process1 = simulator.create_process(4)
    process2 = simulator.create_process(3)
    print(f"   Proses {process1} dibuat dengan 4 halaman virtual")
    print(f"   Proses {process2} dibuat dengan 3 halaman virtual")
    print()
    
    # Test akses memori
    print("2. Testing akses memori...")
    addresses_to_test = [
        (process1, 0),     # Halaman 0
        (process1, 1024),  # Halaman 1  
        (process1, 2048),  # Halaman 2
        (process2, 0),     # Halaman 0 proses 2
        (process1, 0),     # Akses ulang halaman 0 proses 1
        (process2, 1024),  # Halaman 1 proses 2
        (process1, 3072),  # Halaman 3 proses 1
        (process1, 4096),  # Halaman 4 proses 1
        (process2, 2048),  # Halaman 2 proses 2
    ]
    
    for process_id, virtual_addr in addresses_to_test:
        print(f"   Akses P{process_id}, alamat virtual {virtual_addr}:")
        physical_addr = simulator.access_memory(process_id, virtual_addr)
        if physical_addr is not None:
            print(f"   -> Berhasil: alamat fisik {physical_addr}")
        else:
            print(f"   -> Gagal")
        print()
    
    # Tampilkan statistik
    print("3. Statistik Performa:")
    stats = simulator.get_performance_stats()
    print(f"   Total akses: {stats['total_accesses']}")
    print(f"   Page hits: {stats['page_hits']}")
    print(f"   Page faults: {stats['page_faults']}")
    print(f"   Hit ratio: {stats['hit_ratio']:.2%}")
    print()
    
    # Tampilkan memory map
    print("4. Memory Map:")
    memory_map = simulator.physical_memory.get_memory_map()
    for frame in memory_map:
        if frame['is_free']:
            status = "KOSONG"
        else:
            status = f"P{frame['process_id']}-Hal{frame['page_number']}"
        print(f"   Frame {frame['frame_index']}: {status}")
    print()
    
    # Test algoritma yang berbeda
    print("5. Testing algoritma LRU...")
    simulator.set_replacement_algorithm(LRUPageReplacement())
    
    # Beberapa akses lagi
    test_accesses = [(process1, 5120), (process2, 3072), (process1, 6144)]
    for process_id, virtual_addr in test_accesses:
        print(f"   Akses P{process_id}, alamat {virtual_addr}")
        simulator.access_memory(process_id, virtual_addr)
    
    print()
    print("Demo selesai!")


def run_comparison_demo():
    """
    Demo perbandingan algoritma penggantian halaman.
    """
    print("=== Perbandingan Algoritma Penggantian Halaman ===")
    print()
    
    # Reference string untuk testing
    reference_string = [
        (1, 0), (1, 1), (1, 2), (2, 0), (1, 0),  # 5 akses
        (1, 3), (2, 1), (1, 1), (2, 2), (1, 2),  # 5 akses
        (1, 4), (2, 0), (1, 0), (1, 5), (2, 3)   # 5 akses
    ]
    
    algorithms = {
        "FIFO": FIFOPageReplacement(),
        "LRU": LRUPageReplacement(), 
        "Clock": ClockPageReplacement(6)
    }
    
    print("Reference string (process_id, page_number):")
    print(reference_string)
    print()
    
    results = {}
    
    for name, algorithm in algorithms.items():
        print(f"Testing algoritma {name}...")
        
        # Buat simulator baru untuk setiap algoritma
        simulator = VirtualMemorySimulator(total_frames=6, page_size=1024)
        simulator.set_replacement_algorithm(algorithm)
        
        # Buat proses
        simulator.create_process(10)  # Proses 1
        simulator.create_process(10)  # Proses 2
        
        # Jalankan reference string
        for process_id, page_number in reference_string:
            virtual_address = page_number * 1024  # Convert ke alamat virtual
            simulator.access_memory(process_id, virtual_address)
        
        # Simpan hasil
        stats = simulator.get_performance_stats()
        results[name] = {
            'page_faults': stats['page_faults'],
            'hit_ratio': stats['hit_ratio']
        }
        
        print(f"   Page faults: {stats['page_faults']}")
        print(f"   Hit ratio: {stats['hit_ratio']:.2%}")
        print()
    
    # Tampilkan perbandingan
    print("Ringkasan Perbandingan:")
    best_algorithm = min(results.keys(), key=lambda x: results[x]['page_faults'])
    
    for name, result in results.items():
        marker = " (TERBAIK)" if name == best_algorithm else ""
        print(f"   {name}: {result['page_faults']} page faults, {result['hit_ratio']:.2%} hit ratio{marker}")


def main():
    """
    Fungsi utama - menampilkan menu pilihan untuk pengguna.
    """
    print("Virtual Memory System Design & Implementation")
    print("=============================================")
    print()
    print("Pilihan mode:")
    print("1. GUI Mode (Interaktif)")
    print("2. Command Line Demo")
    print("3. Perbandingan Algoritma")
    print("4. Keluar")
    print()
    
    while True:
        try:
            choice = input("Pilih mode (1-4): ").strip()
            
            if choice == "1":
                print("\nMemulai GUI Mode...")
                gui_main()
                break
                
            elif choice == "2":
                print("\nMemulai Command Line Demo...")
                run_command_line_demo()
                break
                
            elif choice == "3":
                print("\nMemulai Perbandingan Algoritma...")
                run_comparison_demo()
                break
                
            elif choice == "4":
                print("\nTerima kasih!")
                break
                
            else:
                print("Pilihan tidak valid. Silakan pilih 1-4.")
                
        except KeyboardInterrupt:
            print("\n\nTerima kasih!")
            break
        except Exception as e:
            print(f"\nError: {e}")
            print("Silakan coba lagi.")


if __name__ == "__main__":
    main()
