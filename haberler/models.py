from django.db import models
from django.contrib.auth.models import User


class Kategori(models.Model):
    isim = models.CharField(max_length=100)

    def __str__(self):
        return self.isim

    class Meta:
        verbose_name_plural = "Kategoriler"


class Haber(models.Model):
    kategori = models.ForeignKey(Kategori, on_delete=models.CASCADE)
    editor = models.ForeignKey(User, on_delete=models.CASCADE)
    baslik = models.CharField(max_length=200)
    icerik = models.TextField()
    ana_resim = models.ImageField(
        upload_to='haber_resimleri/',
        verbose_name="Ana Resim (Kapak Fotoğrafı)",
        blank=True,
        null=True,
    )
    olusturma_tarihi = models.DateTimeField(auto_now_add=True)
    guncelleme_tarihi = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-olusturma_tarihi']
        verbose_name_plural = "Haberler"

    def __str__(self):
        return self.baslik


class HaberResmi(models.Model):
    haber = models.ForeignKey(Haber, on_delete=models.CASCADE, related_name='resimler')
    resim = models.ImageField(upload_to='haber_galerisi/')

    def __str__(self):
        return f"{self.haber.baslik} - Resim"

    class Meta:
        verbose_name_plural = "Haber Resimleri"


class Yorum(models.Model):
    haber = models.ForeignKey(Haber, on_delete=models.CASCADE, related_name='yorumlar')
    kullanici = models.ForeignKey(User, on_delete=models.CASCADE)
    icerik = models.TextField(verbose_name="Yorum")
    olusturma_tarihi = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.kullanici.username} - {self.haber.baslik[:20]}..."

    class Meta:
        ordering = ['-olusturma_tarihi']
        verbose_name_plural = "Yorumlar"
