"""
=============================================================
  KOMPILER MINI BAHASA JAWA
  Modul: SEMANTIC ANALYSIS (Analisis Semantik)
  Mriksa AST kanggo kesalahan semantik:
  - Tipe data check
  - Variabel wis dideklarasi/durung
  - Fungsi ana/ora
=============================================================
"""

from typing import Dict, List, Optional, Any
from ast_nodes import *


class TabelSimbol:
    """Struktur kanggo nyimpen info variabel lan fungsi"""

    def __init__(self, induk=None):
        self.simbol: Dict[str, Dict] = {}
        self.induk: Optional['TabelSimbol'] = induk

    def setel(self, jeneng: str, jenis: str, nilai: Any = None):
        self.simbol[jeneng] = {'jenis': jenis, 'nilai': nilai}

    def golek(self, jeneng: str) -> Optional[Dict]:
        if jeneng in self.simbol:
            return self.simbol[jeneng]
        if self.induk:
            return self.induk.golek(jeneng)
        return None

    def __repr__(self):
        return f"TabelSimbol({list(self.simbol.keys())})"


class AnaliseSemantik:
    # Fungsi bawaan sing tansah ana, ora perlu dideklarasi dhisik
    FUNGSI_BAWAAN = {
        'print', 'tampilno', 'cetakno', 'dawa', 'len', 'jenis',
        'rentang', 'range', 'min', 'max', 'abs', 'sum', 'sorted',
    }

    def __init__(self, ast: Program):
        self.ast = ast
        self.kesalahan: List[str] = []
        self.peringatan: List[str] = []
        self.tabel_global = TabelSimbol()
        self.tabel_saiki = self.tabel_global
        self.ing_fungsi = False
        self.ing_loop = False
        self.fungsi_saiki: Optional[str] = None

        for jeneng_bawaan in self.FUNGSI_BAWAAN:
            self.tabel_global.setel(jeneng_bawaan, 'fungsi_bawaan', None)

    def analisis(self):
        """Miwiti analisis semantik"""
        self._analisis_program(self.ast)
        return not self.ana_kesalahan()

    def _analisis_program(self, node: Program):
        for stmt in node.isine:
            self._analisis_stmt(stmt)

    def _analisis_stmt(self, node: SimpulAST):
        if isinstance(node, StatementIsian):
            self._analisis_isian(node)
        elif isinstance(node, DeklarasiFungsi):
            self._analisis_fungsi(node)
        elif isinstance(node, StatementYen):
            self._analisis_yen(node)
        elif isinstance(node, StatementNalika):
            self._analisis_nalika(node)
        elif isinstance(node, StatementKanggo):
            self._analisis_kanggo(node)
        elif isinstance(node, StatementKanggoC):
            self._analisis_kanggo_c(node)
        elif isinstance(node, StatementBali):
            self._analisis_bali(node)
        elif isinstance(node, StatementCetakno):
            self._analisis_cetakno(node)
        elif isinstance(node, StatementEkspresi):
            self._analisis_eksp(node.ekspresi)
        elif isinstance(node, (StatementMandeg, StatementTerusno)):
            if not self.ing_loop:
                self._tambah_kesalahan(
                    f"'{'mandeg' if isinstance(node, StatementMandeg) else 'terusno'}' "
                    f"mung bisa dienggo ing njero loop"
                )

    def _analisis_isian(self, node: StatementIsian):
        jenis_nilai = self._analisis_eksp(node.nilai)

        if node.jenis_data:
            jenis_dikarepno = self._map_jenis(node.jenis_data)
            if jenis_nilai and jenis_nilai != jenis_dikarepno and jenis_nilai != 'ora_kenal':
                self._tambah_kesalahan(
                    f"Jenis data ora cocog: '{node.jeneng}' dikarepno '{jenis_dikarepno}', "
                    f"nanging oleh '{jenis_nilai}'"
                )

        jenis_simbol = self._map_jenis(node.jenis_data) if node.jenis_data else (jenis_nilai or 'ora_kenal')
        self.tabel_saiki.setel(node.jeneng, jenis_simbol)

    def _analisis_fungsi(self, node: DeklarasiFungsi):
        if self.tabel_global.simbol.get(node.jeneng):
            self._tambah_kesalahan(f"Fungsi '{node.jeneng}' wis ana")

        self.tabel_global.setel(node.jeneng, 'fungsi', {'parameter': node.parameter})

        tabel_lawas = self.tabel_saiki
        ing_fungsi_lawas = self.ing_fungsi
        fungsi_lawas = self.fungsi_saiki

        self.tabel_saiki = TabelSimbol(induk=tabel_lawas)
        self.ing_fungsi = True
        self.fungsi_saiki = node.jeneng

        for param in node.parameter:
            self.tabel_saiki.setel(param, 'ora_kenal')

        for stmt in node.awak:
            self._analisis_stmt(stmt)

        self.tabel_saiki = tabel_lawas
        self.ing_fungsi = ing_fungsi_lawas
        self.fungsi_saiki = fungsi_lawas

    def _analisis_yen(self, node: StatementYen):
        self._analisis_eksp(node.kondisi)

        tabel_lawas = self.tabel_saiki
        self.tabel_saiki = TabelSimbol(induk=tabel_lawas)
        for stmt in node.awak_bener:
            self._analisis_stmt(stmt)
        self.tabel_saiki = tabel_lawas

        for cond, body in node.nanging_yen:
            self._analisis_eksp(cond)
            tabel_lawas = self.tabel_saiki
            self.tabel_saiki = TabelSimbol(induk=tabel_lawas)
            for stmt in body:
                self._analisis_stmt(stmt)
            self.tabel_saiki = tabel_lawas

        if node.awak_liyane:
            tabel_lawas = self.tabel_saiki
            self.tabel_saiki = TabelSimbol(induk=tabel_lawas)
            for stmt in node.awak_liyane:
                self._analisis_stmt(stmt)
            self.tabel_saiki = tabel_lawas

    def _analisis_nalika(self, node: StatementNalika):
        self._analisis_eksp(node.kondisi)
        loop_lawas = self.ing_loop
        self.ing_loop = True

        tabel_lawas = self.tabel_saiki
        self.tabel_saiki = TabelSimbol(induk=tabel_lawas)
        for stmt in node.awak:
            self._analisis_stmt(stmt)
        self.tabel_saiki = tabel_lawas
        self.ing_loop = loop_lawas

    def _analisis_kanggo(self, node: StatementKanggo):
        self._analisis_eksp(node.iterabel)
        loop_lawas = self.ing_loop
        self.ing_loop = True

        tabel_lawas = self.tabel_saiki
        self.tabel_saiki = TabelSimbol(induk=tabel_lawas)
        self.tabel_saiki.setel(node.pengenal, 'ora_kenal')
        for stmt in node.awak:
            self._analisis_stmt(stmt)
        self.tabel_saiki = tabel_lawas
        self.ing_loop = loop_lawas

    def _analisis_kanggo_c(self, node: StatementKanggoC):
        loop_lawas = self.ing_loop
        self.ing_loop = True

        tabel_lawas = self.tabel_saiki
        self.tabel_saiki = TabelSimbol(induk=tabel_lawas)

        if node.inisialisasi:
            self._analisis_stmt(node.inisialisasi)
        self._analisis_eksp(node.kondisi)
        if node.langkah:
            self._analisis_stmt(node.langkah)
        for stmt in node.awak:
            self._analisis_stmt(stmt)

        self.tabel_saiki = tabel_lawas
        self.ing_loop = loop_lawas

    def _analisis_bali(self, node: StatementBali):
        if not self.ing_fungsi:
            self._tambah_kesalahan("'bali' mung bisa dienggo ing njero fungsi")
        if node.nilai:
            self._analisis_eksp(node.nilai)

    def _analisis_cetakno(self, node: StatementCetakno):
        for eksp in node.ekspresi:
            self._analisis_eksp(eksp)

    def _analisis_eksp(self, node: SimpulAST) -> Optional[str]:
        if isinstance(node, LiteralNomer):
            return 'desimal' if isinstance(node.nilai, float) else 'angka'

        if isinstance(node, LiteralTulisan):
            return 'tulisan'

        if isinstance(node, LiteralBool):
            return 'bool'

        if isinstance(node, LiteralKosong):
            return 'kosong'

        if isinstance(node, Pengenal):
            info = self.tabel_saiki.golek(node.jeneng)
            if info is None:
                self._tambah_kesalahan(f"Variabel '{node.jeneng}' durung dideklarasi")
                return 'ora_kenal'
            return info['jenis']

        if isinstance(node, EkspresiDua):
            jenis_k = self._analisis_eksp(node.kiwa)
            jenis_t = self._analisis_eksp(node.tengen)

            op = node.operator
            if op in ('==', '!=', '<', '>', '<=', '>=', 'lan', 'utawa'):
                return 'bool'

            if op in ('+', '-', '*', '/', '%', '**'):
                if jenis_k == 'tulisan' and jenis_t == 'tulisan' and op == '+':
                    return 'tulisan'
                if jenis_k in ('angka', 'desimal') and jenis_t in ('angka', 'desimal'):
                    return 'desimal' if (jenis_k == 'desimal' or jenis_t == 'desimal') else 'angka'
                if jenis_k != 'ora_kenal' and jenis_t != 'ora_kenal':
                    self._tambah_kesalahan(
                        f"Operasi '{op}' ora bisa antara '{jenis_k}' lan '{jenis_t}'"
                    )
            return 'ora_kenal'

        if isinstance(node, EkspresiSiji):
            jenis = self._analisis_eksp(node.operan)
            if node.operator == 'ora':
                return 'bool'
            return jenis

        if isinstance(node, PanggilFungsi):
            info = self.tabel_global.golek(node.jeneng)
            if info is None:
                self._tambah_kesalahan(f"Fungsi '{node.jeneng}' durung dideklarasi")
                return 'ora_kenal'

            if info['jenis'] == 'fungsi_bawaan':
                for arg in node.argumen:
                    self._analisis_eksp(arg)
                return 'ora_kenal'

            if info['jenis'] != 'fungsi':
                self._tambah_kesalahan(f"'{node.jeneng}' dudu fungsi")
                return 'ora_kenal'

            params = info['nilai']['parameter'] if info['nilai'] else []
            if len(node.argumen) != len(params):
                self._tambah_kesalahan(
                    f"Fungsi '{node.jeneng}' butuh {len(params)} argumen, "
                    f"nanging oleh {len(node.argumen)}"
                )

            for arg in node.argumen:
                self._analisis_eksp(arg)
            return 'ora_kenal'

        if isinstance(node, EkspresiDaftar):
            for el in node.elemen:
                self._analisis_eksp(el)
            return 'daftar'

        if isinstance(node, AksesIndeks):
            self._analisis_eksp(node.obyek)
            self._analisis_eksp(node.indeks)
            return 'ora_kenal'

        if isinstance(node, StatementCetakno):
            self._analisis_cetakno(node)
            return 'kosong'

        return 'ora_kenal'

    def _map_jenis(self, jenis_token: Optional[str]) -> str:
        peta = {
            'JENIS_INT': 'angka',
            'JENIS_STR': 'tulisan',
            'JENIS_FLOAT': 'desimal',
            'JENIS_BOOL': 'bool',
            'DAFTAR': 'daftar',
        }
        return peta.get(jenis_token, 'ora_kenal')

    def _tambah_kesalahan(self, pesen: str):
        self.kesalahan.append(pesen)

    def ana_kesalahan(self) -> bool:
        return len(self.kesalahan) > 0

    def tampilno_asil(self):
        print("\n" + "="*60)
        print("  ASIL ANALISIS SEMANTIK")
        print("="*60)
        print("\n  TABEL SIMBOL GLOBAL:")
        print(f"  {'JENENG':<20} {'JENIS':<15}")
        print("  " + "-"*35)
        for jeneng, info in self.tabel_global.simbol.items():
            print(f"  {jeneng:<20} {info['jenis']:<15}")

        if self.kesalahan:
            print(f"\n  Ana {len(self.kesalahan)} kesalahan semantik:")
            for err in self.kesalahan:
                print(f"  ✗ {err}")
        else:
            print("\n  ✓ Ora ana kesalahan semantik!")

        if self.peringatan:
            print(f"\n  Peringatan ({len(self.peringatan)}):")
            for warn in self.peringatan:
                print(f"  ⚠ {warn}")
        print("="*60)
