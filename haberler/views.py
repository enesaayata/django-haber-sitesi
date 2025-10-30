from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .models import Haber, Kategori, Yorum
from .forms import YorumForm
import yfinance as yf
from datetime import datetime, timedelta

# Create your views here.

def ana_sayfa(request):
    haberler_listesi = Haber.objects.all()
    kategoriler = Kategori.objects.all()
    trend_haberler = Haber.objects.order_by('-olusturma_tarihi')[:5]
    slider_haberleri = Haber.objects.exclude(ana_resim__isnull=True).exclude(ana_resim='').order_by(
        '-olusturma_tarihi')[:5]


    finans_verileri = []
    kapanis_fiyatlari = {}
    onceki_kapanislar = {}

    GRAM_PER_OUNCE = 31.1035

    semboller_listesi = [
        'USDTRY=X',  # Dolar/TL
        'EURTRY=X',  # Euro/TL
        'GC=F',  # Altın Ons/USD
        'SI=F',  # Gümüş Ons/USD
        'BTC-USD',  # Bitcoin/USD
        'XU100.IS'  # Borsa İstanbul
    ]

    bugun = datetime.now().date()
    onceki_gun = bugun - timedelta(days=7)

    for sembol in semboller_listesi:
        try:
            data = yf.download(sembol, start=onceki_gun, end=bugun + timedelta(days=1), auto_adjust=True)
            if data.empty or len(data['Close'].dropna()) < 2:
                raise Exception("Yeterli (en az 2) kapanış verisi yok.")

            kapanislar = data['Close'].dropna().tail(2)
            kapanis_fiyatlari[sembol] = kapanislar.iloc[-1].item()
            onceki_kapanislar[sembol] = kapanislar.iloc[-2].item()

        except Exception as e:
            print(f"Yahoo Finance Hatası (Sembol: {sembol}): {e}")
            kapanis_fiyatlari[sembol] = None
            onceki_kapanislar[sembol] = None


    fiyat_dolar = kapanis_fiyatlari.get('USDTRY=X')
    onceki_dolar = onceki_kapanislar.get('USDTRY=X')
    if fiyat_dolar is not None and onceki_dolar is not None and onceki_dolar != 0:
        degisim = ((fiyat_dolar - onceki_dolar) / onceki_dolar) * 100
        finans_verileri.append({'isim': 'Dolar', 'fiyat': round(fiyat_dolar, 2), 'degisim': round(degisim, 2),
                                'yon': 'up' if degisim > 0 else 'down'})
    else:
        finans_verileri.append({'isim': 'Dolar', 'fiyat': 'Hata', 'degisim': 0, 'yon': 'flat'})

    fiyat_euro = kapanis_fiyatlari.get('EURTRY=X')
    onceki_euro = onceki_kapanislar.get('EURTRY=X')
    if fiyat_euro is not None and onceki_euro is not None and onceki_euro != 0:
        degisim = ((fiyat_euro - onceki_euro) / onceki_euro) * 100
        finans_verileri.append({'isim': 'Euro', 'fiyat': round(fiyat_euro, 2), 'degisim': round(degisim, 2),
                                'yon': 'up' if degisim > 0 else 'down'})
    else:
        finans_verileri.append({'isim': 'Euro', 'fiyat': 'Hata', 'degisim': 0, 'yon': 'flat'})

    fiyat_altin_ons = kapanis_fiyatlari.get('GC=F')
    onceki_altin_ons = onceki_kapanislar.get('GC=F')
    if fiyat_altin_ons is not None and onceki_altin_ons is not None and fiyat_dolar is not None and onceki_dolar is not None:
        fiyat_tl = (fiyat_altin_ons * fiyat_dolar) / GRAM_PER_OUNCE
        onceki_fiyat_tl = (onceki_altin_ons * onceki_dolar) / GRAM_PER_OUNCE
        if onceki_fiyat_tl != 0:
            degisim = ((fiyat_tl - onceki_fiyat_tl) / onceki_fiyat_tl) * 100
            finans_verileri.append({'isim': 'Altın', 'fiyat': round(fiyat_tl, 2), 'degisim': round(degisim, 2),
                                    'yon': 'up' if degisim > 0 else 'down'})
        else:
            finans_verileri.append({'isim': 'Altın', 'fiyat': round(fiyat_tl, 2), 'degisim': 0, 'yon': 'flat'})
    else:
        finans_verileri.append({'isim': 'Altın', 'fiyat': 'Hata', 'degisim': 0, 'yon': 'flat'})

    fiyat_gumus_ons = kapanis_fiyatlari.get('SI=F')
    onceki_gumus_ons = onceki_kapanislar.get('SI=F')
    if fiyat_gumus_ons is not None and onceki_gumus_ons is not None and fiyat_dolar is not None and onceki_dolar is not None:
        fiyat_tl = (fiyat_gumus_ons * fiyat_dolar) / GRAM_PER_OUNCE
        onceki_fiyat_tl = (onceki_gumus_ons * onceki_dolar) / GRAM_PER_OUNCE
        if onceki_fiyat_tl != 0:
            degisim = ((fiyat_tl - onceki_fiyat_tl) / onceki_fiyat_tl) * 100
            finans_verileri.append({'isim': 'Gümüş', 'fiyat': round(fiyat_tl, 2), 'degisim': round(degisim, 2),
                                    'yon': 'up' if degisim > 0 else 'down'})
        else:
            finans_verileri.append({'isim': 'Gümüş', 'fiyat': round(fiyat_tl, 2), 'degisim': 0, 'yon': 'flat'})
    else:
        finans_verileri.append({'isim': 'Gümüş', 'fiyat': 'Hata', 'degisim': 0, 'yon': 'flat'})

    fiyat_btc = kapanis_fiyatlari.get('BTC-USD')
    onceki_btc = onceki_kapanislar.get('BTC-USD')
    if fiyat_btc is not None and onceki_btc is not None and onceki_btc != 0:
        degisim = ((fiyat_btc - onceki_btc) / onceki_btc) * 100
        finans_verileri.append({'isim': 'Bitcoin', 'fiyat': round(fiyat_btc, 2), 'degisim': round(degisim, 2),
                                'yon': 'up' if degisim > 0 else 'down'})
    else:
        finans_verileri.append({'isim': 'Bitcoin', 'fiyat': 'Hata', 'degisim': 0, 'yon': 'flat'})

    fiyat_borsa = kapanis_fiyatlari.get('XU100.IS')
    onceki_borsa = onceki_kapanislar.get('XU100.IS')
    if fiyat_borsa is not None and onceki_borsa is not None and onceki_borsa != 0:
        degisim = ((fiyat_borsa - onceki_borsa) / onceki_borsa) * 100
        finans_verileri.append({'isim': 'Borsa', 'fiyat': round(fiyat_borsa, 0), 'degisim': round(degisim, 2),
                                'yon': 'up' if degisim > 0 else 'down'})
    else:
        finans_verileri.append({'isim': 'Borsa', 'fiyat': 'Hata', 'degisim': 0, 'yon': 'flat'})

    context = {
        'haberler': haberler_listesi,
        'kategoriler': kategoriler,
        'slider_haberleri': slider_haberleri,
        'trend_haberler': trend_haberler,
        'finans_verileri': finans_verileri,
    }

    return render(request, 'haberler/ana_sayfa.html', context)


