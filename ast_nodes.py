"""
=============================================================
  KOMPILER MINI BAHASA JAWA
  Modul: AST NODES (Abstract Syntax Tree)
  Mbangun struktur wit sintaksis abstrak
=============================================================
"""

from dataclasses import dataclass, field
from typing import List, Optional, Any


# ─── BASE NODE ───────────────────────────────────────────────
class SimpulAST:
    """Kelas induk kanggo kabeh simpul AST"""
    def tampilno(self, inden=0) -> str:
        raise NotImplementedError


# ─── PROGRAM ─────────────────────────────────────────────────
@dataclass
class Program(SimpulAST):
    isine: List[SimpulAST] = field(default_factory=list)

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        baris = [f"{sp}Program:"]
        for stmt in self.isine:
            baris.append(stmt.tampilno(inden + 2))
        return "\n".join(baris)


# ─── LITERALS ────────────────────────────────────────────────
@dataclass
class LiteralNomer(SimpulAST):
    nilai: int | float

    def tampilno(self, inden=0) -> str:
        return f"{' '*inden}LiteralNomer({self.nilai})"


@dataclass
class LiteralTulisan(SimpulAST):
    nilai: str

    def tampilno(self, inden=0) -> str:
        return f"{' '*inden}LiteralTulisan({self.nilai!r})"


@dataclass
class LiteralBool(SimpulAST):
    nilai: bool

    def tampilno(self, inden=0) -> str:
        return f"{' '*inden}LiteralBool({'bener' if self.nilai else 'salah'})"


@dataclass
class LiteralKosong(SimpulAST):
    def tampilno(self, inden=0) -> str:
        return f"{' '*inden}LiteralKosong"


# ─── IDENTIFIER ──────────────────────────────────────────────
@dataclass
class Pengenal(SimpulAST):
    jeneng: str

    def tampilno(self, inden=0) -> str:
        return f"{' '*inden}Pengenal({self.jeneng})"


# ─── EXPRESSIONS ─────────────────────────────────────────────
@dataclass
class EkspresiDua(SimpulAST):
    """Ekspresi loro sisi: kiwa operator tengen"""
    kiwa: SimpulAST
    operator: str
    tengen: SimpulAST

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}EkspresiDua({self.operator}):"]
        lines.append(f"{sp}  kiwa:")
        lines.append(self.kiwa.tampilno(inden + 4))
        lines.append(f"{sp}  tengen:")
        lines.append(self.tengen.tampilno(inden + 4))
        return "\n".join(lines)


@dataclass
class EkspresiSiji(SimpulAST):
    """Ekspresi siji sisi: operator operan"""
    operator: str
    operan: SimpulAST

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}EkspresiSiji({self.operator}):"]
        lines.append(self.operan.tampilno(inden + 2))
        return "\n".join(lines)


@dataclass
class PanggilFungsi(SimpulAST):
    jeneng: str
    argumen: List[SimpulAST] = field(default_factory=list)

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}PanggilFungsi({self.jeneng}):"]
        for arg in self.argumen:
            lines.append(arg.tampilno(inden + 2))
        return "\n".join(lines)


@dataclass
class AksesIndeks(SimpulAST):
    obyek: SimpulAST
    indeks: SimpulAST

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}AksesIndeks:"]
        lines.append(f"{sp}  obyek:")
        lines.append(self.obyek.tampilno(inden + 4))
        lines.append(f"{sp}  indeks:")
        lines.append(self.indeks.tampilno(inden + 4))
        return "\n".join(lines)


@dataclass
class EkspresiDaftar(SimpulAST):
    elemen: List[SimpulAST] = field(default_factory=list)

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}EkspresiDaftar:"]
        for el in self.elemen:
            lines.append(el.tampilno(inden + 2))
        return "\n".join(lines)


# ─── STATEMENTS ──────────────────────────────────────────────
@dataclass
class StatementIsian(SimpulAST):
    jeneng: str
    nilai: SimpulAST
    jenis_data: Optional[str] = None

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        jenis_str = f" [{self.jenis_data}]" if self.jenis_data else ""
        lines = [f"{sp}StatementIsian({self.jeneng}{jenis_str}):"]
        lines.append(self.nilai.tampilno(inden + 2))
        return "\n".join(lines)


