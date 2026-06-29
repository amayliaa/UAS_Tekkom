"""
=============================================================
  KOMPILER MINI BAHASA JAWA
  Modul: PARSER (Analisis Sintaksis)
  Ngubah token dadi AST (Abstract Syntax Tree)
=============================================================
"""

from typing import List, Optional
from lexer import Token
from ast_nodes import *


class KesalahanParser(Exception):
    def __init__(self, pesen: str, baris: int = 0, kolom: int = 0):
        super().__init__(pesen)
        self.baris = baris
        self.kolom = kolom


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = [t for t in tokens if t.tipe != 'EOF']
        self.tokens.append(Token('EOF', '', 0, 0))
        self.pos = 0
        self.kesalahan: List[str] = []

    # ─── HELPERS ────────────────────────────────────────────
    def token_saiki(self) -> Token:
        return self.tokens[self.pos]

    def token_sabanjure(self) -> Token:
        if self.pos + 1 < len(self.tokens):
            return self.tokens[self.pos + 1]
        return Token('EOF', '', 0, 0)

    def maju(self) -> Token:
        tok = self.token_saiki()
        self.pos += 1
        return tok

    def cocog(self, *tipe_token: str) -> bool:
        return self.token_saiki().tipe in tipe_token

    def ngarepno(self, tipe: str) -> Token:
        tok = self.token_saiki()
        if tok.tipe != tipe:
            raise KesalahanParser(
                f"Dikarepno '{tipe}', nanging oleh '{tok.tipe}' ('{tok.nilai}')",
                tok.baris, tok.kolom
            )
        return self.maju()

    def isih_ana(self) -> bool:
        return not self.cocog('EOF')

    # ─── MAIN PARSE ─────────────────────────────────────────
    def parse(self) -> Program:
        """Entry point — ngasilno program"""
        program = Program()
        while self.isih_ana():
            pos_sadurunge = self.pos
            try:
                stmt = self.parse_statement()
                if stmt:
                    program.isine.append(stmt)
                while self.cocog('TITIK_KOMA'):
                    self.maju()
            except KesalahanParser as e:
                self.kesalahan.append(
                    f"Kesalahan ing baris {e.baris}, kolom {e.kolom}: {e}"
                )
                while self.isih_ana() and not self.cocog('TITIK_KOMA', 'KURAWAL_TUTUP'):
                    self.maju()
                if self.cocog('TITIK_KOMA'):
                    self.maju()

            if self.pos == pos_sadurunge:
                if self.isih_ana():
                    tok = self.token_saiki()
                    self.kesalahan.append(
                        f"Kesalahan ing baris {tok.baris}, kolom {tok.kolom}: "
                        f"ora bisa parse token '{tok.nilai}' (tipe: {tok.tipe})"
                    )
                self.maju()
        return program

    # ─── STATEMENTS ─────────────────────────────────────────
    def parse_statement(self) -> Optional[SimpulAST]:
        tok = self.token_saiki()

        if tok.tipe == 'GAWE_FUNGSI':
            return self.parse_fungsi()
        elif tok.tipe == 'YEN':
            return self.parse_yen()
        elif tok.tipe == 'NALIKA':
            return self.parse_nalika()
        elif tok.tipe == 'KANGGO':
            return self.parse_kanggo()
        elif tok.tipe == 'BALI':
            return self.parse_bali()
        elif tok.tipe in ('TAMPILNO', 'CETAKNO'):
            return self.parse_cetakno()
        elif tok.tipe == 'MANDEG':
            self.maju()
            return StatementMandeg()
        elif tok.tipe == 'TERUSNO':
            self.maju()
            return StatementTerusno()
        elif tok.tipe in ('JENIS_INT', 'JENIS_STR', 'JENIS_FLOAT', 'JENIS_BOOL', 'DAFTAR'):
            return self.parse_deklarasi_jenis()
        elif tok.tipe == 'PENGENAL':
            return self.parse_pengenal_stmt()
        else:
            eksp = self.parse_ekspresi()
            return StatementEkspresi(ekspresi=eksp)

    def parse_deklarasi_jenis(self) -> StatementIsian:
        """Parsing: angka x = 10;"""
        jenis = self.maju()  # ambil jenis_data token
        pengenal = self.ngarepno('PENGENAL')
        self.ngarepno('ISIAN')
        nilai = self.parse_ekspresi()
        return StatementIsian(jeneng=pengenal.nilai, nilai=nilai, jenis_data=jenis.tipe)

    def parse_pengenal_stmt(self) -> SimpulAST:
        """Parsing pengenal: bisa isian, compound assignment, utawa ekspresi"""
        pengenal = self.maju()

        # Compound assignment
        if self.cocog('TAMBAH_ISIAN', 'KURANG_ISIAN', 'KALI_ISIAN', 'BAGI_ISIAN'):
            op_tok = self.maju()
            op_map = {
                'TAMBAH_ISIAN': '+', 'KURANG_ISIAN': '-',
                'KALI_ISIAN': '*', 'BAGI_ISIAN': '/'
            }
            op = op_map[op_tok.tipe]
            nilai = self.parse_ekspresi()
            kiri = Pengenal(jeneng=pengenal.nilai)
            return StatementIsian(
                jeneng=pengenal.nilai,
                nilai=EkspresiDua(kiwa=kiri, operator=op, tengen=nilai)
            )

        # Assignment biasa
        if self.cocog('ISIAN'):
            self.maju()
            nilai = self.parse_ekspresi()
            return StatementIsian(jeneng=pengenal.nilai, nilai=nilai)

        # Ekspresi (misal panggilan fungsi)
        self.pos -= 1
        eksp = self.parse_ekspresi()
        return StatementEkspresi(ekspresi=eksp)

    def parse_fungsi(self) -> DeklarasiFungsi:
        """Parsing: gawe jeneng(param1, param2) { ... }"""
        self.ngarepno('GAWE_FUNGSI')
        jeneng = self.ngarepno('PENGENAL')
        self.ngarepno('KURUNG_BUKA')

        parameter = []
        while not self.cocog('KURUNG_TUTUP', 'EOF'):
            # Skip jenis data opsional
            if self.cocog('JENIS_INT', 'JENIS_STR', 'JENIS_FLOAT', 'JENIS_BOOL', 'DAFTAR'):
                self.maju()
            param = self.ngarepno('PENGENAL')
            parameter.append(param.nilai)
            if self.cocog('KOMA'):
                self.maju()

        self.ngarepno('KURUNG_TUTUP')
        self.ngarepno('KURAWAL_BUKA')

        awak = []
        while not self.cocog('KURAWAL_TUTUP', 'EOF'):
            stmt = self.parse_statement()
            if stmt:
                awak.append(stmt)
            while self.cocog('TITIK_KOMA'):
                self.maju()

        self.ngarepno('KURAWAL_TUTUP')
        return DeklarasiFungsi(jeneng=jeneng.nilai, parameter=parameter, awak=awak)

    def parse_yen(self) -> StatementYen:
        """Parsing: yen (kondisi) { ... } nanging_yen (...) { ... } liyane { ... }"""
        self.ngarepno('YEN')
        self.ngarepno('KURUNG_BUKA')
        kondisi = self.parse_ekspresi()
        self.ngarepno('KURUNG_TUTUP')
        self.ngarepno('KURAWAL_BUKA')

        awak_bener = []
        while not self.cocog('KURAWAL_TUTUP', 'EOF'):
            stmt = self.parse_statement()
            if stmt:
                awak_bener.append(stmt)
            while self.cocog('TITIK_KOMA'):
                self.maju()
        self.ngarepno('KURAWAL_TUTUP')

        nanging_yen = []
        while self.cocog('NANGING_YEN'):
            self.maju()
            self.ngarepno('KURUNG_BUKA')
            cond = self.parse_ekspresi()
            self.ngarepno('KURUNG_TUTUP')
            self.ngarepno('KURAWAL_BUKA')
            body = []
            while not self.cocog('KURAWAL_TUTUP', 'EOF'):
                stmt = self.parse_statement()
                if stmt:
                    body.append(stmt)
                while self.cocog('TITIK_KOMA'):
                    self.maju()
            self.ngarepno('KURAWAL_TUTUP')
            nanging_yen.append((cond, body))

        awak_liyane = []
        if self.cocog('LIYANE'):
            self.maju()
            self.ngarepno('KURAWAL_BUKA')
            while not self.cocog('KURAWAL_TUTUP', 'EOF'):
                stmt = self.parse_statement()
                if stmt:
                    awak_liyane.append(stmt)
                while self.cocog('TITIK_KOMA'):
                    self.maju()
            self.ngarepno('KURAWAL_TUTUP')

        return StatementYen(
            kondisi=kondisi,
            awak_bener=awak_bener,
            nanging_yen=nanging_yen,
            awak_liyane=awak_liyane
        )

    def parse_nalika(self) -> StatementNalika:
        """Parsing: nalika (kondisi) { ... }"""
        self.ngarepno('NALIKA')
        self.ngarepno('KURUNG_BUKA')
        kondisi = self.parse_ekspresi()
        self.ngarepno('KURUNG_TUTUP')
        self.ngarepno('KURAWAL_BUKA')

        awak = []
        while not self.cocog('KURAWAL_TUTUP', 'EOF'):
            stmt = self.parse_statement()
            if stmt:
                awak.append(stmt)
            while self.cocog('TITIK_KOMA'):
                self.maju()
        self.ngarepno('KURAWAL_TUTUP')
        return StatementNalika(kondisi=kondisi, awak=awak)

    def parse_kanggo(self) -> SimpulAST:
        """Parsing kanggo: bisa for-in utawa for gaya-C"""
        self.ngarepno('KANGGO')
        self.ngarepno('KURUNG_BUKA')

        # Cek yen iki kanggo gaya-C (init; kondisi; langkah)
        # Simpan posisi buat backtrack
        pos_simpen = self.pos

        # Coba deteksi: yen ana TITIK_KOMA ing kurung, iki gaya-C
        # Hitung token nganti KURUNG_TUTUP
        depth = 1
        pos_scan = self.pos
        ana_titik_koma = False
        ana_kata_dina = False

        while pos_scan < len(self.tokens) and depth > 0:
            t = self.tokens[pos_scan]
            if t.tipe == 'KURUNG_BUKA':
                depth += 1
            elif t.tipe == 'KURUNG_TUTUP':
                depth -= 1
            elif t.tipe == 'TITIK_KOMA' and depth == 1:
                ana_titik_koma = True
                break
            elif t.nilai == 'ing' and depth == 1:
                ana_kata_dina = True
                break
            pos_scan += 1

        if ana_titik_koma:
            return self.parse_kanggo_c()
        else:
            return self.parse_kanggo_in()

    def parse_kanggo_in(self) -> StatementKanggo:
        """Parsing: kanggo (x ing daftar) { ... }"""
        pengenal = self.ngarepno('PENGENAL')
        # Harap kata 'ing' (in Jawa = 'ing')
        tok_ing = self.token_saiki()
        if tok_ing.nilai == 'ing':
            self.maju()
        else:
            raise KesalahanParser(
                f"Dikarepno 'ing', nanging oleh '{tok_ing.nilai}'",
                tok_ing.baris, tok_ing.kolom
            )
        iterabel = self.parse_ekspresi()
        self.ngarepno('KURUNG_TUTUP')
        self.ngarepno('KURAWAL_BUKA')

        awak = []
        while not self.cocog('KURAWAL_TUTUP', 'EOF'):
            stmt = self.parse_statement()
            if stmt:
                awak.append(stmt)
            while self.cocog('TITIK_KOMA'):
                self.maju()
        self.ngarepno('KURAWAL_TUTUP')
        return StatementKanggo(pengenal=pengenal.nilai, iterabel=iterabel, awak=awak)

    def parse_kanggo_c(self) -> StatementKanggoC:
        """Parsing: kanggo (init; kondisi; langkah) { ... }"""
        # Inisialisasi
        inisialisasi = None
        if not self.cocog('TITIK_KOMA'):
            if self.cocog('JENIS_INT', 'JENIS_STR', 'JENIS_FLOAT', 'JENIS_BOOL', 'DAFTAR'):
                inisialisasi = self.parse_deklarasi_jenis()
            elif self.cocog('PENGENAL'):
                inisialisasi = self.parse_pengenal_stmt()
        self.ngarepno('TITIK_KOMA')

        kondisi = self.parse_ekspresi()
        self.ngarepno('TITIK_KOMA')

        langkah = None
        if not self.cocog('KURUNG_TUTUP'):
            if self.cocog('PENGENAL'):
                langkah = self.parse_pengenal_stmt()

        self.ngarepno('KURUNG_TUTUP')
        self.ngarepno('KURAWAL_BUKA')

        awak = []
        while not self.cocog('KURAWAL_TUTUP', 'EOF'):
            stmt = self.parse_statement()
            if stmt:
                awak.append(stmt)
            while self.cocog('TITIK_KOMA'):
                self.maju()
        self.ngarepno('KURAWAL_TUTUP')

        return StatementKanggoC(
            inisialisasi=inisialisasi,
            kondisi=kondisi,
            langkah=langkah,
            awak=awak
        )

    def parse_bali(self) -> StatementBali:
        """Parsing: bali ekspresi;"""
        self.ngarepno('BALI')
        if self.cocog('TITIK_KOMA', 'KURAWAL_TUTUP', 'EOF'):
            return StatementBali()
        nilai = self.parse_ekspresi()
        return StatementBali(nilai=nilai)

    def parse_cetakno(self) -> StatementCetakno:
        """Parsing: tampilno(ekspresi, ...);"""
        self.maju()  # skip 'tampilno' atau 'cetakno'
        self.ngarepno('KURUNG_BUKA')

        ekspresi = []
        while not self.cocog('KURUNG_TUTUP', 'EOF'):
            ekspresi.append(self.parse_ekspresi())
            if self.cocog('KOMA'):
                self.maju()

        self.ngarepno('KURUNG_TUTUP')
        return StatementCetakno(ekspresi=ekspresi)

    # ─── EXPRESSIONS ────────────────────────────────────────
    def parse_ekspresi(self) -> SimpulAST:
        return self.parse_ekspresi_atau()

    def parse_ekspresi_atau(self) -> SimpulAST:
        kiwa = self.parse_ekspresi_lan()
        while self.cocog('UTAWA'):
            op = self.maju().nilai
            tengen = self.parse_ekspresi_lan()
            kiwa = EkspresiDua(kiwa=kiwa, operator='utawa', tengen=tengen)
        return kiwa

    def parse_ekspresi_lan(self) -> SimpulAST:
        kiwa = self.parse_ekspresi_ora()
        while self.cocog('LAN'):
            op = self.maju().nilai
            tengen = self.parse_ekspresi_ora()
            kiwa = EkspresiDua(kiwa=kiwa, operator='lan', tengen=tengen)
        return kiwa

    def parse_ekspresi_ora(self) -> SimpulAST:
        if self.cocog('ORA'):
            self.maju()
            operan = self.parse_ekspresi_bandingan()
            return EkspresiSiji(operator='ora', operan=operan)
        return self.parse_ekspresi_bandingan()

    def parse_ekspresi_bandingan(self) -> SimpulAST:
        kiwa = self.parse_ekspresi_tambah()
        while self.cocog('PADHA_KARO', 'ORA_PADHA', 'LUWIH_CILIK', 'LUWIH_GEDHE',
                          'CILIK_PADHA', 'GEDHE_PADHA'):
            op_tok = self.maju()
            op_map = {
                'PADHA_KARO': '==', 'ORA_PADHA': '!=',
                'LUWIH_CILIK': '<', 'LUWIH_GEDHE': '>',
                'CILIK_PADHA': '<=', 'GEDHE_PADHA': '>='
            }
            op = op_map[op_tok.tipe]
            tengen = self.parse_ekspresi_tambah()
            kiwa = EkspresiDua(kiwa=kiwa, operator=op, tengen=tengen)
        return kiwa

    def parse_ekspresi_tambah(self) -> SimpulAST:
        kiwa = self.parse_ekspresi_kali()
        while self.cocog('TAMBAH', 'KURANG'):
            op = self.maju().nilai
            tengen = self.parse_ekspresi_kali()
            kiwa = EkspresiDua(kiwa=kiwa, operator=op, tengen=tengen)
        return kiwa

    def parse_ekspresi_kali(self) -> SimpulAST:
        kiwa = self.parse_ekspresi_pangkat()
        while self.cocog('KALI', 'BAGI', 'SISA_BAGI'):
            op = self.maju().nilai
            tengen = self.parse_ekspresi_pangkat()
            kiwa = EkspresiDua(kiwa=kiwa, operator=op, tengen=tengen)
        return kiwa

    def parse_ekspresi_pangkat(self) -> SimpulAST:
        kiwa = self.parse_ekspresi_unary()
        if self.cocog('PANGKAT'):
            op = self.maju().nilai
            tengen = self.parse_ekspresi_pangkat()
            return EkspresiDua(kiwa=kiwa, operator=op, tengen=tengen)
        return kiwa

    def parse_ekspresi_unary(self) -> SimpulAST:
        if self.cocog('KURANG'):
            self.maju()
            operan = self.parse_ekspresi_primer()
            return EkspresiSiji(operator='-', operan=operan)
        if self.cocog('TAMBAH'):
            self.maju()
            return self.parse_ekspresi_primer()
        return self.parse_ekspresi_primer()

    def parse_ekspresi_primer(self) -> SimpulAST:
        tok = self.token_saiki()

        if tok.tipe == 'NOMER':
            self.maju()
            return LiteralNomer(int(tok.nilai))

        if tok.tipe == 'DESIMAL':
            self.maju()
            return LiteralNomer(float(tok.nilai))

        if tok.tipe in ('TULISAN_GANDA', 'TULISAN_TUNGGAL', 'TULISAN_AKEH',
                        'FSTRING_GANDA', 'FSTRING_TUNGGAL',
                        'RAW_STRING_GANDA', 'RAW_STRING_TUNGGAL'):
            self.maju()
            return LiteralTulisan(tok.nilai)

        if tok.tipe == 'BENER':
            self.maju()
            return LiteralBool(True)

        if tok.tipe == 'SALAH':
            self.maju()
            return LiteralBool(False)

        if tok.tipe == 'KOSONG':
            self.maju()
            return LiteralKosong()

        if tok.tipe == 'KURUNG_BUKA':
            self.maju()
            eksp = self.parse_ekspresi()
            self.ngarepno('KURUNG_TUTUP')
            return eksp

        if tok.tipe == 'SIKU_BUKA':
            return self.parse_daftar_literal()

        if tok.tipe in ('TAMPILNO', 'CETAKNO'):
            return self.parse_cetakno_eksp()

        if tok.tipe == 'PENGENAL':
            return self.parse_pengenal_eksp()

        raise KesalahanParser(
            f"Token ora dikenal '{tok.nilai}' (tipe: {tok.tipe})",
            tok.baris, tok.kolom
        )

    def parse_daftar_literal(self) -> EkspresiDaftar:
        self.ngarepno('SIKU_BUKA')
        elemen = []
        while not self.cocog('SIKU_TUTUP', 'EOF'):
            elemen.append(self.parse_ekspresi())
            if self.cocog('KOMA'):
                self.maju()
        self.ngarepno('SIKU_TUTUP')
        return EkspresiDaftar(elemen=elemen)

    def parse_cetakno_eksp(self) -> StatementCetakno:
        self.maju()
        self.ngarepno('KURUNG_BUKA')
        ekspresi = []
        while not self.cocog('KURUNG_TUTUP', 'EOF'):
            ekspresi.append(self.parse_ekspresi())
            if self.cocog('KOMA'):
                self.maju()
        self.ngarepno('KURUNG_TUTUP')
        return StatementCetakno(ekspresi=ekspresi)

    def parse_pengenal_eksp(self) -> SimpulAST:
        tok = self.maju()
        jeneng = tok.nilai

        # Panggilan fungsi
        if self.cocog('KURUNG_BUKA'):
            self.maju()
            argumen = []
            while not self.cocog('KURUNG_TUTUP', 'EOF'):
                argumen.append(self.parse_ekspresi())
                if self.cocog('KOMA'):
                    self.maju()
            self.ngarepno('KURUNG_TUTUP')
            node = PanggilFungsi(jeneng=jeneng, argumen=argumen)
        else:
            node = Pengenal(jeneng=jeneng)

        # Akses indeks
        while self.cocog('SIKU_BUKA'):
            self.maju()
            indeks = self.parse_ekspresi()
            self.ngarepno('SIKU_TUTUP')
            node = AksesIndeks(obyek=node, indeks=indeks)

        return node

    # ─── UTILITIES ──────────────────────────────────────────
    def ana_kesalahan(self) -> bool:
        return len(self.kesalahan) > 0

    def tampilno_kesalahan(self):
        print("\n[KESALAHAN PARSER]")
        for err in self.kesalahan:
            print(f"  ✗ {err}")
