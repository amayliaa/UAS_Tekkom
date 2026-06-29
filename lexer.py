"""
=============================================================
  KOMPILER MINI BAHASA JAWA
  Modul: LEXER (Analisis Leksikal)
  Ngubah kode sumber dadi token-token
=============================================================
"""

import re
from dataclasses import dataclass
from typing import List, Optional


# ─── TOKEN DEFINITION ────────────────────────────────────────
@dataclass
class Token:
    tipe: str
    nilai: str
    baris: int
    kolom: int

    def __repr__(self):
        return f"Token({self.tipe}, {self.nilai!r}, baris={self.baris}, kol={self.kolom})"


# ─── TOKEN SPEC ──────────────────────────────────────────────
token_spec = [
    ('KOMENTAR_AKEH',         r'/\*[\s\S]*?\*/'),
    ('KOMENTAR_SIJI',         r'//[^\n]*'),
    ('FSTRING_GANDA',         r'f"([^"\\]|\\.)*"'),
    ('FSTRING_TUNGGAL',       r"f'([^'\\]|\\.)*'"),
    ('RAW_STRING_TUNGGAL',    r"r'[^']*'"),
    ('RAW_STRING_GANDA',      r'r"[^"]*"'),
    ('TULISAN_AKEH',          r'"""[\s\S]*?"""'),
    ('TULISAN_GANDA',         r'"([^"\\]|\\.)*"'),
    ('TULISAN_TUNGGAL',       r"'([^'\\]|\\.)*'"),
    ('DESIMAL',               r'\d+\.\d+'),
    ('NOMER',                 r'\d+'),

    # Keywords Bahasa Jawa
    ('GAWE_FUNGSI',           r'\bgawe\b'),        # nyieun → gawe (membuat fungsi)
    ('BALI',                  r'\bbali\b'),          # balikan → bali (return)
    ('YEN',                   r'\byen\b'),            # pami → yen (if)
    ('NANGING_YEN',           r'\bnanging_yen\b'),   # tapi_pami → nanging_yen (else if)
    ('LIYANE',                r'\bliyane\b'),         # silihna → liyane (else)
    ('KANGGO',                r'\bkanggo\b'),         # pikan → kanggo (for)
    ('NALIKA',                r'\bnalika\b'),         # salila → nalika (while)
    ('LAN',                   r'\blan\b'),             # jeung → lan (and)
    ('UTAWA',                 r'\butawa\b'),           # atawa → utawa (or)
    ('ORA',                   r'\bora\b'),             # lain → ora (not)
    ('MANDEG',                r'\bmandeg\b'),          # eureun → mandeg (break)
    ('TERUSNO',               r'\bterusno\b'),         # teraskeun → terusno (continue)
    ('TAMPILNO',              r'\btampilno\b'),        # cetak → tampilno (print)
    ('CETAKNO',               r'\bcetakno\b'),         # tampilkeun → cetakno (print alt)
    ('JENIS_INT',             r'\bangka\b'),           # angka → angka (int)
    ('JENIS_STR',             r'\btulisan\b'),         # tulisan (string)
    ('JENIS_FLOAT',           r'\bdesimal\b'),         # desimal (float)
    ('JENIS_BOOL',            r'\bbool\b'),            # bool
    ('BENER',                 r'\bbener\b'),           # bener (true)
    ('SALAH',                 r'\bsalah\b'),           # salah (false)
    ('KOSONG',                r'\bkosong\b'),          # kosong (null/none)
    ('DAFTAR',                r'\bdaftar\b'),          # daftar (list/array)

    # Identifiers & Operators
    ('PENGENAL',              r'[a-zA-Z_]\w*'),
    ('PADHA_KARO',            r'=='),
    ('ORA_PADHA',             r'!='),
    ('CILIK_PADHA',           r'<='),
    ('GEDHE_PADHA',           r'>='),
    ('LUWIH_CILIK',           r'<'),
    ('LUWIH_GEDHE',           r'>'),
    ('ISIAN',                 r'='),
    ('PANGKAT',               r'\*\*'),
    ('TAMBAH_ISIAN',          r'\+='),
    ('KURANG_ISIAN',          r'-='),
    ('KALI_ISIAN',            r'\*='),
    ('BAGI_ISIAN',            r'/='),
    ('TAMBAH',                r'\+'),
    ('KURANG',                r'-'),
    ('KALI',                  r'\*'),
    ('BAGI',                  r'/'),
    ('SISA_BAGI',             r'%'),

    # Delimiters
    ('KURUNG_BUKA',           r'\('),
    ('KURUNG_TUTUP',          r'\)'),
    ('KURAWAL_BUKA',          r'\{'),
    ('KURAWAL_TUTUP',         r'\}'),
    ('SIKU_BUKA',             r'\['),
    ('SIKU_TUTUP',            r'\]'),
    ('TITIK_KOMA',            r';'),
    ('TITIK_DUA',             r':'),
    ('KOMA',                  r','),
    ('TITIK',                 r'\.'),
    ('SPASI',                 r'\s+'),
    ('ORA_KENAL',             r'.'),
]


# ─── LEXER CLASS ─────────────────────────────────────────────
class Lexer:
    def __init__(self, sumber: str):
        self.sumber = sumber
        self.tokens: List[Token] = []
        self.kesalahan: List[str] = []

    def tokenisasi(self) -> List[Token]:
        """Ngubah kode sumber dadi daftar token"""
        pola_gabung = '|'.join(f'(?P<{tipe}>{pola})' for tipe, pola in token_spec)
        regex = re.compile(pola_gabung, re.DOTALL)

        baris = 1
        awal_baris = 0

        for m in regex.finditer(self.sumber):
            tipe = m.lastgroup
            nilai = m.group()
            kolom = m.start() - awal_baris + 1

            # Hitung baris
            if tipe == 'SPASI':
                newlines = nilai.count('\n')
                if newlines:
                    baris += newlines
                    awal_baris = m.start() + nilai.rfind('\n') + 1
                continue  # Skip spasi

            if tipe in ('KOMENTAR_AKEH', 'KOMENTAR_SIJI'):
                newlines = nilai.count('\n')
                if newlines:
                    baris += newlines
                    awal_baris = m.start() + nilai.rfind('\n') + 1
                continue  # Skip komentar

            if tipe == 'ORA_KENAL':
                err = f"Karakter ora dikenal '{nilai}' ing baris {baris}, kolom {kolom}"
                self.kesalahan.append(err)
                continue

            tok = Token(tipe, nilai, baris, kolom)
            self.tokens.append(tok)

        # Tambah token EOF
        self.tokens.append(Token('EOF', '', baris, 0))
        return self.tokens

    def tampilno_tokens(self):
        """Nampilno kabeh token"""
        print("\n" + "="*60)
        print("  ASIL ANALISIS LEKSIKAL (LEXER)")
        print("="*60)
        print(f"{'NO':<4} {'TIPE':<25} {'NILAI':<20} {'BARIS':<6} {'KOLOM'}")
        print("-"*60)
        for i, tok in enumerate(self.tokens, 1):
            if tok.tipe != 'EOF':
                print(f"{i:<4} {tok.tipe:<25} {repr(tok.nilai):<20} {tok.baris:<6} {tok.kolom}")
        print("="*60)

    def ana_kesalahan(self) -> bool:
        return len(self.kesalahan) > 0

    def tampilno_kesalahan(self):
        print("\n[KESALAHAN LEXER]")
        for err in self.kesalahan:
            print(f"  ✗ {err}")
