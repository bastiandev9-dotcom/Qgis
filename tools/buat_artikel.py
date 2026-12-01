import json
import os
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
FIG = DOCS / "figures"
A = json.loads((DOCS / "analisis.json").read_text(encoding="utf-8"))

FONT = "Times New Roman"


def idnum(n, dec=0):
    s = f"{n:,.{dec}f}"
    if dec:
        return s.replace(",", "X").replace(".", ",").replace("X", ".")
    return s.replace(",", ".")


def dec(n, digits=2):
    return f"{n:.{digits}f}".replace(".", ",")


IND = A["industri"]
TK = A["tk"]
R = A["ratio"]
PR = A["pearson"]
SR = A["spearman"]
PR2 = A["pearson_no_purworejo"]
SR2 = A["spearman_no_purworejo"]


def set_rfonts(rpr, name=FONT):
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), name)


doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.5)
sec.bottom_margin = Cm(2.5)
sec.left_margin = Cm(2.5)
sec.right_margin = Cm(2.5)

normal = doc.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(11)
set_rfonts(normal.element.get_or_add_rPr())
normal.paragraph_format.line_spacing = 1.15
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for style_name, size, before, after in (("Heading 1", 12, 14, 8), ("Heading 2", 11, 10, 6)):
    st = doc.styles[style_name]
    st.font.name = FONT
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    set_rfonts(st.element.get_or_add_rPr())
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    st.paragraph_format.line_spacing = 1.15

doc.core_properties.title = ("Pemetaan dan Analisis Spasial Sebaran Industri dan "
                             "Tenaga Kerja Industri di Provinsi Jawa Tengah Tahun 2025")
doc.core_properties.author = "[Nama Mahasiswa]"
doc.core_properties.subject = "Artikel Ilmiah Sistem Informasi Geografis"
doc.core_properties.keywords = ("Sistem Informasi Geografis; sebaran industri; "
                                "tenaga kerja; analisis spasial; Jawa Tengah")


def para(text="", size=11, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         before=0, after=6, line=1.15, keep_next=False, indent=None):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.keep_with_next = keep_next
    if indent is not None:
        pf.first_line_indent = Cm(indent)
    if text:
        run = p.add_run(text)
        run.font.size = Pt(size)
        run.font.name = FONT
        run.bold = bold
        run.italic = italic
        set_rfonts(run._element.get_or_add_rPr())
    return p


def rich(parts, size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=6, line=1.15):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = line
    for text, bold, italic in parts:
        run = p.add_run(text)
        run.font.size = Pt(size)
        run.font.name = FONT
        run.bold = bold
        run.italic = italic
        set_rfonts(run._element.get_or_add_rPr())
    return p


def caption(text, size=9.5, before=4, after=12, keep_next=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_with_next = keep_next
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.name = FONT
    set_rfonts(run._element.get_or_add_rPr())
    return p


def figure(filename, width_cm, cap):
    path = FIG / filename
    assert path.exists(), f"gambar tidak ditemukan: {path}"
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(cap)


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def fill_cell(cell, text, bold=False, size=10, align=WD_ALIGN_PARAGRAPH.CENTER,
              fill=None):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run(str(text))
    run.font.size = Pt(size)
    run.font.name = FONT
    run.bold = bold
    set_rfonts(run._element.get_or_add_rPr())
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    if fill:
        shade(cell, fill)


def make_table(headers, rows, widths, size=10, header_fill="F5F5F4",
               align_cols=None, total_row=False):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)

    for i, h in enumerate(headers):
        fill_cell(table.rows[0].cells[i], h, bold=True, size=size, fill=header_fill)
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)

    for r_idx, row in enumerate(rows):
        cells = table.add_row().cells
        is_total = total_row and r_idx == len(rows) - 1
        for i, val in enumerate(row):
            al = WD_ALIGN_PARAGRAPH.LEFT if i == (align_cols or {}).get("left", -1) else WD_ALIGN_PARAGRAPH.CENTER
            fill_cell(cells[i], val, bold=is_total, size=size,
                      align=al, fill="F5F5F4" if is_total else None)
        tr_pr = table.rows[-1]._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        tr_pr.append(cant)

    for row in table.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    return table


def add_page_number():
    footer_p = sec.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer_p.add_run()
    run.font.size = Pt(9)
    run.font.name = FONT
    set_rfonts(run._element.get_or_add_rPr())
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


