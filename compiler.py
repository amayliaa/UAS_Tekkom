"""
=============================================================
  KOMPILER MINI BAHASA JAWA
  Modul: COMPILER (Titik Utama)

  Pipeline:
    Kode Sumber → Lexer → Parser → AST → Analisis Semantik
                → Optimasi → Code Generation → Python Output
=============================================================
"""

import sys
import os
import traceback

from lexer import Lexer
from parser import Parser
from semantic import AnaliseSemantik
from optimizer import Optimizer
from code_generator import GeneratorKode


VERSI = "1.0.0"

SPANDUK = r"""
╔══════════════════════════════════════════════════════════╗
║        KOMPILER MINI BAHASA JAWA  v{}                 ║
║  Ngasilno kode Python saka program Bahasa Jawa           ║
╚══════════════════════════════════════════════════════════╝
""".format(VERSI)


class Compiler:
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.kesalahan: list = []

    def kompil(self, kode_sumber: str, jeneng_file: str = "<stdin>") -> str | None:
        print(SPANDUK)
        print(f"  Ngolah: {jeneng_file}")
        print("="*60)

        # ─── FASE 1: LEXER ──────────────────────────────────
        print("\n▶ FASE 1: ANALISIS LEKSIKAL (LEXER)")
        lexer = Lexer(kode_sumber)
        tokens = lexer.tokenisasi()

        if lexer.ana_kesalahan():
            lexer.tampilno_kesalahan()
            return None

        if self.verbose:
            lexer.tampilno_tokens()

        print(f"  ✓ {len(tokens)-1} token ditemokno")

        # ─── FASE 2: PARSER ─────────────────────────────────
        print("\n▶ FASE 2: ANALISIS SINTAKSIS (PARSER)")
        parser = Parser(tokens)
        ast = parser.parse()

        if parser.ana_kesalahan():
            parser.tampilno_kesalahan()
            return None

        print(f"  ✓ AST dihasilno ({len(ast.isine)} statement)")

        if self.verbose:
            print("\n  ABSTRACT SYNTAX TREE:")
            print("  " + "-"*55)
            print(ast.tampilno(2))
            print("  " + "-"*55)

        # ─── FASE 3: ANALISIS SEMANTIK ──────────────────────
        print("\n▶ FASE 3: ANALISIS SEMANTIK")
        analisis = AnaliseSemantik(ast)
        asil_semantik = analisis.analisis()

        if self.verbose:
            analisis.tampilno_asil()

        if not asil_semantik:
            print("  ✗ Kompilasi dipendet karo kesalahan semantik.")
            return None

        print("  ✓ Ora ana kesalahan semantik")

        # ─── FASE 4: OPTIMASI ───────────────────────────────
        print("\n▶ FASE 4: OPTIMASI KODE")
        optimizer = Optimizer(ast)
        ast_dioptimasi = optimizer.optimasi()

        # ─── FASE 5: GENERASI KODE ──────────────────────────
        print("\n▶ FASE 5: GENERASI KODE PYTHON")
        generator = GeneratorKode(ast_dioptimasi)
        kode_python = generator.tampilno_kode()

        print("\n" + "="*60)
        print("  ✓ KOMPILASI SUKSES!")
        print("="*60)
        return kode_python

    def jalanno(self, kode_sumber: str, jeneng_file: str = "<stdin>") -> bool:
        """Kompil lan jalanno kode Jawa"""
        kode_python = self.kompil(kode_sumber, jeneng_file)
        if kode_python is None:
            return False

        print("\n▶ FASE 6: NJALANNO KODE")
        print("="*60)
        print("  OUTPUT:")
        print("  " + "-"*55)
        try:
            exec(kode_python, {})
            print("  " + "-"*55)
            print("  ✓ Program rampung tanpa kesalahan")
            return True
        except Exception as e:
            print(f"\n  ✗ Runtime Error: {e}")
            traceback.print_exc()
            return False


# ─── CONTOH PROGRAM DEMO ─────────────────────────────────────
DEMO_1_FIBONACCI = """
// Program Fibonacci ing Bahasa Jawa
// =====================================

gawe fibonacci(n) {
    yen (n <= 1) {
        bali n;
    }
    bali fibonacci(n - 1) + fibonacci(n - 2);
}

angka asil = fibonacci(10);
tampilno("Fibonacci ka-10 yaiku:", asil);

tampilno("Deret Fibonacci:");
angka i = 0;
nalika (i < 10) {
    tampilno(fibonacci(i));
    i = i + 1;
}
"""

