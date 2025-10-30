from django.contrib import admin
from django import forms
from ckeditor.widgets import CKEditorWidget
from .models import Kategori, Haber, HaberResmi, Yorum


class HaberResmiInline(admin.TabularInline):
    model = HaberResmi
    extra = 1

@admin.register(Kategori)
class KategoriAdmin(admin.ModelAdmin):
    list_display = ('isim',)

class HaberAdminForm(forms.ModelForm):
    icerik = forms.CharField(widget=CKEditorWidget(), label="İçerik")

    class Meta:
        model = Haber
        fields = '__all__'

@admin.register(Haber)
class HaberAdmin(admin.ModelAdmin):
    form = HaberAdminForm
    list_display = ('baslik', 'kategori', 'editor', 'olusturma_tarihi')
    list_filter = ('kategori', 'editor')
    search_fields = ('baslik', 'icerik')
    inlines = [HaberResmiInline]

@admin.register(Yorum)
class YorumAdmin(admin.ModelAdmin):
    list_display = ('kullanici', 'haber', 'olusturma_tarihi', 'icerik_kisaltilmis')
    list_filter = ('olusturma_tarihi', 'kullanici', 'haber__kategori')
    search_fields = ('kullanici__username', 'icerik', 'haber__baslik')

    def icerik_kisaltilmis(self, obj):
        return obj.icerik[:50] + '...' if len(obj.icerik) > 50 else obj.icerik
    icerik_kisaltilmis.short_description = 'Yorum (Kısa)'