# ---------------------------------------------------------------- identitas
para("[Mata Kuliah Sistem Informasi Geografis]", size=10, bold=False,
     align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("[Program Studi] — [Fakultas/Universitas]", size=10,
     align=WD_ALIGN_PARAGRAPH.CENTER, after=14)
para("Pemetaan dan Analisis Spasial Sebaran Industri dan Tenaga Kerja Industri "
     "di Provinsi Jawa Tengah Tahun 2025", size=14, bold=True,
     align=WD_ALIGN_PARAGRAPH.CENTER, after=10, line=1.2)
para("[Nama Mahasiswa]", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("[NPM] — Kelas [Kelas]", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("[Alamat Surel]", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, after=16)

# ---------------------------------------------------------------- abstrak
para("ABSTRAK", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=8, keep_next=True)
ABSTRAK = (
    "Sektor industri pengolahan merupakan penopang utama perekonomian Provinsi Jawa Tengah "
    "dengan kontribusi 33,39 persen terhadap PDRB pada 2025, tetapi data BPS yang tersaji "
    "dalam bentuk tabel 35 kabupaten/kota sulit memperlihatkan pola sebaran antarwilayah "
    "secara sekilas. Penelitian ini bertujuan memetakan sebaran jumlah industri dan tenaga "
    "kerja industri di Provinsi Jawa Tengah tahun 2025 serta menganalisis kesesuaian pola "
    "keduanya. Pendekatan yang digunakan adalah deskriptif kuantitatif dengan analisis "
    "spasial berbasis Sistem Informasi Geografis. Data jumlah industri dan tenaga kerja dari "
    "BPS Provinsi Jawa Tengah dipadankan dengan batas administrasi kabupaten/kota, "
    "diklasifikasikan ke dalam tiga kelas, dan divisualisasikan sebagai peta koroplet "
     "menggunakan QGIS; analisis dilengkapi penghitungan rasio tenaga kerja per unit industri "
     "serta korelasi Pearson dan Spearman. Hasil pemetaan juga disajikan sebagai peta "
     "interaktif berbasis web. Hasil menunjukkan total 254.758 unit industri dan "
    "3.703.980 tenaga kerja. Tenaga kerja terkonsentrasi di koridor Semarang–Kudus–Jepara "
    "yang menampung 37,2 persen pekerja, sedangkan jumlah industri tertinggi berada di "
    "Purworejo. Korelasi keduanya sangat lemah (r = −0,025; p = 0,89), sehingga banyaknya "
    "industri tidak diikuti banyaknya tenaga kerja. Pemetaan SIG mengungkap ketidaksesuaian "
    "pola yang tidak tampak pada tabel dan dapat menjadi dasar awal penentuan prioritas "
    "kebijakan industri dan ketenagakerjaan."
)
para(ABSTRAK, size=11, after=6)
rich([("Kata kunci: ", True, False),
      ("Sistem Informasi Geografis; sebaran industri; tenaga kerja; analisis spasial; "
       "Jawa Tengah", False, True)], after=6)

# ---------------------------------------------------------------- pendahuluan
doc.add_heading("1. PENDAHULUAN", level=1)
para("Provinsi Jawa Tengah merupakan salah satu basis industri manufaktur di Indonesia. "
     "Sektor industri pengolahan menjadi kontributor terbesar terhadap produk domestik "
     "regional bruto (PDRB) provinsi ini, yaitu 33,39 persen pada tahun 2025 [1]. Besarnya "
     "peran sektor tersebut tidak terlepas dari keberadaan ratusan ribu unit industri yang "
     "tersebar di 35 kabupaten/kota, mulai dari industri berskala besar hingga usaha mikro "
     "dan kecil.")
para("Badan Pusat Statistik (BPS) Provinsi Jawa Tengah menyajikan data jumlah industri dan "
     "tenaga kerja industri menurut kabupaten/kota dalam bentuk tabel [2]. Tabel tersebut "
     "lengkap secara angka, tetapi sulit dipakai untuk membaca pola antarwilayah secara "
     "sekilas. Sebagai ilustrasi, pada tahun 2025 Kabupaten Purworejo tercatat memiliki "
     "38.691 unit industri dengan 49.903 tenaga kerja, sedangkan Kabupaten Kudus hanya "
     "memiliki 5.256 unit industri tetapi menyerap 373.541 tenaga kerja [2]. Perbedaan yang "
     "mencolok tersebut menunjukkan bahwa jumlah industri belum tentu sejalan dengan jumlah "
     "tenaga kerja yang terserap.")
para("Ketidaksesuaian pola sebaran tersebut penting untuk dipetakan karena berkaitan dengan "
     "perencanaan pembangunan wilayah dan pemerataan kesempatan kerja. Informasi tentang "
     "wilayah yang menjadi pusat penyerapan tenaga kerja, wilayah yang memiliki banyak unit "
     "usaha tetapi penyerapan tenaga kerjanya rendah, serta wilayah yang tertinggal dapat "
     "menjadi dasar awal bagi pemerintah daerah dalam menentukan prioritas kebijakan industri "
     "dan ketenagakerjaan. Data berbentuk tabel sulit memperlihatkan pola semacam itu karena "
     "pembaca harus membandingkan angka satu per satu. Sistem Informasi Geografis (SIG) dapat "
     "menghubungkan data atribut dengan data spasial berupa batas administrasi sehingga "
     "persebaran industri dan tenaga kerja dapat ditampilkan sebagai peta tematik dan "
     "dibandingkan secara langsung [3].")
para("Penelitian terdahulu telah memanfaatkan SIG untuk kajian industri, tetapi cakupannya "
     "berbeda dengan penelitian ini. Oswari dkk. [3] memetakan industri pengolahan pangan "
     "unggulan di Jawa Tengah untuk membangun basis data dan portal informasi, namun fokusnya "
     "pada komoditas pangan dan bukan pada perbandingan jumlah industri dengan tenaga kerja. "
     "Mulyani dkk. [4] dan Kurniawati dan Pujiarini [5] memetakan Industri Kecil dan Menengah "
     "(IKM) di Kabupaten Garut dan Kabupaten Bantul, sedangkan Ismayani dkk. [6] memetakan "
     "industri kecil rumah tangga di Kota Padang; ketiganya berfokus pada penyajian lokasi "
     "usaha. Faqi dkk. [7] memetakan sebaran industri dan penyerapan tenaga kerja di Kota "
     "Malang menggunakan WebGIS, tetapi cakupannya lima kecamatan dalam satu kota. Pada skala "
     "yang lebih luas, Arifin [8] menganalisis konsentrasi spasial penyerapan tenaga kerja "
     "industri manufaktur di Pulau Jawa dengan pendekatan ekonometri, Izzudin dkk. [9] "
     "menganalisis aglomerasi spasial tenaga kerja industri manufaktur Jawa Tengah pada "
     "periode 2005–2015, Arif dan Purnomo [10] mengidentifikasi klaster industri di Kota "
     "Surakarta dengan Exploratory Spatial Data Analysis, dan Harahap [11] mengukur "
     "konsentrasi spasial tenaga kerja manufaktur antarpulau. Dari penelusuran tersebut belum "
     "ditemukan kajian yang membandingkan jumlah industri dan tenaga kerja pada seluruh "
     "kabupaten/kota dalam satu provinsi melalui dua peta koroplet berdampingan, dilengkapi "
     "rasio dan korelasi, serta disajikan sebagai peta interaktif berbasis web, khususnya "
     "untuk Provinsi Jawa Tengah.")
para("Kebaruan penelitian ini terletak pada empat hal. Pertama, cakupan analisis meliputi "
     "seluruh 35 kabupaten/kota di Provinsi Jawa Tengah. Kedua, penelitian ini membandingkan "
     "dua peta koroplet secara berdampingan, yaitu jumlah industri dan jumlah tenaga kerja, "
     "sehingga ketidaksesuaian antarwilayah langsung terlihat. Ketiga, hasil pemetaan "
     "dilengkapi analisis rasio tenaga kerja per unit industri serta korelasi Pearson dan "
     "Spearman untuk menunjukkan seberapa jauh kedua variabel sejalan. Keempat, peta "
     "disajikan pula sebagai peta interaktif berbasis web sehingga pembaca dapat menelusuri "
     "nilai tiap wilayah secara mandiri.")
para("Berdasarkan permasalahan tersebut, penelitian ini bertujuan memetakan sebaran jumlah "
     "industri dan tenaga kerja industri di 35 kabupaten/kota Provinsi Jawa Tengah pada tahun "
     "2025 serta menganalisis kesesuaian pola sebaran keduanya. Hasil penelitian diharapkan "
     "memberikan gambaran awal mengenai wilayah yang menonjol dan wilayah yang perlu "
     "diprioritaskan, sekaligus menunjukkan manfaat SIG dalam mengomunikasikan data statistik "
     "industri secara spasial. Temuan yang diperoleh dibaca sebagai indikasi awal, bukan "
     "penilaian mutlak atas kinerja industri suatu wilayah.")

# ---------------------------------------------------------------- metode
doc.add_heading("2. METODE PENELITIAN", level=1)
doc.add_heading("2.1 Jenis dan Pendekatan Penelitian", level=2)
para("Penelitian ini menggunakan pendekatan deskriptif kuantitatif dengan analisis spasial. "
     "Data jumlah industri dan tenaga kerja dipetakan ke dalam peta tematik (koroplet) "
     "menggunakan SIG, kemudian dibandingkan secara visual dan dianalisis secara sederhana. "
     "Penelitian tidak menggunakan survei lapangan sehingga seluruh data bersumber dari "
     "publikasi resmi (data sekunder).")

doc.add_heading("2.2 Lokasi, Waktu, dan Unit Analisis", level=2)
para("Lokasi penelitian adalah Provinsi Jawa Tengah dengan unit analisis 35 wilayah "
     "administrasi tingkat kabupaten/kota, terdiri atas 29 kabupaten dan 6 kota. Data yang "
     "digunakan adalah data tahun 2025 yang diterbitkan oleh BPS Provinsi Jawa Tengah [2].")

doc.add_heading("2.3 Alat dan Bahan", level=2)
para("Perangkat lunak utama adalah QGIS Desktop 3.44.14 untuk memasukkan data atribut, "
     "mengklasifikasikan nilai, dan membuat peta tematik [12]. Peta interaktif dihasilkan "
     "melalui plugin qgis2web dan ditanam pada halaman web statis agar dapat diakses publik. "
     "Penghitungan rasio dan korelasi dilakukan menggunakan Python 3.12 dengan pustaka SciPy "
     "1.18.1, sedangkan gambar peta untuk artikel dirender ulang pada resolusi 300 dpi "
     "menggunakan pustaka matplotlib. Bahan penelitian berupa data nonspasial dari tabel BPS "
     "Provinsi Jawa Tengah tahun 2025 [2] dan data spasial berupa layer batas kabupaten/kota "
     "dari LapakGIS.com edisi Juli 2026 [13].")

doc.add_heading("2.4 Tahapan Penelitian", level=2)
para("Penelitian dilakukan dalam enam tahap. Pertama, pengumpulan data. Tabel jumlah "
     "industri dan tenaga kerja per kabupaten/kota diambil dari publikasi BPS Provinsi Jawa "
     "Tengah tahun 2025 [2], sedangkan batas administrasi diambil dalam bentuk layer poligon "
     "[13]. Kedua, pengolahan data. Nama wilayah pada tabel diseragamkan dengan nama pada "
     "layer, lalu jumlah industri dan tenaga kerja diisikan ke tabel atribut. Penjumlahan "
     "seluruh wilayah dicocokkan dengan baris total provinsi pada tabel BPS untuk memastikan "
     "tidak ada kesalahan input; hasilnya 254.758 unit industri dan 3.703.980 tenaga kerja. "
     "Ketiga, input ke QGIS. Layer batas kabupaten/kota dibuka di QGIS, lalu data atribut "
     "digabungkan sehingga setiap poligon memiliki nilai jumlah industri dan tenaga kerja. "
     "Keempat, klasifikasi dan pembuatan peta. Nilai dikelompokkan menjadi tiga kelas "
     "menggunakan simbologi graduated dengan gradasi warna dari terang ke gelap. Dua peta "
     "dibuat, yaitu peta jumlah industri (kelas 1.083–3.347; 3.348–7.397; dan 7.398–38.691 "
     "unit) dan peta jumlah tenaga kerja (kelas 1.808–49.241; 49.242–110.885; dan "
     "110.886–383.983 orang), masing-masing dengan label nama wilayah dan legenda. Batas "
     "kelas berasal dari hasil klasifikasi 3.347,67; 7.397,67; dan 110.885,33 yang dibulatkan. "
     "Kelima, analisis. Kedua peta dibandingkan untuk melihat wilayah yang polanya sama dan "
     "berbeda. Hasil visual diperkuat dengan penghitungan rasio tenaga "
     "kerja per unit industri serta koefisien korelasi Pearson dan Spearman. Sebagai uji "
     "sensitivitas, korelasi juga dihitung tanpa Kabupaten Purworejo yang merupakan pencilan "
     "pada variabel jumlah industri. Keenam, publikasi web. Peta diekspor melalui qgis2web "
     "dan disusun menjadi halaman web statis (landing page) dengan navigasi antarpeta agar "
     "hasil dapat dipaparkan dan diakses secara luas.")

doc.add_heading("2.5 Batasan Metode", level=2)
para("Analisis dilakukan pada tingkat kabupaten/kota sehingga tidak menggambarkan perbedaan "
     "antarkecamatan atau antardesa. Data tidak memuat skala usaha, kapasitas produksi, nilai "
     "tambah, maupun produktivitas, sehingga rasio yang dihitung menunjukkan perbandingan "
     "jumlah pekerja terhadap jumlah unit, bukan kecukupan atau kualitas lapangan kerja. "
     "Korelasi yang dihitung bersifat deskriptif dan tidak menunjukkan hubungan sebab-akibat. "
     "Klasifikasi tiga kelas juga bergantung pada nilai ambang yang dipilih, bukan kategori "
     "baku.")

# ---------------------------------------------------------------- data
doc.add_heading("3. DATA SPASIAL DAN NON SPASIAL", level=1)
para("Data spasial berupa batas administrasi 35 kabupaten/kota Provinsi Jawa Tengah dalam "
     "bentuk layer poligon yang digunakan sebagai dasar peta [13]. Setiap poligon dikenali "
     "melalui nama dan kode wilayah yang sejalan dengan kode wilayah BPS. Data nonspasial "
     "bersumber dari tabel BPS Provinsi Jawa Tengah tahun 2025 yang memuat jumlah industri dan "
     "jumlah tenaga kerja industri menurut kabupaten/kota [2]. Data yang dipetakan merupakan "
     "nilai total tiap wilayah; tidak ada layer terpisah menurut jenis atau skala industri.")
para("Pengolahan dilakukan dengan mencocokkan nama kabupaten/kota pada tabel atribut dengan "
     "layer administrasi, lalu menyajikannya menjadi dua peta koroplet. Warna terang digunakan "
     "untuk kelas nilai rendah dan warna gelap untuk kelas nilai tinggi. Rincian data dan "
     "sumbernya disajikan pada Tabel 1, sedangkan data lengkap 35 wilayah disajikan pada "
     "Tabel 2.")

caption("Tabel 1. Jenis data dan sumber yang digunakan dalam penelitian.",
        keep_next=True, after=4)
make_table(
    ["Variabel", "Bentuk Data", "Sumber"],
    [
        ["Batas kabupaten/kota Jawa Tengah (35 wilayah)", "Spasial (poligon)",
         "LapakGIS.com, layer BATAS_KABKOTA_AR edisi Juli 2026 [13]"],
        ["Jumlah industri tahun 2025", "Nonspasial (unit per wilayah)",
         "BPS Provinsi Jawa Tengah [2]"],
        ["Jumlah tenaga kerja industri tahun 2025", "Nonspasial (orang per wilayah)",
         "BPS Provinsi Jawa Tengah [2]"],
    ],
    widths=[5.6, 4.0, 6.4], size=10, align_cols={"left": 0},
)
para("Sumber: BPS Provinsi Jawa Tengah (2025) dan LapakGIS.com, diolah.", size=8.5,
     align=WD_ALIGN_PARAGRAPH.LEFT, before=2, after=10)

caption("Tabel 2. Jumlah industri dan tenaga kerja menurut kabupaten/kota di Provinsi "
        "Jawa Tengah, 2025.", keep_next=True, after=4)
rows = []
for i, r in enumerate(A["rows"], start=1):
    rows.append([str(i), r["kode"], r["name"], idnum(r["industri"]),
                 idnum(r["tk"]), dec(r["ratio"])])
rows.append(["", "3300", "Provinsi Jawa Tengah", idnum(A["total_industri"]),
             idnum(A["total_tk"]), dec(R["prov"])])
make_table(
    ["No", "Kode", "Kabupaten/Kota", "Industri (unit)", "Tenaga Kerja (orang)",
     "Rasio (pekerja/unit)"],
    rows,
    widths=[0.9, 1.5, 5.6, 2.7, 3.0, 2.3], size=9, total_row=True,
)
para("Sumber: BPS Provinsi Jawa Tengah (2025) [2], diolah. Rasio dihitung sebagai jumlah "
     "tenaga kerja dibagi jumlah unit industri.", size=8.5,
     align=WD_ALIGN_PARAGRAPH.LEFT, before=2, after=10)

# ---------------------------------------------------------------- hasil
doc.add_heading("4. HASIL DAN PEMBAHASAN", level=1)
doc.add_heading("4.1 Karakteristik Data", level=2)
para("Dataset terdiri atas 35 unit analisis dengan dua variabel, yaitu jumlah industri (unit) "
     "dan jumlah tenaga kerja industri (orang) tahun 2025. Secara total, Provinsi Jawa Tengah "
     f"memiliki {idnum(A['total_industri'])} unit industri dan {idnum(A['total_tk'])} tenaga "
     "kerja industri. Seperti terlihat pada Tabel 3, rata-rata jumlah industri per wilayah "
     f"({idnum(round(IND['mean']))} unit) jauh lebih besar daripada nilai mediannya "
     f"({idnum(IND['median'])} unit), yang menunjukkan bahwa distribusi jumlah industri "
     "menceng ke kanan atau terkonsentrasi pada sebagian kecil wilayah. Pola serupa terlihat "
     f"pada tenaga kerja: rata-rata {idnum(round(TK['mean']))} orang dengan median "
     f"{idnum(TK['median'])} orang.")

caption("Tabel 3. Statistik deskriptif jumlah industri dan tenaga kerja industri, 2025.",
        keep_next=True, after=4)
make_table(
    ["Variabel", "Minimum", "Maksimum", "Rata-rata", "Median", "Total"],
    [
        ["Jumlah industri (unit)", idnum(IND["min"]), idnum(IND["max"]),
         idnum(round(IND["mean"])), idnum(IND["median"]), idnum(A["total_industri"])],
        ["Tenaga kerja (orang)", idnum(TK["min"]), idnum(TK["max"]),
         idnum(round(TK["mean"])), idnum(TK["median"]), idnum(A["total_tk"])],
    ],
    widths=[4.4, 2.3, 2.3, 2.5, 2.3, 2.2], size=10, align_cols={"left": 0},
)
para("Sumber: BPS Provinsi Jawa Tengah (2025) [2], diolah.", size=8.5,
     align=WD_ALIGN_PARAGRAPH.LEFT, before=2, after=10)

para(f"Jumlah industri terendah berada di {IND['min_name']} ({idnum(IND['min'])} unit) dan "
     f"tertinggi di {IND['max_name']} ({idnum(IND['max'])} unit), sedangkan tenaga kerja "
     f"terendah berada di {TK['min_name']} ({idnum(TK['min'])} orang) dan tertinggi di "
     f"{TK['max_name']} ({idnum(TK['max'])} orang). Lima wilayah dengan tenaga kerja terbanyak "
     f"menyerap {dec(A['top5_tk_share'] * 100, 1)} persen dari seluruh tenaga kerja industri "
     "provinsi, dan koridor Semarang–Kudus–Jepara yang terdiri atas empat wilayah (Kabupaten "
     "Semarang, Kota Semarang, Kabupaten Kudus, dan Kabupaten Jepara) menyerap "
     f"{dec(A['corridor']['share_tk'] * 100, 1)} persen tenaga kerja meskipun hanya memuat "
     f"{dec(A['corridor']['share_industri'] * 100, 1)} persen unit industri.")

doc.add_heading("4.2 Analisis Sebaran dan Korelasi", level=2)
para(f"Rasio tenaga kerja per unit industri provinsi sebesar {dec(R['prov'])} pekerja per "
     f"unit dengan median {dec(R['median'])}. Nilai ini berbeda tajam antarkabupaten/kota, "
     f"yaitu berkisar dari {dec(R['min'])} pekerja per unit di {R['min_name']} hingga "
     f"{dec(R['max'])} pekerja per unit di {R['max_name']}. Kabupaten Purworejo yang memiliki "
     f"jumlah industri terbanyak justru mencatat rasio rendah, yaitu {dec(R['purworejo'])} "
     f"pekerja per unit, sedangkan Kabupaten Kudus mencatat {dec(R['kudus'])} pekerja per "
     "unit. Perbedaan ini mengindikasikan struktur industri yang berbeda antarkabupaten/kota; "
     "wilayah dengan banyak unit dimungkinkan didominasi usaha berskala kecil, sedangkan "
     "wilayah dengan sedikit unit dapat menjadi lokasi industri besar yang menyerap banyak "
     "pekerja. Namun, tabel BPS yang digunakan tidak memuat informasi skala usaha sehingga "
     "penjelasan tersebut perlu diuji lebih lanjut.")
para("Hasil penghitungan korelasi (Tabel 4) menunjukkan hubungan yang sangat lemah antara "
     "jumlah industri dan jumlah tenaga kerja. Koefisien korelasi Pearson sebesar "
     f"−{dec(abs(PR['r']), 3)} (p = {dec(PR['p'])}) dan koefisien korelasi Spearman sebesar "
     f"{dec(SR['rho'], 3)} (p = {dec(SR['p'])}) tidak signifikan pada tingkat 5 persen, baik "
     f"untuk seluruh 35 wilayah maupun setelah Kabupaten Purworejo dikeluarkan (Pearson "
     f"{dec(PR2['r'], 3)}; Spearman {dec(SR2['rho'], 3)}). Dengan demikian, pada tingkat "
     "kabupaten/kota tidak ditemukan pola yang konsisten antara banyaknya unit industri dan "
     "banyaknya tenaga kerja yang terserap. Hasil ini sejalan dengan temuan Faqi dkk. [7] di "
     "Kota Malang yang menunjukkan bahwa kecamatan dengan jumlah unit usaha terbanyak tidak "
     "selalu menjadi wilayah dengan penyerapan tenaga kerja tertinggi.")

caption("Tabel 4. Korelasi jumlah industri dengan jumlah tenaga kerja industri.",
        keep_next=True, after=4)
make_table(
    ["Cakupan", "Pearson (r)", "p-value", "Spearman (ρ)", "p-value"],
    [
        ["Seluruh wilayah (n = 35)", f"−{dec(abs(PR['r']), 3)}", dec(PR["p"]),
         dec(SR["rho"], 3), dec(SR["p"])],
        ["Tanpa Kabupaten Purworejo (n = 34)", dec(PR2["r"], 3), dec(PR2["p"]),
         dec(SR2["rho"], 3), dec(SR2["p"])],
    ],
    widths=[5.2, 2.7, 2.7, 2.7, 2.7], size=10, align_cols={"left": 0},
)
para("Sumber: perhitungan penulis dari data BPS 2025 [2].", size=8.5,
     align=WD_ALIGN_PARAGRAPH.LEFT, before=2, after=10)

doc.add_heading("4.3 Visualisasi Spasial", level=2)
high_ind = ", ".join(A["classes_industri"]["high"][:-1]) + ", dan " + A["classes_industri"]["high"][-1]
high_tk = ", ".join(A["classes_tk"]["high"][:-1]) + ", dan " + A["classes_tk"]["high"][-1]
low_ind = A["classes_industri"]["low"]
low_tk = A["classes_tk"]["low"]

para("Gambar 1 memperlihatkan sebaran jumlah industri. Kelas tertinggi (warna merah, "
     "7.398–38.691 unit) ditempati oleh " + high_ind + ". Sebaliknya, kelas terendah "
     "(warna biru muda, 1.083–3.347 unit) ditempati oleh 12 wilayah, antara lain "
     f"{low_ind[8]}, {low_ind[7]}, {low_ind[2]}, dan {low_ind[9]}. Persebaran kelas tertinggi "
     "membentuk pola yang menyebar di bagian tengah hingga timur provinsi, bukan hanya di "
     "koridor utara.")
figure("Gambar1_Peta_Industri_300dpi.png", 15.5,
       "Gambar 1. Peta sebaran jumlah industri per kabupaten/kota di Provinsi Jawa Tengah "
       "tahun 2025 (biru muda: kelas rendah; hijau: kelas sedang; merah: kelas tinggi). "
       "Sumber: data BPS 2025 [2] dan batas administrasi LapakGIS [13], diolah.")

para("Gambar 2 memperlihatkan sebaran jumlah tenaga kerja. Kelas tertinggi (warna merah, "
     "110.886–383.983 orang) ditempati oleh " + high_tk + ". Kelas terendah (warna kuning, "
     "1.808–49.241 orang) ditempati oleh 12 wilayah, antara lain "
     f"{low_tk[2]}, {low_tk[3]}, {low_tk[6]}, dan {low_tk[0]}. Pola tenaga kerja lebih "
     "terkonsentrasi di koridor utara (Semarang–Kudus–Jepara) dan kawasan Solo Raya "
     "(Kota Surakarta, Kabupaten Sukoharjo, Karanganyar, Wonogiri, Sragen, Boyolali, dan "
     "Klaten) yang "
     f"menyerap {dec(A['soloraya']['share_tk'] * 100, 1)} persen tenaga kerja, sedangkan "
     "wilayah barat dan tengah-selatan relatif tertinggal.")
figure("Gambar2_Peta_Tenaga_Kerja_300dpi.png", 15.5,
       "Gambar 2. Peta sebaran jumlah tenaga kerja industri per kabupaten/kota di Provinsi "
       "Jawa Tengah tahun 2025 (kuning: kelas rendah; biru: kelas sedang; merah: kelas "
       "tinggi). Sumber: data BPS 2025 [2] dan batas administrasi LapakGIS [13], diolah.")

para("Perbandingan kedua peta menunjukkan bahwa wilayah dengan jumlah industri tinggi belum "
     "tentu memiliki tenaga kerja tinggi. Kabupaten Purworejo dan Kabupaten Wonosobo termasuk "
     "kelas industri tertinggi tetapi berada pada kelas tenaga kerja terendah, sedangkan "
     "Kabupaten Kudus, Kabupaten Semarang, dan Kota Semarang termasuk kelas tenaga kerja "
     f"tertinggi tetapi berada pada kelas industri rendah. Gambar 3 memperkuat gambaran "
     "tersebut: rasio tenaga kerja per unit industri di Kabupaten Purworejo "
     f"({dec(R['purworejo'])}) dan Kabupaten Kebumen ({dec(R['min'])}) jauh di bawah rasio "
     f"provinsi ({dec(R['prov'])}), sementara Kabupaten Kudus ({dec(R['kudus'])}), Kabupaten "
     "Semarang (69,51), dan Kabupaten Brebes (" + dec(R["max"]) + ") jauh di atasnya.")
figure("Gambar3_Rasio_Tenaga_Kerja.png", 14.5,
       "Gambar 3. Rasio tenaga kerja per unit industri menurut kabupaten/kota, 2025. "
       "Sumber: perhitungan penulis dari data BPS 2025 [2].")

para("Gambar 4 menyajikan hubungan antara jumlah industri dan jumlah tenaga kerja untuk "
     "seluruh wilayah. Titik-titik data tidak membentuk pola linear; beberapa wilayah menjadi "
     "pencilan, yaitu Purworejo pada sumbu jumlah industri serta Kabupaten Semarang, Kudus, "
     "dan Brebes pada sumbu tenaga kerja. Nilai korelasi Pearson yang mendekati nol "
     "menggambarkan kondisi tersebut: secara statistik, kedua variabel tidak bergerak searah "
     "pada tingkat kabupaten/kota.")
figure("Gambar4_Scatter_Korelasi.png", 14.5,
       "Gambar 4. Hubungan jumlah industri dan jumlah tenaga kerja menurut kabupaten/kota, "
       "2025. Sumber: perhitungan penulis dari data BPS 2025 [2].")

doc.add_heading("4.4 Diskusi", level=2)
para("Temuan utama penelitian ini adalah sebaran industri dan tenaga kerja industri di "
     "Provinsi Jawa Tengah tidak merata dan tidak saling mengikuti. Tenaga kerja "
     "terkonsentrasi di koridor Semarang–Kudus–Jepara dan kawasan Solo Raya, sedangkan jumlah "
     "unit industri lebih menyebar dengan konsentrasi di wilayah tengah dan timur. Pola "
     "konsentrasi tenaga kerja ini sejalan dengan Arifin [8] yang menemukan bahwa industri "
     "manufaktur di Pulau Jawa terkonsentrasi pada kabupaten/kota tertentu dan cenderung "
     "memperbesar kesenjangan antarwilayah, serta Harahap [11] yang menunjukkan konsentrasi "
     "spasial tenaga kerja manufaktur yang tinggi di Pulau Jawa. Pada konteks Jawa Tengah, "
     "Izzudin dkk. [9] menemukan konsentrasi tenaga kerja manufaktur pada sebelas "
     "kabupaten/kota, dan Rif'ah dan Putri [14] mengukur aglomerasi industri pada 35 "
     "kabupaten/kota Jawa Tengah periode 2021–2023. Arif dan Purnomo [10] juga menunjukkan "
     "bahwa klaster industri terbentuk oleh kedekatan lokasi dan aglomerasi, yang tampak pada "
     "koridor utara Jawa Tengah yang dilalui jalur pantura. Pola semacam ini dapat dijelaskan "
     "oleh mekanisme aglomerasi dan increasing returns sebagaimana dikemukakan Krugman [15].")
para("Temuan kedua, yaitu tidak adanya hubungan yang konsisten antara jumlah industri dan "
     "tenaga kerja, memperlihatkan bahwa jumlah unit usaha bukan indikator yang memadai untuk "
     "menggambarkan penyerapan tenaga kerja. Perbandingan Purworejo dan Kudus menjadi contoh "
     "paling jelas: Purworejo memiliki lebih dari tujuh kali lipat unit industri dibandingkan "
     "Kudus, tetapi tenaga kerja yang diserap Kudus sekitar tujuh setengah kali lipat tenaga "
     "kerja Purworejo. Temuan serupa dilaporkan Faqi dkk. [7] di Kota Malang, yang menemukan "
     "kecamatan dengan unit usaha terbanyak (Kedungkandang) berbeda dari kecamatan dengan "
     "penyerapan tenaga kerja tertinggi (Sukun). Sebaliknya, penelitian yang berfokus pada "
     "pemetaan lokasi usaha seperti Mulyani dkk. [4] dan Kurniawati dan Pujiarini [5] belum "
     "membandingkan kedua variabel tersebut, sehingga penelitian ini melengkapi gambaran yang "
     "telah ada.")
para("Oswari dkk. [3] memetakan industri pengolahan pangan unggulan Jawa Tengah untuk "
     "mengidentifikasi potensi lokal dan membangun portal informasi. Penelitian ini berbeda "
     "karena membandingkan seluruh unit industri dengan penyerapan tenaga kerja pada tingkat "
     "kabupaten/kota, bukan memetakan komoditas unggulan. Dengan demikian, kedua kajian saling "
     "melengkapi: Oswari dkk. [3] menunjukkan apa yang diproduksi dan di mana, sedangkan "
     "penelitian ini menunjukkan di mana aktivitas industri menyerap pekerja. Perbedaan "
     "pendekatan juga tampak dibandingkan Arifin [8] yang menggunakan regresi dan Harahap [11] "
     "yang menggunakan indeks Theil; penelitian ini membatasi diri pada statistik deskriptif "
     "dan korelasi sederhana, sehingga hasilnya merupakan indikasi awal, bukan model penjelas.")
para("Secara praktis, hasil penelitian ini dapat digunakan sebagai penyaring awal penentuan "
     "prioritas. Wilayah dengan rasio tenaga kerja per unit sangat rendah seperti Purworejo, "
     "Kebumen, dan Wonosobo memiliki banyak unit usaha tetapi penyerapan tenaga kerjanya "
     "rendah, sehingga penguatan usaha dan peningkatan skala usaha dapat menjadi perhatian. "
     "Sebaliknya, wilayah dengan rasio sangat tinggi seperti Kudus, Kabupaten Semarang, dan "
     "Brebes bergantung pada industri padat karya, sehingga kelangsungan lapangan kerja di "
     "wilayah tersebut perlu dijaga. Penyajian hasil sebagai peta interaktif berbasis web "
     "juga memudahkan pemangku kepentingan menelusuri nilai tiap wilayah tanpa harus membaca "
     "tabel.")
para("Penelitian ini memiliki beberapa keterbatasan. Pertama, data agregat tingkat "
     "kabupaten/kota menyembunyikan variasi internal antarkecamatan. Kedua, data hanya "
     "mencakup satu tahun sehingga tidak dapat menunjukkan tren. Ketiga, data tidak memuat "
     "skala usaha, nilai tambah, dan produktivitas, padahal ketiganya diperlukan untuk menilai "
     "kualitas penyerapan tenaga kerja. Keempat, korelasi yang dihitung bersifat deskriptif "
     "dan tidak menguji hubungan kausal maupun ketergantungan spasial; untuk itu diperlukan "
     "analisis autokorelasi spasial seperti Moran's I atau Getis-Ord [10]. Kelima, klasifikasi "
     "tiga kelas menggunakan ambang yang dipilih saat pembuatan peta sehingga batas kelas "
     "dapat berbeda bila metode klasifikasi diubah. Oleh karena itu, temuan penelitian ini "
     "sebaiknya dibaca sebagai indikasi awal untuk perencanaan, bukan sebagai penilaian "
     "mutlak.")

# ---------------------------------------------------------------- kesimpulan
doc.add_heading("5. KESIMPULAN", level=1)
para("Berdasarkan hasil pemetaan dan analisis, dapat disimpulkan sebagai berikut.")
para(f"1) Sebaran industri dan tenaga kerja industri di Provinsi Jawa Tengah tahun 2025 tidak "
     f"merata. Jumlah industri tertinggi berada di {IND['max_name']} ({idnum(IND['max'])} "
     f"unit) dan terendah di {IND['min_name']} ({idnum(IND['min'])} unit), sedangkan tenaga "
     f"kerja tertinggi berada di {TK['max_name']} ({idnum(TK['max'])} orang) dan terendah di "
     f"{TK['min_name']} ({idnum(TK['min'])} orang).")
para(f"2) Tenaga kerja industri terkonsentrasi di koridor Semarang–Kudus–Jepara "
     f"({dec(A['corridor']['share_tk'] * 100, 1)} persen tenaga kerja provinsi) dan kawasan "
     f"Solo Raya ({dec(A['soloraya']['share_tk'] * 100, 1)} persen), sedangkan wilayah barat "
     "dan tengah-selatan relatif tertinggal.")
para(f"3) Jumlah industri tidak sejalan dengan jumlah tenaga kerja. Korelasi Pearson sebesar "
     f"−{dec(abs(PR['r']), 3)} (p = {dec(PR['p'])}) menunjukkan tidak ada hubungan linear "
     "yang berarti; Purworejo menjadi contoh banyak industri dengan sedikit pekerja, "
     "sedangkan Kudus sebaliknya.")
para("4) Pemetaan berbasis SIG dan publikasi peta interaktif web efektif mengomunikasikan "
     "ketidaksesuaian pola yang tidak tampak pada tabel.")
para("Penelitian lanjutan disarankan menambahkan data skala usaha dan nilai tambah, "
     "memperluas analisis ke tingkat kecamatan, memakai data beberapa tahun untuk melihat "
     "tren, serta menerapkan analisis autokorelasi spasial untuk menguji ketergantungan "
     "antarwilayah.")

# ---------------------------------------------------------------- referensi
doc.add_heading("REFERENSI", level=1)
REFS = [
    "[1] Badan Pusat Statistik Provinsi Jawa Tengah, “Profil Industri Mikro Kecil Provinsi "
    "Jawa Tengah 2025,” BPS Provinsi Jawa Tengah, Semarang, Publikasi No. 33000.26068, 2026. "
    "[Online]. Available: https://jateng.bps.go.id/id/publication/2026/10/09/"
    "a4a13c953be9bebb0f11b7e4/profil-industri-mikro-kecil-provinsi-jawa-tengah-2025.html",

    "[2] Badan Pusat Statistik Provinsi Jawa Tengah, “Jumlah Industri dan Tenaga Kerja "
    "Menurut Kabupaten/Kota di Provinsi Jawa Tengah, 2025,” Tabel Statistik, 2025. [Online]. "
    "Available: https://jateng.bps.go.id/id/statistics-table/2/MjY5NSMy/jumlah-industri-dan-"
    "tenaga-kerja-menurut-kabupaten--kota-di-provinsi-jawa-tengah.html",

    "[3] T. Oswari, F. Agustina, E. Haryatmi, and E. S. Suhendra, “Pemetaan Industri "
    "Pengolahan Pangan Unggulan Berbasis Sistem Informasi Geografis pada Propinsi Jawa "
    "Tengah,” Teknoin, vol. 22, no. 10, 2016, doi: 10.20885/teknoin.vol22.iss10.art9.",

    "[4] A. Mulyani, A. Sutedi, and H. Aulia, “Sistem Informasi Geografis Pemetaan Industri "
    "Kecil dan Menengah di Kabupaten Garut,” Jurnal Algoritma, vol. 21, no. 2, pp. 297–308, "
    "2024. [Online]. Available: https://jurnal.itg.ac.id/index.php/algoritma/article/view/1487",

    "[5] D. Kurniawati and E. H. Pujiarini, “Pemetaan Industri Kecil Menengah (IKM) Kabupaten "
    "Bantul Berbasis Sistem Informasi Geografis,” Jurnal Teknologi Informasi, vol. 11, "
    "no. 33, 2016, doi: 10.35842/jtir.v11i33.108.",

    "[6] N. Ismayani, H. Febrianto, D. E. Putri, A. Yanto, and R. Aprina, “Sebaran Lokasi "
    "Industri Kecil Rumah Tangga yang Ada di Kota Padang Berbasis Sistem Informasi "
    "Geografis (SIG),” Jurnal Geosains West Science, vol. 4, no. 2, pp. 332–342, 2026, "
    "doi: 10.58812/jgws.v4i02.3610.",

    "[7] A. H. Faqi, B. A. Herlambang, and A. K. Anam, “Pemetaan Data Sebaran Industri dan "
    "Penyerapan Tenaga Kerja di Kota Malang Tahun 2024 dengan WebGIS,” Jurnal Multidisiplin "
    "Ilmu Akademik, vol. 3, no. 1, 2026, doi: 10.61722/jmia.v3i1.8175.",

    "[8] Z. Arifin, “Analisis Spasial Penyerapan Tenaga Kerja Industri Manufaktur Besar dan "
    "Sedang di Pulau Jawa,” Jurnal Humanity, vol. 7, no. 2, 2014. [Online]. Available: "
    "http://ejournal.umm.ac.id/index.php/humanity/article/view/1978",

    "[9] M. Izzudin, S. Ritohardoyo, and L. Muta’ali, “The Spatial Agglomeration of the Labor "
    "Manufacturing Industry in Central Java Province, 2005–2015,” Jurnal Pendidikan "
    "Geografi, vol. 27, no. 1, pp. 38–50, 2022, doi: 10.17977/um017v27i12022p38-50.",

    "[10] M. Arif and D. Purnomo, “Measuring Spatial Cluster for Leading Industries in "
    "Surakarta with Exploratory Spatial Data Analysis (ESDA),” Jurnal Ekonomi Pembangunan: "
    "Kajian Masalah Ekonomi dan Pembangunan, vol. 18, no. 1, 2017, "
    "doi: 10.23917/jep.v18i1.4178.",

    "[11] E. F. Harahap, “The Spatial Concentration of Manufacturing Industry Workforce: Is "
    "There a Change?,” Jurnal Ipteks Terapan, vol. 15, no. 1, pp. 34–47, 2021, "
    "doi: 10.22216/jit.v15i1.32.",

    "[12] QGIS Development Team, “QGIS Geographic Information System,” versi 3.44.14. "
    "[Online]. Available: https://qgis.org/. [Diakses: 1 Desember 2026].",

    "[13] LapakGIS.com, “Batas Kabupaten/Kota (BATAS_KABKOTA_AR), edisi Juli 2026,” 2026. "
    "[Online]. Available: https://lapakgis.com/. [Diakses: 1 Desember 2026].",

    "[14] A. L. Rif’ah and R. N. Hidayati Putri, “Analisis Aglomerasi Industri di "
    "Kabupaten/Kota Jawa Tengah: Identifikasi dan Implikasi Kebijakan,” Independent: "
    "Journal of Economics, vol. 4, no. 3, pp. 80–87, 2024, "
    "doi: 10.26740/independent.v4i3.65908.",

    "[15] P. Krugman, “Increasing Returns and Economic Geography,” Journal of Political "
    "Economy, vol. 99, no. 3, pp. 483–499, 1991, doi: 10.1086/261763.",
]
for ref in REFS:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Cm(0.75)
    pf.first_line_indent = Cm(-0.75)
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.0
    run = p.add_run(ref)
    run.font.size = Pt(10)
    run.font.name = FONT
    set_rfonts(run._element.get_or_add_rPr())

add_page_number()

out_docx = Path(os.environ.get("OUT_DOCX", str(DOCS / "Jurnal_SIG_Jateng_2025.docx")))
doc.save(out_docx)

# ---------------------------------------------------------------- RIS
RIS = [
    """TY  - RPRT
AU  - Badan Pusat Statistik Provinsi Jawa Tengah
TI  - Profil Industri Mikro Kecil Provinsi Jawa Tengah 2025
PB  - BPS Provinsi Jawa Tengah
CY  - Semarang
PY  - 2026
UR  - https://jateng.bps.go.id/id/publication/2026/10/09/a4a13c953be9bebb0f11b7e4/profil-industri-mikro-kecil-provinsi-jawa-tengah-2025.html
ER  - """,
    """TY  - ELEC
AU  - Badan Pusat Statistik Provinsi Jawa Tengah
TI  - Jumlah Industri dan Tenaga Kerja Menurut Kabupaten/Kota di Provinsi Jawa Tengah, 2025
PY  - 2025
UR  - https://jateng.bps.go.id/id/statistics-table/2/MjY5NSMy/jumlah-industri-dan-tenaga-kerja-menurut-kabupaten--kota-di-provinsi-jawa-tengah.html
ER  - """,
    """TY  - JOUR
AU  - Oswari, Teddy
AU  - Agustina, Fenni
AU  - Haryatmi, Emy
AU  - Suhendra, Euphrasia Susy
TI  - Pemetaan Industri Pengolahan Pangan Unggulan Berbasis Sistem Informasi Geografis pada Propinsi Jawa Tengah
JO  - Teknoin
VL  - 22
IS  - 10
PY  - 2016
DO  - 10.20885/teknoin.vol22.iss10.art9
ER  - """,
    """TY  - JOUR
AU  - Mulyani, Asri
AU  - Sutedi, Ade
AU  - Aulia, Husni
TI  - Sistem Informasi Geografis Pemetaan Industri Kecil dan Menengah di Kabupaten Garut
JO  - Jurnal Algoritma
VL  - 21
IS  - 2
SP  - 297
EP  - 308
PY  - 2024
UR  - https://jurnal.itg.ac.id/index.php/algoritma/article/view/1487
ER  - """,
    """TY  - JOUR
AU  - Kurniawati, Deborah
AU  - Pujiarini, Erna Hudianti
TI  - Pemetaan Industri Kecil Menengah (IKM) Kabupaten Bantul Berbasis Sistem Informasi Geografis
JO  - Jurnal Teknologi Informasi
VL  - 11
IS  - 33
PY  - 2016
DO  - 10.35842/jtir.v11i33.108
ER  - """,
    """TY  - JOUR
AU  - Ismayani, Nina
AU  - Febrianto, Hary
AU  - Putri, Desi Eka
AU  - Yanto, Andri
AU  - Aprina, Risa
TI  - Sebaran Lokasi Industri Kecil Rumah Tangga yang Ada di Kota Padang Berbasis Sistem Informasi Geografis (SIG)
JO  - Jurnal Geosains West Science
VL  - 4
IS  - 2
SP  - 332
EP  - 342
PY  - 2026
DO  - 10.58812/jgws.v4i02.3610
ER  - """,
    """TY  - JOUR
AU  - Faqi, Alif Hikmatul
AU  - Herlambang, Bambang Agus
AU  - Anam, Ahmad Khoirul
TI  - Pemetaan Data Sebaran Industri dan Penyerapan Tenaga Kerja di Kota Malang Tahun 2024 dengan WebGIS
JO  - Jurnal Multidisiplin Ilmu Akademik
VL  - 3
IS  - 1
PY  - 2026
DO  - 10.61722/jmia.v3i1.8175
ER  - """,
    """TY  - JOUR
AU  - Arifin, Zainal
TI  - Analisis Spasial Penyerapan Tenaga Kerja Industri Manufaktur Besar dan Sedang di Pulau Jawa
JO  - Jurnal Humanity
VL  - 7
IS  - 2
PY  - 2014
UR  - http://ejournal.umm.ac.id/index.php/humanity/article/view/1978
ER  - """,
    """TY  - JOUR
AU  - Izzudin, Muhammad
AU  - Ritohardoyo, Su
AU  - Muta'ali, Lutfi
TI  - The Spatial Agglomeration of the Labor Manufacturing Industry in Central Java Province, 2005-2015
JO  - Jurnal Pendidikan Geografi
VL  - 27
IS  - 1
SP  - 38
EP  - 50
PY  - 2022
DO  - 10.17977/um017v27i12022p38-50
ER  - """,
    """TY  - JOUR
AU  - Arif, Muhammad
AU  - Purnomo, Didit
TI  - Measuring Spatial Cluster for Leading Industries in Surakarta with Exploratory Spatial Data Analysis (ESDA)
JO  - Jurnal Ekonomi Pembangunan: Kajian Masalah Ekonomi dan Pembangunan
VL  - 18
IS  - 1
PY  - 2017
DO  - 10.23917/jep.v18i1.4178
ER  - """,
    """TY  - JOUR
AU  - Harahap, Erni Febrina
TI  - The Spatial Concentration of Manufacturing Industry Workforce: Is There a Change?
JO  - Jurnal Ipteks Terapan
VL  - 15
IS  - 1
SP  - 34
EP  - 47
PY  - 2021
DO  - 10.22216/jit.v15i1.32
ER  - """,
    """TY  - ELEC
AU  - QGIS Development Team
TI  - QGIS Geographic Information System
PY  - 2026
UR  - https://qgis.org/
ER  - """,
    """TY  - ELEC
AU  - LapakGIS.com
TI  - Batas Kabupaten/Kota (BATAS_KABKOTA_AR), edisi Juli 2026
PY  - 2026
UR  - https://lapakgis.com/
ER  - """,
    """TY  - JOUR
AU  - Rif'ah, Annisa Lailatur
AU  - Hidayati Putri, Risqy Noor
TI  - Analisis Aglomerasi Industri di Kabupaten/Kota Jawa Tengah: Identifikasi dan Implikasi Kebijakan
JO  - Independent: Journal of Economics
VL  - 4
IS  - 3
SP  - 80
EP  - 87
PY  - 2024
DO  - 10.26740/independent.v4i3.65908
ER  - """,
    """TY  - JOUR
AU  - Krugman, Paul
TI  - Increasing Returns and Economic Geography
JO  - Journal of Political Economy
VL  - 99
IS  - 3
SP  - 483
EP  - 499
PY  - 1991
DO  - 10.1086/261763
ER  - """,
]
(DOCS / "referensi.ris").write_text("\n".join(RIS), encoding="utf-8")

words = len(ABSTRAK.split())
print(f"Abstrak: {words} kata (target 150-200)")
print(f"Tersimpan: {out_docx}")
print(f"Tersimpan: {DOCS / 'referensi.ris'}")
