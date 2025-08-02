# Virtual Memory System Design & Implementation

Simulator sistem memori virtual yang komprehensif dengan implementasi algoritma penggantian halaman dan GUI interaktif.

## 📋 Deskripsi Proyek

Proyek ini mengimplementasikan simulator sistem memori virtual dengan pendekatan Paging yang mencakup:

- **Simulasi memori virtual** dengan translasi alamat virtual ke fisik
- **Visualisasi alokasi memori** dalam bentuk memory map interaktif  
- **Implementasi algoritma penggantian halaman**: FIFO, LRU, Optimal, dan Clock
- **GUI interaktif** untuk demonstrasi dan analisis
- **Statistik performa** real-time (page faults, hit ratio, dll)
- **Simulasi workload** otomatis untuk pengujian

## 🏗️ Struktur Proyek

```
minios/
├── memory.py          # Manajemen memori fisik dan virtual
├── page_table.py      # Page Table dan translasi alamat
├── algorithms.py      # Algoritma penggantian halaman
├── simulator.py       # Engine utama simulator
├── gui.py            # Antarmuka pengguna GUI
├── main.py           # File utama untuk menjalankan aplikasi
├── test_simulator.py # Unit tests
├── minios.py         # Implementasi lengkap (file asli)
└── README.md         # Dokumentasi
```

## ⚙️ Spesifikasi Teknis

### Komponen Utama

1. **PhysicalMemory** (`memory.py`)
   - Representasi memori fisik sebagai array frame
   - Bitmap untuk tracking frame kosong/terisi
   - Operasi alokasi dan dealokasi frame

2. **PageTable & ProcessControlBlock** (`page_table.py`)
   - Page table per proses dengan valid-invalid bit
   - PCB untuk manajemen proses
   - Address translator untuk konversi alamat

3. **Page Replacement Algorithms** (`algorithms.py`)
   - **FIFO**: First In, First Out
   - **LRU**: Least Recently Used
   - **Optimal**: Algoritma optimal (Belady)
   - **Clock**: Algoritma clock dengan use-bit

4. **VirtualMemorySimulator** (`simulator.py`)
   - Engine utama yang mengintegrasikan semua komponen
   - Manajemen proses dan page fault handling
   - Statistik performa dan event logging

5. **GUI Interface** (`gui.py`)
   - Visualisasi memory map real-time
   - Control panel untuk manajemen proses
   - Display page table dan statistik
   - Simulasi workload otomatis

## 🚀 Cara Menjalankan

### Persyaratan
- Python 3.11+
- tkinter (biasanya sudah terinstall dengan Python)

### Menjalankan Aplikasi

```bash
# Jalankan dari direktori proyek
python main.py
```

**Pilihan Mode:**
1. **GUI Mode**: Interface interaktif lengkap
2. **Command Line Demo**: Demo sederhana di terminal
3. **Perbandingan Algoritma**: Analisis performa algoritma
4. **Keluar**

### Menjalankan Test

```bash
python test_simulator.py
```

## 🎮 Penggunaan GUI

### Panel Kontrol
- **Process Management**: Buat dan terminasi proses
- **Memory Access**: Akses alamat virtual tertentu
- **Algorithm Selection**: Pilih algoritma penggantian halaman
- **Control Buttons**: Reset statistik, clear log, akses acak

### Visualisasi
- **Memory Map**: Grid visual menampilkan status setiap frame
- **Page Table Details**: Tampilan page table untuk proses terpilih
- **Performance Statistics**: Statistik real-time
- **Event Log**: Log kejadian sistem secara real-time

### Simulasi Workload
- **Random Simulation**: Simulasi akses acak otomatis
- **Configurable Operations**: Atur jumlah operasi
- **Real-time Animation**: Visualisasi perubahan memori

## 🧪 Fitur Testing

### Unit Tests
- Test semua komponen utama
- Validasi algoritma penggantian halaman
- Test skenario edge cases
- Coverage testing untuk reliability

### Demo Scenarios
- **Sequential Access**: Akses berurutan
- **Random Access**: Akses acak
- **Locality of Reference**: Simulasi hot spots
- **Multi-process**: Simulasi beberapa proses bersamaan

## 📊 Contoh Output

### Command Line Demo
```
=== Virtual Memory Simulator Demo ===

Simulator dibuat dengan 8 frame
Ukuran halaman: 1024 bytes

1. Membuat proses...
   Proses 1 dibuat dengan 4 halaman virtual
   Proses 2 dibuat dengan 3 halaman virtual

2. Testing akses memori...
   Akses P1, alamat virtual 0:
   -> PAGE FAULT! Halaman 0 tidak ada di memori.
   -> Berhasil: alamat fisik 0

   Akses P1, alamat virtual 1024:
   -> PAGE FAULT! Halaman 1 tidak ada di memori.
   -> Berhasil: alamat fisik 1024
```

