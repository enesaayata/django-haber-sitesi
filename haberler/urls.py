from django.urls import path
from . import views

urlpatterns = [
    path('', views.ana_sayfa, name='ana_sayfa'),
    path('haber/<int:haber_id>/', views.haber_detay, name='haber_detay'),
    path('kategori/<int:kategori_id>/', views.kategori_sayfasi, name='kategori_sayfasi'),
    path('hakkimizda/', views.hakkimizda, name='hakkimizda'),
    path('iletisim/', views.iletisim, name='iletisim'),
    path('arama/', views.arama, name='arama'),
    path('kayit-ol/', views.register, name='register'),
]