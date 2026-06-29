# Kompiler Mini Bahasa Jawa
### Dokumentasi — Kompilasi & Interpretasi Bahasa

---

## 1. Pendahuluan

Proyek iki mbangun **kompiler mini** kanggo basa pamrograman lokal sing jenenge **Bahasa Jawa Compiler**, nggunakno sintaksis lan kosakata Basa Jawa. Kompiler iki ngubah kode sumber Bahasa Jawa dadi kode **Python** sing bisa langsung dijalanno, liwat enem fase standar kompilasi:

```
Kode Sumber (.jawa)
        │
        ▼
   [1] LEXER  ──────────► Token-token
        │
        ▼
   [2] PARSER ──────────► AST (Abstract Syntax Tree)
        │
        ▼
   [3] SEMANTIC ANALYSIS ► Validasi jenis & simbol
        │
        ▼
   [4] OPTIMIZER ───────► AST sing dioptimasi
        │
        ▼
   [5] CODE GENERATOR ──► Kode Python
        │
        ▼
   [6] EXECUTION ───────► Asil Output
```

---

## 2. Struktur Proyek

| File | Fungsi |
|---|---|
| `lexer.py` | Analisis leksikal (tokenisasi) |
| `parser.py` | Analisis sintaksis (parsing → AST) |
| `ast_nodes.py` | Definisi struktur AST |
| `semantic.py` | Analisis semantik (validasi jenis & simbol) |
| `optimizer.py` | Optimasi kode (constant folding, dead code elimination) |
| `code_generator.py` | Generasi kode Python |
| `compiler.py` | Pipeline utama + program demo |
| `contoh.jawa` | Contoh program lengkap ing Bahasa Jawa |

---

## 3. Désain Bahasa & Grammar

### 3.1 Filosofi Desain

Basa iki njupuk kosakata Basa Jawa kanggo kabeh *keyword* supaya gampang dimangerteni karo panyatur basa Jawa, dene struktur sintaksise nyonto gaya C/JavaScript (kurung kurawal `{}` kanggo blok, titik koma `;` kanggo statement).

### 3.2 Kosakata (Keywords)

| Keyword Jawa | Tegese | Cara Pakene |
|---|---|---|
| `gawe` | deklarasi fungsi | `gawe jeneng(param) { ... }` |
| `bali` | `return` | `bali ekspresi;` |
| `yen` | `if` | `yen (kondisi) { ... }` |
| `nanging_yen` | `else if` | `nanging_yen (kondisi) { ... }` |
| `liyane` | `else` | `liyane { ... }` |
| `nalika` | `while` | `nalika (kondisi) { ... }` |
| `kanggo` | `for` | `kanggo (x ing daftar) { ... }` |
| `lan` | `and` | `a lan b` |
| `utawa` | `or` | `a utawa b` |
| `ora` | `not` | `ora a` |
| `mandeg` | `break` | `mandeg;` |
| `terusno` | `continue` | `terusno;` |
| `tampilno` / `cetakno` | `print` | `tampilno(ekspresi);` |
| `angka` | tipe integer | `angka x = 10;` |
| `tulisan` | tipe string | `tulisan s = "halo";` |
| `desimal` | tipe float | `desimal pi = 3.14;` |
| `bool` | tipe boolean | `bool b = bener;` |
| `daftar` | tipe array/list | `daftar arr = [1,2,3];` |
| `bener` | `true` | `bener` |
| `salah` | `false` | `salah` |
| `kosong` | `null/None` | `kosong` |

### 3.3 Perbandingan dengan Bahasa Sunda (Asli)

| Bahasa Sunda | Bahasa Jawa | Arti |
|---|---|---|
| `nyieun` | `gawe` | buat/definisi fungsi |
| `balikan` | `bali` | return |
| `pami` | `yen` | if |
| `tapi_pami` | `nanging_yen` | else if |
| `silihna` | `liyane` | else |
| `salila` | `nalika` | while |
| `pikan` | `kanggo` | for |
| `jeung` | `lan` | and |
| `atawa` | `utawa` | or |
| `lain` | `ora` | not |
| `eureun` | `mandeg` | break |
| `teraskeun` | `terusno` | continue |
| `cetak` | `tampilno` | print |

---

## 4. Cara Nggunakno

### Njalanno Demo
```bash
python compiler.py 1   # Demo Fibonacci
python compiler.py 2   # Demo Jenis Data
python compiler.py 3   # Demo Kondisi & Loop
python compiler.py 4   # Demo Daftar/Array
python compiler.py 5   # Demo Faktorial Rekursif
```

### Njalanno File .jawa
```bash
python compiler.py contoh.jawa
```

### Mode Interaktif
```bash
python compiler.py
# Pilih 6 kanggo nulis kode dhewe
# Ketik RAMPUNG kanggo rampung input
```

---

## 5. Contoh Program

### Program Sederhana
```jawa
// Program Hello World
tampilno("Halo Dunia!");

// Variabel
angka x = 10;
tulisan jeneng = "Budi";
tampilno("Jeneng:", jeneng, "umur:", x, "taun");
```

### Kondisi lan Loop
```jawa
// Kondisi
yen (x > 5) {
    tampilno("x gedhe");
} nanging_yen (x == 5) {
    tampilno("x padha karo 5");
} liyane {
    tampilno("x cilik");
}

// Loop nalika
angka i = 0;
nalika (i < 10) {
    tampilno(i);
    i = i + 1;
}
```

### Fungsi Rekursif
```jawa
gawe faktorial(n) {
    yen (n <= 1) {
        bali 1;
    }
    bali n * faktorial(n - 1);
}

tampilno("5! =", faktorial(5));
```

---

## 6. Fitur Kompiler

- **Lexer**: Tokenisasi lengkap karo keyword Bahasa Jawa
- **Parser**: Recursive descent parser kanggo ekspresi lan statement
- **Analisis Semantik**: Pengecekan tipe data lan deklarasi variabel/fungsi
- **Optimizer**: Constant folding, dead code elimination, identity laws
- **Code Generator**: Output kode Python sing valid lan bisa dijalanno