### Statistik Performa
```
3. Statistik Performa:
   Total akses: 9
   Page hits: 2
   Page faults: 7
   Hit ratio: 22.22%
```

### Memory Map
```
4. Memory Map:
   Frame 0: P1-Hal0
   Frame 1: P1-Hal1
   Frame 2: P1-Hal2
   Frame 3: P2-Hal0
   Frame 4: KOSONG
   Frame 5: KOSONG
   Frame 6: KOSONG
   Frame 7: KOSONG
```

## 🔬 Analisis Algoritma

### Perbandingan Performa
```
=== Perbandingan Algoritma Penggantian Halaman ===

Testing algoritma FIFO...
   Page faults: 8
   Hit ratio: 46.67%

Testing algoritma LRU...
   Page faults: 7
   Hit ratio: 53.33%

Testing algoritma Clock...
   Page faults: 7
   Hit ratio: 53.33%

Ringkasan Perbandingan:
   FIFO: 8 page faults, 46.67% hit ratio
   LRU: 7 page faults, 53.33% hit ratio (TERBAIK)
   Clock: 7 page faults, 53.33% hit ratio (TERBAIK)
```

## 🎯 Fitur Pembelajaran

### Konsep yang Dipelajari
1. **Virtual Memory Management**
   - Address translation
   - Page table structure
   - Memory mapping

2. **Page Replacement Algorithms**
   - FIFO implementation
   - LRU tracking
   - Optimal algorithm theory
   - Clock algorithm mechanics

3. **Performance Analysis**
   - Hit ratio calculation
   - Page fault frequency
   - Algorithm comparison

4. **System Design**
   - Modular architecture
   - Event-driven programming
   - GUI design patterns

## 🛠️ Pengembangan Lanjutan

### Potential Enhancements
- [ ] Implementasi algoritma penggantian halaman tambahan (Second Chance, NRU)
- [ ] Support untuk variable page sizes
- [ ] TLB (Translation Lookaside Buffer) simulation
- [ ] Multi-level page tables
- [ ] Memory compression simulation
- [ ] Performance profiling tools
- [ ] Export/import simulation scenarios
- [ ] Network-based distributed simulation

### Architecture Improvements
- [ ] Plugin architecture untuk algoritma custom
- [ ] Configuration file support
- [ ] Database logging untuk analisis historis
- [ ] Web-based interface
- [ ] RESTful API untuk integration

## 📚 Referensi

- Abraham Silberschatz, "Operating System Concepts"
- Andrew Tanenbaum, "Modern Operating Systems"
- William Stallings, "Operating Systems: Internals and Design Principles"

## 👥 Kontribusi

Proyek ini dikembangkan untuk tujuan edukasi dalam mata kuliah Sistem Operasi. Kontribusi dan perbaikan sangat diterima melalui pull requests.

## 📄 Lisensi

Proyek ini dibuat untuk tujuan edukasi dan pembelajaran.

---

**Virtual Memory System Design & Implementation** - Simulator Memori Virtual Interaktif

## Project Requirements (Original)

### Main Objective:
To design and implement a simplified virtual memory system, focusing on paging, and demonstrate core memory management functionalities.

### Project Scope
Each group is expected to:

1. **Simulate Physical and Virtual Memory:**
   - Represent physical memory as a collection of frames
   - Create distinct virtual address spaces for simulated "processes."

2. **Implement Paging:**
   - Design and implement page tables for virtual-to-physical address translation
   - Implement mechanisms to detect and handle page faults

3. **Implement and Evaluate Page Replacement Algorithms:**
   - Implement and compare at least 2-3 page replacement algorithms such as FIFO, LRU, Optimal, or Clock algorithm

4. **Manage Memory Allocation and Deallocation:**
   - Simulate how memory (pages) is allocated to processes when they start and deallocated when they terminate
   - Manage a free list or bitmap for tracking available physical memory frames

5. **Develop an Interactive GUI and Visualizations:**
   - Create a Graphical User Interface (GUI) that visually represents the memory system
   - Display a memory map showing which frames are occupied by which processes
   - Visualize the contents of page tables
   - Show the process of virtual-to-physical address translation in real-time
   - Indicate when page faults occur and how they are handled
   - Present performance statistics (e.g., number of page faults, hit ratio) for different algorithms