@dataclass
class StatementYen(SimpulAST):
    kondisi: SimpulAST
    awak_bener: List[SimpulAST] = field(default_factory=list)
    nanging_yen: List[tuple] = field(default_factory=list)  # [(kondisi, awak)]
    awak_liyane: List[SimpulAST] = field(default_factory=list)

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementYen:"]
        lines.append(f"{sp}  kondisi:")
        lines.append(self.kondisi.tampilno(inden + 4))
        lines.append(f"{sp}  bener:")
        for s in self.awak_bener:
            lines.append(s.tampilno(inden + 4))
        for cond, body in self.nanging_yen:
            lines.append(f"{sp}  nanging_yen:")
            lines.append(cond.tampilno(inden + 4))
            for s in body:
                lines.append(s.tampilno(inden + 4))
        if self.awak_liyane:
            lines.append(f"{sp}  liyane:")
            for s in self.awak_liyane:
                lines.append(s.tampilno(inden + 4))
        return "\n".join(lines)


@dataclass
class StatementNalika(SimpulAST):
    kondisi: SimpulAST
    awak: List[SimpulAST] = field(default_factory=list)

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementNalika:"]
        lines.append(f"{sp}  kondisi:")
        lines.append(self.kondisi.tampilno(inden + 4))
        lines.append(f"{sp}  awak:")
        for s in self.awak:
            lines.append(s.tampilno(inden + 4))
        return "\n".join(lines)


@dataclass
class StatementKanggo(SimpulAST):
    pengenal: str
    iterabel: SimpulAST
    awak: List[SimpulAST] = field(default_factory=list)

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementKanggo({self.pengenal}):"]
        lines.append(f"{sp}  iterabel:")
        lines.append(self.iterabel.tampilno(inden + 4))
        lines.append(f"{sp}  awak:")
        for s in self.awak:
            lines.append(s.tampilno(inden + 4))
        return "\n".join(lines)


@dataclass
class StatementKanggoC(SimpulAST):
    """Gaya C: kanggo (init; kondisi; langkah) { ... }"""
    inisialisasi: Optional[SimpulAST]
    kondisi: SimpulAST
    langkah: Optional[SimpulAST]
    awak: List[SimpulAST] = field(default_factory=list)

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementKanggoC:"]
        if self.inisialisasi:
            lines.append(f"{sp}  inisialisasi:")
            lines.append(self.inisialisasi.tampilno(inden + 4))
        lines.append(f"{sp}  kondisi:")
        lines.append(self.kondisi.tampilno(inden + 4))
        if self.langkah:
            lines.append(f"{sp}  langkah:")
            lines.append(self.langkah.tampilno(inden + 4))
        lines.append(f"{sp}  awak:")
        for s in self.awak:
            lines.append(s.tampilno(inden + 4))
        return "\n".join(lines)


@dataclass
class DeklarasiFungsi(SimpulAST):
    jeneng: str
    parameter: List[str] = field(default_factory=list)
    awak: List[SimpulAST] = field(default_factory=list)
    jenis_bali: Optional[str] = None

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        params = ", ".join(self.parameter)
        lines = [f"{sp}DeklarasiFungsi({self.jeneng})[{params}]:"]
        for s in self.awak:
            lines.append(s.tampilno(inden + 2))
        return "\n".join(lines)


@dataclass
class StatementBali(SimpulAST):
    nilai: Optional[SimpulAST] = None

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementBali:"]
        if self.nilai:
            lines.append(self.nilai.tampilno(inden + 2))
        return "\n".join(lines)


@dataclass
class StatementCetakno(SimpulAST):
    ekspresi: List[SimpulAST] = field(default_factory=list)

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementCetakno:"]
        for e in self.ekspresi:
            lines.append(e.tampilno(inden + 2))
        return "\n".join(lines)


@dataclass
class StatementMandeg(SimpulAST):
    def tampilno(self, inden=0) -> str:
        return f"{' '*inden}StatementMandeg"


@dataclass
class StatementTerusno(SimpulAST):
    def tampilno(self, inden=0) -> str:
        return f"{' '*inden}StatementTerusno"


@dataclass
class StatementEkspresi(SimpulAST):
    ekspresi: SimpulAST

    def tampilno(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementEkspresi:"]
        lines.append(self.ekspresi.tampilno(inden + 2))
        return "\n".join(lines)
