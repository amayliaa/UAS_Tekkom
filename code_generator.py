"""
=============================================================
  KOMPILER MINI BAHASA JAWA
  Modul: CODE GENERATION (Generasi Kode)
  Ngubah AST dadi kode Python sing bisa dijalanno
=============================================================
"""

from typing import List
from ast_nodes import *


class GeneratorKode:
    def __init__(self, ast: Program):
        self.ast = ast
        self.kode_asil: List[str] = []
        self.level_inden = 0
        self.kesalahan: List[str] = []

    def generate(self) -> str:
        """Ngasilno kode Python saka AST"""
        self.kode_asil.append("# ====================================================")
        self.kode_asil.append("# Kode dihasilno karo Kompiler Mini Bahasa Jawa")
        self.kode_asil.append("# ====================================================")
        self.kode_asil.append("")

        for stmt in self.ast.isine:
            kode = self._gen_stmt(stmt)
            if kode:
                self.kode_asil.append(kode)

        return "\n".join(self.kode_asil)

    def _inden(self) -> str:
        return "    " * self.level_inden

    def _gen_stmt(self, node: SimpulAST) -> str:
        if isinstance(node, StatementIsian):
            return self._gen_isian(node)
        if isinstance(node, DeklarasiFungsi):
            return self._gen_fungsi(node)
        if isinstance(node, StatementYen):
            return self._gen_yen(node)
        if isinstance(node, StatementNalika):
            return self._gen_nalika(node)
        if isinstance(node, StatementKanggo):
            return self._gen_kanggo(node)
        if isinstance(node, StatementKanggoC):
            return self._gen_kanggo_c(node)
        if isinstance(node, StatementBali):
            return self._gen_bali(node)
        if isinstance(node, StatementCetakno):
            return self._gen_cetakno(node)
        if isinstance(node, StatementMandeg):
            return f"{self._inden()}break"
        if isinstance(node, StatementTerusno):
            return f"{self._inden()}continue"
        if isinstance(node, StatementEkspresi):
            return f"{self._inden()}{self._gen_eksp(node.ekspresi)}"
        if isinstance(node, Program):
            lines = []
            for s in node.isine:
                lines.append(self._gen_stmt(s))
            return "\n".join(lines)
        return f"{self._inden()}# [SIMPUL ORA DIKENAL: {type(node).__name__}]"

    def _gen_isian(self, node: StatementIsian) -> str:
        nilai = self._gen_eksp(node.nilai)
        return f"{self._inden()}{node.jeneng} = {nilai}"

    def _gen_fungsi(self, node: DeklarasiFungsi) -> str:
        params = ", ".join(node.parameter)
        baris = [f"{self._inden()}def {node.jeneng}({params}):"]

        self.level_inden += 1
        if node.awak:
            for stmt in node.awak:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")
        self.level_inden -= 1

        return "\n".join(baris)

    def _gen_yen(self, node: StatementYen) -> str:
        kondisi = self._gen_eksp(node.kondisi)
        baris = [f"{self._inden()}if {kondisi}:"]

        self.level_inden += 1
        if node.awak_bener:
            for stmt in node.awak_bener:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")
        self.level_inden -= 1

        for cond, body in node.nanging_yen:
            cond_str = self._gen_eksp(cond)
            baris.append(f"{self._inden()}elif {cond_str}:")
            self.level_inden += 1
            for stmt in body:
                baris.append(self._gen_stmt(stmt))
            if not body:
                baris.append(f"{self._inden()}pass")
            self.level_inden -= 1

        if node.awak_liyane:
            baris.append(f"{self._inden()}else:")
            self.level_inden += 1
            for stmt in node.awak_liyane:
                baris.append(self._gen_stmt(stmt))
            self.level_inden -= 1

        return "\n".join(baris)

    def _gen_nalika(self, node: StatementNalika) -> str:
        kondisi = self._gen_eksp(node.kondisi)
        baris = [f"{self._inden()}while {kondisi}:"]
        self.level_inden += 1
        if node.awak:
            for stmt in node.awak:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")
        self.level_inden -= 1
        return "\n".join(baris)

    def _gen_kanggo(self, node: StatementKanggo) -> str:
        iter_str = self._gen_eksp(node.iterabel)
        baris = [f"{self._inden()}for {node.pengenal} in {iter_str}:"]
        self.level_inden += 1
        if node.awak:
            for stmt in node.awak:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")
        self.level_inden -= 1
        return "\n".join(baris)

    def _gen_kanggo_c(self, node: StatementKanggoC) -> str:
        """Terjemahno kanggo gaya-C dadi while Python"""
        baris = []

        if node.inisialisasi:
            baris.append(self._gen_stmt(node.inisialisasi))

        kondisi = self._gen_eksp(node.kondisi)
        baris.append(f"{self._inden()}while {kondisi}:")

        self.level_inden += 1
        if node.awak:
            for stmt in node.awak:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")

        if node.langkah:
            baris.append(self._gen_stmt(node.langkah))
        self.level_inden -= 1

        return "\n".join(baris)

    def _gen_bali(self, node: StatementBali) -> str:
        if node.nilai:
            return f"{self._inden()}return {self._gen_eksp(node.nilai)}"
        return f"{self._inden()}return"

    def _gen_cetakno(self, node: StatementCetakno) -> str:
        eksp_strs = ", ".join(self._gen_eksp(e) for e in node.ekspresi)
        return f"{self._inden()}print({eksp_strs})"

    def _gen_eksp(self, node: SimpulAST) -> str:
        if isinstance(node, LiteralNomer):
            return str(node.nilai)

        if isinstance(node, LiteralTulisan):
            return node.nilai

        if isinstance(node, LiteralBool):
            return "True" if node.nilai else "False"

        if isinstance(node, LiteralKosong):
            return "None"

        if isinstance(node, Pengenal):
            return node.jeneng

        if isinstance(node, EkspresiDua):
            kiwa = self._gen_eksp(node.kiwa)
            tengen = self._gen_eksp(node.tengen)

            # Map operator Jawa → Python
            op_map = {
                'lan': 'and',
                'utawa': 'or',
                '==': '==', '!=': '!=',
                '<': '<', '>': '>',
                '<=': '<=', '>=': '>=',
                '+': '+', '-': '-',
                '*': '*', '/': '/',
                '%': '%', '**': '**',
            }
            op_py = op_map.get(node.operator, node.operator)
            return f"({kiwa} {op_py} {tengen})"

        if isinstance(node, EkspresiSiji):
            operan = self._gen_eksp(node.operan)
            op_map = {
                '-': '-',
                '+': '+',
                'ora': 'not ',
            }
            op_py = op_map.get(node.operator, node.operator)
            return f"({op_py}{operan})"

        if isinstance(node, PanggilFungsi):
            args = ", ".join(self._gen_eksp(a) for a in node.argumen)
            return f"{node.jeneng}({args})"

        if isinstance(node, EkspresiDaftar):
            els = ", ".join(self._gen_eksp(e) for e in node.elemen)
            return f"[{els}]"

        if isinstance(node, AksesIndeks):
            obj = self._gen_eksp(node.obyek)
            idx = self._gen_eksp(node.indeks)
            return f"{obj}[{idx}]"

        if isinstance(node, StatementCetakno):
            return self._gen_cetakno(node)

        return f"# [EKSPRESI ORA DIKENAL: {type(node).__name__}]"

    def tampilno_kode(self):
        print("\n" + "="*60)
        print("  ASIL GENERASI KODE PYTHON")
        print("="*60)
        kode = self.generate()
        for i, baris in enumerate(kode.split('\n'), 1):
            print(f"  {i:3} | {baris}")
        print("="*60)
        return kode

    def ana_kesalahan(self) -> bool:
        return len(self.kesalahan) > 0
