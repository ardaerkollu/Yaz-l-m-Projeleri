# Labirent Oyunu ve Cozucusu

Bu proje, basit bir metin tabanli labirent oyunudur. Oyuncu `B` noktasindan baslar, `C` cikisina ulasmaya calisir. Labirentler rastgele uretilir ve A* algoritmasi ile cozum yolu bulunabilir.

## Ozellikler

- Basit ve kucuk labirent
- W/A/S/D ile hareket
- C tusu ile cozum yolunu gosterme
- A* algoritmasi ile otomatik cozum

## Calistirma

```bash
python main.py
```

Windows'ta komut `py main.py` olarak da calisabilir.

## Oyun Komutlari

- `W`: yukari
- `A`: sola
- `S`: asagi
- `D`: saga
- `C`: A* cozum yolunu goster/gizle
- `Y`: yeni labirent olustur
- `Q`: cikis

## Ornekler

Sabit boyutla baslatmak:

```bash
python main.py --width 41 --height 21
```

Ayni labirenti tekrar uretmek:

```bash
python main.py --seed 42
```

Oyunu baslatmadan A* cozumunu yazdirmak:

```bash
python main.py --solve-only --seed 42
```

## Semboller

- `X`: duvar
- `B`: baslangic
- `C`: cikis
- `O`: oyuncu
- `*`: A* cozum yolu
