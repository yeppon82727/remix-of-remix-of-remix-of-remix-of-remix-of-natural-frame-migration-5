"""Run: python3 scripts/test_harga_promo.py  — GGS Cowok Desember Ceria promo: 50% off Hair Styling only. GGS Beauty Desember Ceria promo: 50% off with the owner's exceptions."""
from harga_promo import naik, SLIDES_DASAR, harga_promo, promo_baris, SLIDES, SLIDES_COWOK, DISKON_COWOK, DISKON_PROMO_COWOK, DISKON_BEAUTY, DISKON_PROMO_BEAUTY

def test_single_price_is_halved():
    assert harga_promo('50.000') == '25.000'
    assert harga_promo('25.000') == '12.500'
    assert harga_promo('175.000') == '87.500'

def test_range_halves_both_ends():
    assert harga_promo('650.000 - 1.000.000') == '325.000 - 500.000'
    assert harga_promo('2.000 - 3.000') == '1.000 - 1.500'

def test_start_price_in_k():
    assert harga_promo('Start 100K') == 'Start 50K'
    assert harga_promo('Start 105K') == 'Start 52.500'

def test_price_list_is_complete():
    assert sum(len(rows) for _, secs in SLIDES for _, rows in secs) == 87

def test_beauty_categories_the_owner_wants_apart_have_their_own_slide():
    tabs = {tab: [t for t, _ in secs] for tab, secs in SLIDES}
    assert len(SLIDES) == 10
    assert tabs['Colouring'] == ['Colouring Full Warna · No Bleaching', 'Colouring Full Warna · Bleaching', 'Colouring Highlight']
    assert tabs['Creambath'] == ['Creambath'] and tabs['Massage'] == ['Massage Service']
    assert tabs['Bundling'] == ['Bundling Package'] and tabs['Anak'] == ['Khusus Treatment Anak']
    assert tabs['Face & MeniPedi'] == ['Face Treatment', 'MeniPedi']

def beauty_promo(name):
    for _, secs in SLIDES:
        for title, rows in secs:
            for r in rows:
                if r[0] == name: return r[1], promo_baris(r[0], r[1], DISKON_BEAUTY.get(title, DISKON_PROMO_BEAUTY), title)
    raise KeyError(name)

def test_beauty_bundling_is_not_in_the_promo():
    for _, secs in SLIDES:
        for title, rows in secs:
            if title == 'Bundling Package':
                assert len(rows) == 8 and all(promo_baris(r[0], r[1], DISKON_BEAUTY.get(title, DISKON_PROMO_BEAUTY)) is None for r in rows)

def test_beauty_plain_nails_are_35000():
    assert beauty_promo('Kuku asli polos · cat biasa') == ('50.000', '35.000')
    assert beauty_promo('Kuku asli kaki') == ('50.000', '35.000')

def test_beauty_plain_nail_prices_the_owner_set_on_27_dec():
    assert beauty_promo('Press on nail polos · cat bagus') == ('140.000', '70.000')
    assert beauty_promo('Press on nail polos · cat biasa') == ('95.000', '47.500')
    assert beauty_promo('Kuku asli polos · cat bagus') == ('80.000', '40.000')
    names = [r[0] for r in SLIDES[0][1][0][1]]
    assert 'Press On Nail' not in names and not any('glitter' in n for n in names)

def test_beauty_fake_nail_row_is_removed():
    assert all(r[0] != 'Fake nail' for _, secs in SLIDES for _, rows in secs for r in rows)

def test_beauty_kuku_asli_motif_is_removed():
    assert all(r[0] != 'Kuku asli motif' for _, secs in SLIDES for _, rows in secs for r in rows)

def test_beauty_motif_and_accessories_have_no_discount():
    for n in ('Motif', 'Motif sulit', 'Tambah aksesoris'): assert beauty_promo(n)[1] is None

def test_beauty_promo_is_50_percent_off():
    assert beauty_promo('Kuku asli cat eye') == ('100.000', '50.000')
    assert beauty_promo('Treatment rambut bercabang') == ('105.000', '52.500')
    assert beauty_promo('Masker ketombe') == ('155.000', '77.500')
    assert beauty_promo('Treatment kutu dewasa + catok') == ('205.000', '102.500')

def test_beauty_hair_is_20_percent_off():
    rows = [r for _, secs in SLIDES for t, rs in secs if t == 'Haircuts & Styling' for r in rs]
    assert len(rows) == 15 and all(promo_baris(r[0], r[1], DISKON_BEAUTY['Haircuts & Styling'], 'Haircuts & Styling') == harga_promo(r[1], .2) for r in rows)
    assert beauty_promo('Cuci rambut') == ('30.000', '24.000') and beauty_promo('Cuci curly') == ('60.000', '48.000')
    assert beauty_promo('Potong cuci curly') == ('95.000', '76.000') and beauty_promo('Potong rambut') == ('55.000', '44.000')

def cowok_promo(name):
    for _, secs in SLIDES_COWOK:
        for title, rows in secs:
            for r in rows:
                if r[0] == name: return promo_baris(r[0], r[1], DISKON_COWOK.get(title, DISKON_PROMO_COWOK))
    raise KeyError(name)

def test_cowok_promo_is_hair_styling_only():
    for _, secs in SLIDES_COWOK:
        for title, rows in secs:
            for r in rows: assert (cowok_promo(r[0]) is not None) == (title == 'Hair Styling'), r[0]

def test_cowok_hair_styling_is_50_percent_off():
    assert cowok_promo('Perming') == '125.000'
    assert cowok_promo('Keratin Smoothing') == '150.000'
    assert cowok_promo('Colouring Bleaching') == '175.000'

def test_beauty_children_haircut_is_not_in_the_promo_but_other_children_treatments_are():
    kids = dict((r[0], promo_baris(r[0], r[1], DISKON_BEAUTY.get(t, DISKON_PROMO_BEAUTY), t)) for _, secs in SLIDES for t, rs in secs if t == 'Khusus Treatment Anak' for r in rs)
    assert kids['Potong rambut'] is None and kids['Creambath'] == '42.500'

def test_beauty_children_nail_art_and_lice_match_the_main_list():
    assert beauty_promo('Nail art') == ('50.000', '35.000')
    assert beauty_promo('Treatment kutu (1-5 tahun)') == beauty_promo('Treatment kutu anak (1-5 th) + catok') == ('180.000', '90.000')

def test_cowok_price_list_is_complete():
    assert sum(len(rows) for _, secs in SLIDES_COWOK for _, rows in secs) == 21

def test_beauty_normal_prices_go_up_5000_except_nail_art():
    assert naik('50.000 - 100.000') == '55.000 - 105.000' and naik('Start 100K') == 'Start 105K' and naik('650.000 - 1.000.000') == '655.000 - 1.005.000'
    assert SLIDES[0] == SLIDES_DASAR[0]                                   # the Nail slide is untouched
    assert beauty_promo('Nail art')[0] == '50.000'                        # children's nail art too
    assert beauty_promo('Cuci blow')[0] == '55.000' and beauty_promo('Full body massage 60 menit')[0] == '95.000' and beauty_promo('Ratus')[0] == '55.000'
    assert cowok_promo('Perming') == '125.000'                            # Barber prices do not move

if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok', n)

def test_keratin_smoothing_cowok_cewek_750_at_50_percent_is_375():
    assert harga_promo('750.000', 0.5) == '375.000'