DEMO_2_JENIS_DATA = """
// Demo Jenis Data Bahasa Jawa
// ===========================

angka umur = 20;
tulisan jeneng = "Budi Santoso";
desimal dhuwur = 1.75;
bener_opo = bener;

tampilno("Jeneng:", jeneng);
tampilno("Umur:", umur, "taun");
tampilno("Dhuwur:", dhuwur, "meter");

// Operasi aritmatika
angka a = 10;
angka b = 3;
tampilno("Tambah:", a + b);
tampilno("Kurang:", a - b);
tampilno("Kali:", a * b);
tampilno("Bagi:", a / b);
tampilno("Sisa bagi:", a % b);
"""

DEMO_3_KONDISI_LOOP = """
// Demo Kondisi lan Loop Bahasa Jawa
// =====================================

gawe cek_genep(n) {
    yen (n % 2 == 0) {
        bali bener;
    }
    liyane {
        bali salah;
    }
}

// Loop lan kondisi
angka i = 1;
nalika (i <= 20) {
    yen (cek_genep(i)) {
        tampilno(i, "angka genep");
    } nanging_yen (i % 3 == 0) {
        tampilno(i, "bisa dibagi 3");
    } liyane {
        tampilno(i, "ganjil");
    }
    i = i + 1;
}
"""

DEMO_4_DAFTAR = """
// Demo Daftar (Array) Bahasa Jawa
// ==================================

daftar wilangan = [10, 20, 30, 40, 50];
tampilno("Elemen pisanan:", wilangan[0]);
tampilno("Elemen katelu:", wilangan[2]);

// Fungsi ngitung jumlah daftar
gawe jumlahno(arr, dawa) {
    angka total = 0;
    angka idx = 0;
    nalika (idx < dawa) {
        total = total + arr[idx];
        idx = idx + 1;
    }
    bali total;
}

angka total = jumlahno(wilangan, 5);
tampilno("Jumlah kabeh elemen:", total);
"""

DEMO_5_REKURSIF = """
// Demo Fungsi Rekursif - Faktorial
// ==================================

gawe faktorial(n) {
    yen (n <= 1) {
        bali 1;
    }
    bali n * faktorial(n - 1);
}

// Test faktorial
angka i = 1;
nalika (i <= 10) {
    tampilno(i, "! =", faktorial(i));
    i = i + 1;
}
"""


def main():
    demos = {
        '1': ('Fibonacci', DEMO_1_FIBONACCI),
        '2': ('Jenis Data', DEMO_2_JENIS_DATA),
        '3': ('Kondisi & Loop', DEMO_3_KONDISI_LOOP),
        '4': ('Daftar/Array', DEMO_4_DAFTAR),
        '5': ('Faktorial Rekursif', DEMO_5_REKURSIF),
    }

    if len(sys.argv) > 1:
        if sys.argv[1].endswith('.jawa'):
            try:
                with open(sys.argv[1], 'r', encoding='utf-8') as f:
                    kode = f.read()
                compiler = Compiler(verbose=True)
                compiler.jalanno(kode, sys.argv[1])
                return
            except FileNotFoundError:
                print(f"File '{sys.argv[1]}' ora ditemokno!")
                return

        if sys.argv[1] in demos:
            pilihan = sys.argv[1]
        else:
            pilihan = '1'
    else:
        print(SPANDUK)
        print("Pilih Program Demo:")
        for k, (jeneng, _) in demos.items():
            print(f"  [{k}] {jeneng}")
        print("  [6] Nulis kode dhewe")
        print()
        pilihan = input("Pilihan (1-6): ").strip() or '1'

    if pilihan == '6':
        print("\nTulis kode Bahasa Jawa (ketik 'RAMPUNG' ing baris kosong kanggo rampung):")
        baris = []
        while True:
            try:
                baris_inp = input()
                if baris_inp.strip().upper() == 'RAMPUNG':
                    break
                baris.append(baris_inp)
            except EOFError:
                break
        kode = "\n".join(baris)
        jeneng = "kode_custom"
    elif pilihan in demos:
        jeneng, kode = demos[pilihan]
        print(f"\nNjalanno demo: {jeneng}")
        print("\nKode Sumber Bahasa Jawa:")
        print("-" * 60)
        for i, baris in enumerate(kode.strip().split('\n'), 1):
            print(f"  {i:3} | {baris}")
        print("-" * 60)
    else:
        jeneng, kode = demos['1']

    compiler = Compiler(verbose=True)
    compiler.jalanno(kode, f"demo_{jeneng}.jawa")


if __name__ == '__main__':
    main()
