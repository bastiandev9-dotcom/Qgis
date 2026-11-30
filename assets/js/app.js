document.documentElement.classList.add('js');

document.addEventListener('alpine:init', () => {
  Alpine.data('reveal', () => ({
    shown: false,
  }));

  Alpine.data('stats', () => ({
    items: [
      { value: '254.758', label: 'Unit Industri', note: 'Total Jawa Tengah, 2025' },
      { value: '3.703.980', label: 'Tenaga Kerja Industri', note: 'Orang, 2025' },
      { value: '33,39%', label: 'Kontribusi PDRB', note: 'Industri pengolahan, 2025' },
      { value: '35', label: 'Kabupaten/Kota', note: 'Terpetakan lengkap' },
    ],
  }));

  Alpine.data('analysis', () => ({
    items: [
      { value: '−0,025', label: 'Korelasi Pearson', note: 'p = 0,89 · tidak signifikan' },
      { value: '0,50–120,01', label: 'Rasio Pekerja per Unit', note: 'median 15,38 · provinsi 14,54' },
      { value: '37,2%', label: 'Pekerja di Koridor Utama', note: 'Semarang–Kudus–Jepara · 10,2% unit industri', tone: 'emerald' },
      { value: '20,2%', label: 'Pekerja di Solo Raya', note: 'dari total pekerja provinsi', tone: 'emerald' },
    ],
  }));

  Alpine.data('latarBelakang', () => ({
    points: [
      'Jawa Tengah menjadi salah satu basis industri manufaktur di Indonesia; sektor ini menyumbang 33,39 persen PDRB pada 2025.',
      'Data industri dan tenaga kerja BPS tersaji dalam tabel 35 kabupaten/kota, sehingga pola antarwilayah sulit dibaca sekilas.',
      'Jumlah industri tidak selalu sejalan dengan tenaga kerja: Purworejo 38.691 unit dengan 49.903 pekerja, Kudus 5.256 unit dengan 373.541 pekerja. SIG dibutuhkan untuk memetakan pola ini.',
    ],
  }));

  Alpine.data('accordion', () => ({
    open: 0,
    items: [
      {
        title: 'Rumusan Masalah',
        points: [
          'Bagaimana sebaran spasial jumlah industri di kabupaten/kota Provinsi Jawa Tengah pada tahun 2025?',
          'Bagaimana sebaran spasial jumlah tenaga kerja industri di kabupaten/kota Provinsi Jawa Tengah pada tahun 2025?',
          'Wilayah mana yang menonjol, dan apakah pola sebaran industri sejalan dengan pola sebaran tenaga kerja?',
        ],
      },
      {
        title: 'Tujuan Penelitian',
        points: [
          'Memetakan sebaran jumlah industri tiap kabupaten/kota di Jawa Tengah tahun 2025.',
          'Memetakan sebaran jumlah tenaga kerja industri tiap kabupaten/kota tahun 2025.',
          'Mengidentifikasi wilayah dengan konsentrasi tinggi serta ketidaksesuaian antara jumlah industri dan tenaga kerja.',
        ],
      },
    ],
  }));

  Alpine.data('mapTabs', () => ({
    active: 'industri',
    loaded: { industri: true, 'tenaga-kerja': false },
    tabs: [
      { id: 'industri', label: 'Peta Sebaran Industri', src: 'map/industri/index.html' },
      { id: 'tenaga-kerja', label: 'Peta Sebaran Tenaga Kerja', src: 'map/tenaga-kerja/index.html' },
    ],
    select(id) {
      this.active = id;
      this.loaded[id] = true;
    },
  }));

  Alpine.data('distribution', () => ({
    industri: {
      title: 'Sebaran Jumlah Industri',
      total: '254.758 unit',
      top: [
        { name: 'Purworejo', value: '38.691', pct: 100 },
        { name: 'Wonosobo', value: '20.738', pct: 53.6 },
        { name: 'Magelang', value: '20.403', pct: 52.7 },
      ],
      bottom: [
        { name: 'Brebes', value: '1.083', pct: 2.8 },
        { name: 'Kota Surakarta', value: '1.487', pct: 3.8 },
        { name: 'Klaten', value: '1.588', pct: 4.1 },
      ],
    },
    tenagaKerja: {
      title: 'Sebaran Tenaga Kerja Industri',
      total: '3.703.980 orang',
      top: [
        { name: 'Kab. Semarang', value: '383.983', pct: 100 },
        { name: 'Kudus', value: '373.541', pct: 97.3 },
        { name: 'Kota Semarang', value: '331.255', pct: 86.3 },
      ],
      bottom: [
        { name: 'Kebumen', value: '1.808', pct: 0.5 },
        { name: 'Blora', value: '6.365', pct: 1.7 },
        { name: 'Kota Magelang', value: '11.034', pct: 2.9 },
      ],
    },
    anomaly: {
      a: { name: 'Purworejo', unit: '38.691', pekerja: '49.903', ratio: '1,3' },
      b: { name: 'Kudus', unit: '5.256', pekerja: '373.541', ratio: '71,1' },
    },
  }));

  Alpine.data('kesimpulan', () => ({
    points: [
      'Sebaran industri dan tenaga kerja tidak merata: industri tertinggi di Purworejo (38.691 unit) dan terendah di Brebes (1.083 unit); tenaga kerja tertinggi di Kab. Semarang (383.983 orang) dan terendah di Kebumen (1.808 orang).',
      'Tenaga kerja terkonsentrasi di koridor Semarang–Kudus–Jepara (37,2 persen pekerja provinsi) dan kawasan Solo Raya (20,2 persen); wilayah barat dan tengah-selatan relatif tertinggal.',
      'Jumlah industri tidak sejalan dengan jumlah tenaga kerja (r = −0,025; p = 0,89): Purworejo memiliki banyak industri tetapi sedikit pekerja, sedangkan Kudus sebaliknya.',
      'Pemetaan berbasis SIG dan publikasi peta interaktif web efektif mengomunikasikan ketidaksesuaian pola yang tidak tampak pada tabel.',
    ],
  }));
});