def haber_detay(request, haber_id):
    haber = get_object_or_404(Haber, pk=haber_id)
    kategoriler = Kategori.objects.all()
    yorumlar = haber.yorumlar.all()

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
        yorum_formu = YorumForm(data=request.POST)
        if yorum_formu.is_valid():
            yeni_yorum = yorum_formu.save(commit=False)
            yeni_yorum.haber = haber
            yeni_yorum.kullanici = request.user
            yeni_yorum.save()
            return redirect('haber_detay', haber_id=haber.id)
    else:
        yorum_formu = YorumForm()

    context = {
        'haber': haber,
        'kategoriler': kategoriler,
        'yorumlar': yorumlar,
        'yorum_formu': yorum_formu,
    }
    return render(request, 'haberler/haber_detay.html', context)


def kategori_sayfasi(request, kategori_id):
    kategori = get_object_or_404(Kategori, id=kategori_id)
    haberler = Haber.objects.filter(kategori=kategori)
    kategoriler = Kategori.objects.all()
    trend_haberler = Haber.objects.order_by('-olusturma_tarihi')[:5]
    context = {
        'kategori': kategori,
        'haberler': haberler,
        'kategoriler': kategoriler,
        'trend_haberler': trend_haberler,
    }
    return render(request, 'haberler/kategori_sayfasi.html', context)


def arama(request):
    query = request.GET.get('q')
    kategoriler = Kategori.objects.all()
    trend_haberler = Haber.objects.order_by('-olusturma_tarihi')[:5]

    if query:
        haberler = Haber.objects.filter(
            Q(baslik__icontains=query) |
            Q(icerik__icontains=query)
        ).distinct()
    else:
        haberler = Haber.objects.none()

    context = {
        'haberler': haberler,
        'kategoriler': kategoriler,
        'query': query,
        'trend_haberler': trend_haberler,
    }
    return render(request, 'haberler/arama_sonuclari.html', context)


def register(request):
    kategoriler = Kategori.objects.all()
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('ana_sayfa')
    else:
        form = UserCreationForm()

    context = {
        'form': form,
        'kategoriler': kategoriler,
    }
    return render(request, 'registration/register.html', context)


def hakkimizda(request):
    kategoriler = Kategori.objects.all()
    context = {
        'kategoriler': kategoriler,
    }
    return render(request, 'haberler/hakkimizda.html', context)


def iletisim(request):
    kategoriler = Kategori.objects.all()
    context = {
        'kategoriler': kategoriler,
    }
    return render(request, 'haberler/iletisim.html', context)