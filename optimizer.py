"""
=============================================================
  KOMPILER MINI BAHASA JAWA
  Modul: CODE OPTIMIZATION (Optimasi Kode)
  Optimasi AST sadurunge code generation:
  - Constant Folding: 2 + 3 → 5
  - Dead Code Elimination
  - Constant Propagation
=============================================================
"""

from typing import List, Dict, Any, Optional
from ast_nodes import *


class Optimizer:
    def __init__(self, ast: Program):
        self.ast = ast
        self.catatan: List[str] = []
        self.itungan_optimasi = 0

    def optimasi(self) -> Program:
        """Jalanno kabeh optimasi"""
        print("\n" + "="*60)
        print("  OPTIMASI KODE")
        print("="*60)
        program_anyar = Program()
        for stmt in self.ast.isine:
            opt_stmt = self._opt_stmt(stmt)
            if opt_stmt is not None:
                program_anyar.isine.append(opt_stmt)

        print(f"  Total optimasi: {self.itungan_optimasi} transformasi")
        if self.catatan:
            print("\n  Catatan Optimasi:")
            for c in self.catatan:
                print(f"  ✓ {c}")
        else:
            print("  (ora ana optimasi sing diterapno)")
        print("="*60)
        return program_anyar

    def _opt_stmt(self, node: SimpulAST) -> Optional[SimpulAST]:
        if isinstance(node, StatementIsian):
            return StatementIsian(
                jeneng=node.jeneng,
                nilai=self._opt_eksp(node.nilai),
                jenis_data=node.jenis_data
            )

        if isinstance(node, DeklarasiFungsi):
            awak_anyar = [s for s in (self._opt_stmt(s) for s in node.awak) if s is not None]
            return DeklarasiFungsi(
                jeneng=node.jeneng,
                parameter=node.parameter,
                awak=awak_anyar,
                jenis_bali=node.jenis_bali
            )

        if isinstance(node, StatementYen):
            kondisi_opt = self._opt_eksp(node.kondisi)
            # Dead code elimination: yen (bener) tansah dijalanno
            if isinstance(kondisi_opt, LiteralBool):
                if kondisi_opt.nilai:
                    self._catat("Dead code elimination: blok 'liyane' dihapus (kondisi tansah bener)")
                    awak_anyar = [s for s in (self._opt_stmt(s) for s in node.awak_bener) if s is not None]
                    return Program(isine=awak_anyar)
                else:
                    self._catat("Dead code elimination: blok 'yen' dihapus (kondisi tansah salah)")
                    if node.awak_liyane:
                        awak_anyar = [s for s in (self._opt_stmt(s) for s in node.awak_liyane) if s is not None]
                        return Program(isine=awak_anyar)
                    return None

            awak_bener_opt = [s for s in (self._opt_stmt(s) for s in node.awak_bener) if s is not None]
            nanging_yen_opt = []
            for cond, body in node.nanging_yen:
                body_opt = [s for s in (self._opt_stmt(s) for s in body) if s is not None]
                nanging_yen_opt.append((self._opt_eksp(cond), body_opt))
            liyane_opt = [s for s in (self._opt_stmt(s) for s in node.awak_liyane) if s is not None]

            return StatementYen(
                kondisi=kondisi_opt,
                awak_bener=awak_bener_opt,
                nanging_yen=nanging_yen_opt,
                awak_liyane=liyane_opt
            )

        if isinstance(node, StatementNalika):
            kondisi_opt = self._opt_eksp(node.kondisi)
            if isinstance(kondisi_opt, LiteralBool) and not kondisi_opt.nilai:
                self._catat("Dead code elimination: loop 'nalika' dihapus (kondisi tansah salah)")
                return None
            awak_opt = [s for s in (self._opt_stmt(s) for s in node.awak) if s is not None]
            return StatementNalika(kondisi=kondisi_opt, awak=awak_opt)

        if isinstance(node, StatementKanggo):
            iter_opt = self._opt_eksp(node.iterabel)
            awak_opt = [s for s in (self._opt_stmt(s) for s in node.awak) if s is not None]
            return StatementKanggo(pengenal=node.pengenal, iterabel=iter_opt, awak=awak_opt)

        if isinstance(node, StatementKanggoC):
            inisialisasi_opt = self._opt_stmt(node.inisialisasi) if node.inisialisasi else None
            kondisi_opt = self._opt_eksp(node.kondisi)
            langkah_opt = self._opt_stmt(node.langkah) if node.langkah else None
            awak_opt = [s for s in (self._opt_stmt(s) for s in node.awak) if s is not None]
            return StatementKanggoC(
                inisialisasi=inisialisasi_opt, kondisi=kondisi_opt,
                langkah=langkah_opt, awak=awak_opt
            )

        if isinstance(node, StatementBali):
            nilai_opt = self._opt_eksp(node.nilai) if node.nilai else None
            return StatementBali(nilai=nilai_opt)

        if isinstance(node, StatementCetakno):
            eksp_opt = [self._opt_eksp(e) for e in node.ekspresi]
            return StatementCetakno(ekspresi=eksp_opt)

        if isinstance(node, StatementEkspresi):
            return StatementEkspresi(ekspresi=self._opt_eksp(node.ekspresi))

        return node

    def _opt_eksp(self, node: SimpulAST) -> SimpulAST:
        if not isinstance(node, EkspresiDua):
            if isinstance(node, EkspresiSiji):
                operan_opt = self._opt_eksp(node.operan)
                if node.operator == '-' and isinstance(operan_opt, LiteralNomer):
                    self._catat(f"Constant folding: -{operan_opt.nilai} → {-operan_opt.nilai}")
                    return LiteralNomer(-operan_opt.nilai)
                if node.operator == 'ora' and isinstance(operan_opt, LiteralBool):
                    self._catat(f"Constant folding: ora {operan_opt.nilai} → {not operan_opt.nilai}")
                    return LiteralBool(not operan_opt.nilai)
                return EkspresiSiji(operator=node.operator, operan=operan_opt)

            if isinstance(node, PanggilFungsi):
                argumen_opt = [self._opt_eksp(a) for a in node.argumen]
                return PanggilFungsi(jeneng=node.jeneng, argumen=argumen_opt)

            if isinstance(node, EkspresiDaftar):
                elemen_opt = [self._opt_eksp(e) for e in node.elemen]
                return EkspresiDaftar(elemen=elemen_opt)

            if isinstance(node, AksesIndeks):
                return AksesIndeks(
                    obyek=self._opt_eksp(node.obyek),
                    indeks=self._opt_eksp(node.indeks)
                )

            return node

        # ─ EkspresiDua ───────────────────────────────────────
        kiwa = self._opt_eksp(node.kiwa)
        tengen = self._opt_eksp(node.tengen)

        # Constant Folding — loro literal nomer
        if isinstance(kiwa, LiteralNomer) and isinstance(tengen, LiteralNomer):
            asil = self._itungo(kiwa.nilai, node.operator, tengen.nilai)
            if asil is not None:
                self._catat(
                    f"Constant folding: {kiwa.nilai} {node.operator} {tengen.nilai} → {asil}"
                )
                if isinstance(asil, bool):
                    return LiteralBool(asil)
                return LiteralNomer(asil)

        # Constant Folding — loro literal tulisan (concatenation)
        if (isinstance(kiwa, LiteralTulisan) and isinstance(tengen, LiteralTulisan)
                and node.operator == '+'):
            gabung = kiwa.nilai[:-1] + tengen.nilai[1:]
            self._catat("Constant folding: gabungan string")
            return LiteralTulisan(f'"{gabung}"')

        # Identity & Annihilation Laws
        if node.operator == '+':
            if isinstance(tengen, LiteralNomer) and tengen.nilai == 0:
                self._catat("Optimasi: X + 0 → X")
                return kiwa
            if isinstance(kiwa, LiteralNomer) and kiwa.nilai == 0:
                self._catat("Optimasi: 0 + X → X")
                return tengen

        if node.operator == '-':
            if isinstance(tengen, LiteralNomer) and tengen.nilai == 0:
                self._catat("Optimasi: X - 0 → X")
                return kiwa

        if node.operator == '*':
            if isinstance(tengen, LiteralNomer) and tengen.nilai == 1:
                self._catat("Optimasi: X * 1 → X")
                return kiwa
            if isinstance(kiwa, LiteralNomer) and kiwa.nilai == 1:
                self._catat("Optimasi: 1 * X → X")
                return tengen
            if (isinstance(tengen, LiteralNomer) and tengen.nilai == 0 or
                    isinstance(kiwa, LiteralNomer) and kiwa.nilai == 0):
                self._catat("Optimasi: X * 0 → 0")
                return LiteralNomer(0)

        if node.operator == '/':
            if isinstance(tengen, LiteralNomer) and tengen.nilai == 1:
                self._catat("Optimasi: X / 1 → X")
                return kiwa

        return EkspresiDua(kiwa=kiwa, operator=node.operator, tengen=tengen)

    def _itungo(self, kiwa, op, tengen):
        try:
            ops = {
                '+': lambda a, b: a + b,
                '-': lambda a, b: a - b,
                '*': lambda a, b: a * b,
                '/': lambda a, b: a / b if b != 0 else None,
                '%': lambda a, b: a % b,
                '**': lambda a, b: a ** b,
                '==': lambda a, b: a == b,
                '!=': lambda a, b: a != b,
                '<': lambda a, b: a < b,
                '>': lambda a, b: a > b,
                '<=': lambda a, b: a <= b,
                '>=': lambda a, b: a >= b,
            }
            if op in ops:
                return ops[op](kiwa, tengen)
        except Exception:
            pass
        return None

    def _catat(self, pesen: str):
        self.catatan.append(pesen)
        self.itungan_optimasi += 1
