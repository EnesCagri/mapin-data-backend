# 📚 Mapin Data Dashboard - Kapsamlı Proje Dokümantasyonu

## 📋 İçindekiler

1. [Proje Genel Bakış](#proje-genel-bakış)
2. [Teknoloji Stack'i](#teknoloji-stacki)
3. [Proje Yapısı](#proje-yapısı)
4. [Kütüphaneler ve Kullanım Amaçları](#kütüphaneler-ve-kullanım-amaçları)
5. [Servisler ve Algoritmalar](#servisler-ve-algoritmalar)
6. [Sorgu İşlemleri ve Filtreler](#sorgu-işlemleri-ve-filtreler)
7. [Timestamp İşlemleri](#timestamp-işlemleri)
8. [Coğrafi İşlemler](#coğrafi-işlemler)
9. [API Endpoint'leri](#api-endpointleri)
10. [Veri Akışı](#veri-akışı)
11. [Konfigürasyon](#konfigürasyon)

---

## 🎯 Proje Genel Bakış

**Mapin Data Dashboard**, mobil cihaz konum verilerini analiz eden ve coğrafi sorgular yapan bir FastAPI tabanlı backend sistemidir. Sistem, parquet formatındaki büyük veri setlerinden kullanıcıları sorgulama, ev/iş yeri tespiti, clustering ve coğrafi analiz yapma yeteneklerine sahiptir.

### Ana Özellikler

- ✅ **Polygon Tabanlı Sorgular**: Coğrafi polygon içindeki kullanıcıları bulma
- ✅ **Zaman Aralığı Filtreleme**: Belirli tarih aralıklarındaki verileri sorgulama
- ✅ **Ev/İş Yeri Tespiti**: Kullanıcıların ev ve iş yerlerini otomatik tespit etme
- ✅ **K-means Clustering**: Konumları coğrafi bölgelere göre gruplama
- ✅ **GeoJSON Çıktısı**: Harita görselleştirmesi için standart format
- ✅ **Yüksek Performans**: DuckDB ile hızlı parquet dosya sorguları
- ✅ **Coğrafi Hesaplamalar**: Shapely ve PyProj ile hassas coğrafi işlemler

---

## 🛠️ Teknoloji Stack'i

### Backend Framework
- **FastAPI 0.109.0**: Modern, hızlı Python web framework
  - Async/await desteği
  - Otomatik API dokümantasyonu (Swagger/OpenAPI)
  - Pydantic ile veri validasyonu
  - CORS desteği

### Veri İşleme
- **DuckDB 0.10.0**: Yüksek performanslı analitik veritabanı
  - Parquet dosyalarını doğrudan okuma
  - SQL sorguları ile filtreleme
  - Bellek içi işlem
  - Partition pruning optimizasyonu

- **Pandas 2.1.4**: Veri manipülasyonu ve analiz
  - DataFrame işlemleri
  - Gruplama ve aggregasyon
  - Veri filtreleme

- **PyArrow 14.0.2**: Parquet dosya formatı desteği
  - Parquet okuma/yazma
  - Veri tipi dönüşümleri

### Coğrafi İşlemler
- **Shapely 2.0.2**: Coğrafi geometri işlemleri
  - Polygon oluşturma ve manipülasyon
  - Point-in-polygon kontrolü
  - Geometri dönüşümleri

- **PyProj 3.6.1**: Koordinat sistemi dönüşümleri
  - WGS84 (EPSG:4326) ↔ UTM dönüşümleri
  - Alan hesaplamaları için projeksiyon
  - Hassas coğrafi hesaplamalar

- **Geopy 2.4.1**: Coğrafi hesaplamalar (opsiyonel)
  - Mesafe hesaplamaları
  - Geocoding (adres ↔ koordinat)

### Machine Learning
- **Scikit-learn 1.3.2**: Clustering algoritmaları
  - K-means clustering
  - DBSCAN clustering
  - Veri ölçeklendirme

### Diğer Kütüphaneler
- **Pydantic 2.5.3**: Veri validasyonu ve model tanımlama
- **Python-dotenv 1.0.0**: Ortam değişkenleri yönetimi
- **Uvicorn 0.27.0**: ASGI web sunucusu

---

## 📁 Proje Yapısı

```
mapinbackend/
├── main.py                          # FastAPI uygulama giriş noktası
├── requirements.txt                 # Python bağımlılıkları
├── README.md                        # Genel proje dokümantasyonu
├── PROJE_DOKUMANTASYONU.md         # Bu dosya (kapsamlı dokümantasyon)
├── app/
│   ├── __init__.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py               # API endpoint tanımları
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py              # Pydantic modelleri (request/response)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── data_service.py         # Parquet veri sorgulama servisi
│   │   ├── geo_service.py          # Coğrafi işlemler servisi
│   │   ├── clustering_service.py   # Clustering algoritmaları
│   │   └── location_analysis_service.py  # Ev/iş yeri tespiti
│   └── core/
│       ├── __init__.py
│       └── config.py               # Uygulama konfigürasyonu
├── data/
│   └── final_filtered/             # Parquet veri dosyaları
│       └── year=YYYY/
│           └── month=MM/
│               └── cntry=XXX/
│                   └── *.parquet
└── venv/                            # Python virtual environment
```

---

## 📚 Kütüphaneler ve Kullanım Amaçları

### 1. FastAPI
**Ne İşe Yarar?**
- RESTful API endpoint'leri oluşturma
- Otomatik request/response validasyonu
- Swagger UI ile interaktif API dokümantasyonu
- Async işlem desteği

**Kullanım Yerleri:**
- `main.py`: Ana uygulama ve middleware yapılandırması
- `app/api/routes.py`: Tüm API endpoint'leri

**Örnek:**
```python
@router.post("/query/users-in-polygon")
async def query_users_in_polygon(request: PolygonQueryRequest):
    # Endpoint işlemleri
```

### 2. DuckDB
**Ne İşe Yarar?**
- Parquet dosyalarını doğrudan SQL ile sorgulama
- Yüksek performanslı analitik sorgular
- Partition pruning (sadece ilgili dosyaları okuma)
- Bellek içi işlem

**Kullanım Yerleri:**
- `app/services/data_service.py`: Parquet dosyalarından veri okuma

**Örnek:**
```python
query = f"""
SELECT maid, latitude, longitude, timestamp
FROM read_parquet({file_paths})
WHERE timestamp >= {start} AND timestamp <= {end}
  AND longitude >= {min_lon} AND longitude <= {max_lon}
"""
df = conn.execute(query).fetchdf()
```

**Neden DuckDB?**
- Parquet dosyalarını doğrudan okur (ön işlem gerekmez)
- SQL ile güçlü filtreleme yapabilir
- Büyük veri setlerinde çok hızlıdır
- Partition yapısını otomatik kullanır

### 3. Shapely
**Ne İşe Yarar?**
- Coğrafi geometri işlemleri
- Polygon oluşturma ve manipülasyon
- Point-in-polygon kontrolü (bir noktanın polygon içinde olup olmadığı)
- Geometri birleştirme, kesişim hesaplama

**Kullanım Yerleri:**
- `app/services/geo_service.py`: Coğrafi işlemler

**Örnek:**
```python
from shapely.geometry import Polygon, Point

# GeoJSON'dan polygon oluştur
polygon = Polygon(coordinates)

# Nokta polygon içinde mi?
point = Point(longitude, latitude)
is_inside = polygon.contains(point)
```

**Neden Shapely?**
- Coğrafi işlemler için endüstri standardı
- Çok hassas point-in-polygon kontrolü
- Hızlı ve güvenilir

### 4. PyProj
**Ne İşe Yarar?**
- Koordinat sistemi dönüşümleri
- WGS84 (enlem/boylam) ↔ UTM (metrik) dönüşümü
- Alan hesaplamaları için doğru projeksiyon

**Kullanım Yerleri:**
- `app/services/geo_service.py`: Polygon alan hesaplama

**Örnek:**
```python
from pyproj import Transformer

# WGS84'ten UTM'ye dönüştür
wgs84 = pyproj.CRS('EPSG:4326')
utm = pyproj.CRS('EPSG:32635')  # UTM zone 35N
transformer = Transformer.from_crs(wgs84, utm, always_xy=True)

# Polygon'u dönüştür ve alan hesapla
polygon_utm = transform(transformer.transform, polygon)
area_m2 = polygon_utm.area  # Metrekare cinsinden
```

**Neden PyProj?**
- WGS84 (enlem/boylam) ile doğru alan hesaplanamaz
- UTM projeksiyonu metrik sistemde doğru alan verir
- Farklı koordinat sistemleri arası dönüşüm

**Önemli Not:** GeoPandas kullanılmıyor! Shapely ve PyProj doğrudan kullanılıyor.

### 5. Scikit-learn
**Ne İşe Yarar?**
- K-means clustering: Konumları coğrafi bölgelere göre gruplama
- DBSCAN clustering: Yoğunluk tabanlı gruplama

**Kullanım Yerleri:**
- `app/services/clustering_service.py`: Konum kümeleme

**Örnek:**
```python
from sklearn.cluster import KMeans

# Koordinatları hazırla
coords = df[['latitude', 'longitude']].values

# K-means uygula
kmeans = KMeans(n_clusters=5, random_state=42)
cluster_labels = kmeans.fit_predict(coords)

# Her kullanıcıya cluster ID ekle
df['cluster_id'] = cluster_labels
```

**Neden Scikit-learn?**
- Endüstri standardı ML kütüphanesi
- Hızlı ve optimize edilmiş algoritmalar
- Kolay kullanım

### 6. Pandas
**Ne İşe Yarar?**
- Veri manipülasyonu ve analiz
- Gruplama ve aggregasyon
- Veri filtreleme
- DataFrame işlemleri

**Kullanım Yerleri:**
- Tüm servislerde veri işleme

**Örnek:**
```python
# Gruplama ve sayma
location_counts = df.groupby(['maid', 'rounded_lat', 'rounded_lon']).agg({
    'timestamp': 'count',
    'latitude': 'mean'
}).reset_index()

# Filtreleme
df_filtered = df[df['timestamp'] >= start_time]
```

---

## 🔧 Servisler ve Algoritmalar

### 1. DataService (`app/services/data_service.py`)

**Görevi:** Parquet dosyalarından veri okuma ve filtreleme

**Ana Metodlar:**

#### `query_users_in_timerange()`
Parquet dosyalarından belirli zaman aralığındaki kullanıcıları sorgular.

**İşlem Adımları:**

1. **Partition Belirleme:**
   ```python
   # Timestamp'ten yıl/ay çıkar
   start_date = datetime.fromtimestamp(time_range.start)
   end_date = datetime.fromtimestamp(time_range.end)
   
   # Tüm yıl/ay kombinasyonlarını oluştur
   partitions = []
   current_date = start_date.replace(day=1)
   while current_date <= end_date:
       partitions.append((current_date.year, current_date.month, country))
       # Sonraki aya geç
   ```

2. **Dosya Bulma:**
   ```python
   # Partition yapısına göre dosyaları bul
   # data/final_filtered/year=2024/month=12/cntry=TUR/*.parquet
   parquet_files = list(search_path.rglob("*.parquet"))
   ```

3. **SQL Sorgusu Oluşturma:**
   ```python
   where_clauses = [
       f"timestamp >= {time_range.start}",
       f"timestamp <= {time_range.end}",
       f"longitude >= {min_lon} AND longitude <= {max_lon}",
       f"latitude >= {min_lat} AND latitude <= {max_lat}"
   ]
   
   # Accuracy filtresi
   if filters.min_accuracy:
       where_clauses.append(f"horizontal_accuracy >= {filters.min_accuracy}")
   
   # Carrier filtresi
   if filters.carrier:
       where_clauses.append(f"carrier = '{filters.carrier}'")
   ```

4. **DuckDB ile Sorgu:**
   ```python
   query = f"""
   SELECT maid, latitude, longitude, timestamp, horizontal_accuracy, 
          country, carrier, geohash
   FROM read_parquet({file_paths})
   WHERE {where_clause}
   """
   df = conn.execute(query).fetchdf()
   ```

**Uygulanan Filtreler:**
- ✅ **Timestamp Filtresi**: `timestamp >= start AND timestamp <= end`
- ✅ **Bounding Box**: `longitude >= min_lon AND longitude <= max_lon AND latitude >= min_lat AND latitude <= max_lat`
- ✅ **Accuracy Filtresi**: `horizontal_accuracy >= min_accuracy AND horizontal_accuracy <= max_accuracy`
- ✅ **Carrier Filtresi**: `carrier = 'Turkcell'`
- ✅ **Country Filtresi**: `country = 'TUR'` (partition seviyesinde de uygulanır)

**Optimizasyonlar:**
- Partition pruning: Sadece ilgili yıl/ay/country dosyalarını okur
- Bounding box filtresi: Polygon sorgusu öncesi hızlı ön filtreleme
- DuckDB SQL: Veritabanı seviyesinde filtreleme (çok hızlı)

---

### 2. GeoService (`app/services/geo_service.py`)

**Görevi:** Coğrafi işlemler ve GeoJSON dönüşümleri

**Ana Metodlar:**

#### `create_polygon_from_geojson()`
GeoJSON formatındaki polygon'u Shapely Polygon'a dönüştürür.

```python
def create_polygon_from_geojson(self, geojson: GeoJSONGeometry) -> Polygon:
    coordinates = geojson.coordinates[0]  # Dış halka
    return Polygon(coordinates)  # Shapely Polygon
```

#### `is_point_in_polygon()`
Bir noktanın polygon içinde olup olmadığını kontrol eder.

```python
def is_point_in_polygon(self, latitude: float, longitude: float, polygon: Polygon) -> bool:
    point = Point(longitude, latitude)  # Shapely Point
    return polygon.contains(point)  # True/False
```

#### `filter_points_in_polygon()`
DataFrame'deki tüm noktaları polygon içinde olanlarla filtreler.

```python
def filter_points_in_polygon(self, df: pd.DataFrame, polygon: Polygon, ...):
    # Her satır için point-in-polygon kontrolü
    mask = df.apply(
        lambda row: self.is_point_in_polygon(
            row['latitude'],
            row['longitude'],
            polygon
        ),
        axis=1
    )
    return df[mask]  # Sadece polygon içindeki noktalar
```

**İki Aşamalı Filtreleme:**
1. **Bounding Box (Hızlı)**: DuckDB SQL ile `min_lon <= lon <= max_lon AND min_lat <= lat <= max_lat`
2. **Precise Polygon (Hassas)**: Shapely ile `polygon.contains(point)`

**Neden İki Aşama?**
- Bounding box çok hızlı ama yaklaşık
- Precise polygon yavaş ama %100 doğru
- Önce bounding box ile veri azaltılır, sonra precise kontrol yapılır

#### `calculate_polygon_area_km2()`
Polygon'un alanını km² cinsinden hesaplar.

**Neden PyProj Gerekli?**
- WGS84 (enlem/boylam) ile doğru alan hesaplanamaz
- UTM projeksiyonu metrik sistemde doğru alan verir

**İşlem Adımları:**

1. **Polygon Merkezini Bul:**
   ```python
   centroid = polygon.centroid
   lon_center = centroid.x
   ```

2. **UTM Zone Belirle:**
   ```python
   utm_zone = int((lon_center + 180) / 6) + 1
   # Türkiye için genelde zone 35 veya 36
   ```

3. **Projeksiyon Oluştur:**
   ```python
   wgs84 = pyproj.CRS('EPSG:4326')  # WGS84
   utm_crs = pyproj.CRS(f'EPSG:326{utm_zone:02d}')  # UTM
   transformer = Transformer.from_crs(wgs84, utm_crs, always_xy=True)
   ```

4. **Dönüştür ve Hesapla:**
   ```python
   polygon_utm = transform(transformer.transform, polygon)
   area_m2 = polygon_utm.area  # Metrekare
   area_km2 = area_m2 / 1_000_000  # Kilometrekare
   ```

#### `dataframe_to_geojson()`
DataFrame'i GeoJSON FeatureCollection'a dönüştürür.

```python
def dataframe_to_geojson(self, df: pd.DataFrame, limit: int = 1000):
    features = []
    for _, row in df.head(limit).iterrows():
        geometry = GeoJSONPointGeometry(
            type="Point",
            coordinates=[row['longitude'], row['latitude']]  # [lon, lat]
        )
        properties = GeoJSONFeatureProperties(
            maid=str(row['maid']),
            timestamp=int(row['timestamp']),
            horizontal_accuracy=float(row['horizontal_accuracy']),
            carrier=str(row['carrier']),
            country=str(row['country'])
        )
        feature = GeoJSONFeature(
            type="Feature",
            geometry=geometry,
            properties=properties
        )
        features.append(feature)
    
    return GeoJSONFeatureCollection(
        type="FeatureCollection",
        features=features
    )
```

---

### 3. LocationAnalysisService (`app/services/location_analysis_service.py`)

**Görevi:** Kullanıcıların ev ve iş yerlerini tespit etme

**Algoritma Mantığı:**

### Ev Tespiti Algoritması

**Temel Prensip:** Gece saatlerinde (22:00-06:00) en sık görülen konum = EV

**İşlem Adımları:**

1. **Saat Filtreleme:**
   ```python
   # Gece saatleri: 22, 23, 0, 1, 2, 3, 4, 5, 6
   night_hours = (22, 23, 0, 1, 2, 3, 4, 5, 6)
   
   # Timestamp'ten saat çıkar
   df['hour'] = df['timestamp'].apply(lambda ts: datetime.fromtimestamp(ts).hour)
   df_night = df[df['hour'].isin(night_hours)]
   ```

2. **Koordinat Yuvarlama (Konum Birleştirme):**
   ```python
   # 50 metre içindeki konumlar aynı sayılır
   precision_meters = 50
   precision_deg = precision_meters / 111000  # Derece cinsinden
   
   rounded_lat = round(lat / precision_deg) * precision_deg
   rounded_lon = round(lon / precision_deg) * precision_deg
   ```
   
   **Neden Yuvarlama?**
   - GPS koordinatları her zaman biraz farklıdır
   - Aynı yerdeki iki ölçüm farklı koordinat verebilir
   - Yuvarlama ile yakın konumlar birleştirilir

3. **Konum Sıklığı Hesaplama:**
   ```python
   # Her kullanıcı için konum sıklığını hesapla
   location_counts = df_night.groupby(['maid', 'rounded_lat', 'rounded_lon']).agg({
       'timestamp': 'count',  # Ziyaret sayısı
       'latitude': 'mean',    # Ortalama koordinat
       'longitude': 'mean',
       'horizontal_accuracy': 'mean'
   }).reset_index()
   ```

4. **En Sık Görülen Konumu Bul:**
   ```python
   # Her kullanıcı için en sık görülen konumu bul
   top_locations = location_counts.sort_values(
       'visit_count',
       ascending=False
   ).groupby('maid').first().reset_index()
   ```

5. **Minimum Ziyaret/Gün Filtresi:**
   ```python
   # Minimum 3 gece ziyareti
   home_locations = top_locations[top_locations['visit_count'] >= min_visits]
   
   # Farklı gün sayısını hesapla
   df_night['date'] = df_night['timestamp'].apply(lambda ts: datetime.fromtimestamp(ts).date())
   unique_days = df_night.groupby('maid')['date'].nunique()
   
   # Minimum 2 farklı gün
   home_locations = home_locations[home_locations['unique_days'] >= min_days]
   ```

6. **Confidence Skoru:**
   ```python
   # Ziyaret sayısı ve gün sayısına göre güven skoru
   confidence = (visit_count * 0.6) + (unique_days * 0.4)
   ```

**Ev Tespiti Parametreleri:**
- `min_night_visits`: Minimum gece ziyareti (varsayılan: 3)
- `min_days`: Minimum farklı gün sayısı (varsayılan: 2)
- `night_hours`: Gece saatleri (22:00-06:00)
- `location_precision`: Konum hassasiyeti (50 metre)

### İş Yeri Tespiti Algoritması

**Temel Prensip:** Gündüz saatlerinde (09:00-17:00) en sık görülen konum = İŞ YERİ

**İşlem Adımları:**
Ev tespiti ile aynı, sadece:
- `work_hours = (9, 10, 11, 12, 13, 14, 15, 16, 17)` kullanılır
- `min_work_visits`: Minimum iş saati ziyareti (varsayılan: 5)
- `min_days`: Minimum farklı gün sayısı (varsayılan: 3)

**Neden Daha Yüksek Eşikler?**
- İş yerleri daha tutarlı ziyaret edilir
- Daha fazla veri güvenilirlik sağlar

**Önemli Not:**
- Polygon içinde görünen kullanıcıların **TÜM** hareketleri alınır
- Ev/iş yeri polygon dışında da olabilir
- Örnek: Taksim'de görülen birinin evi Kadıköy'de olabilir

---

### 4. ClusteringService (`app/services/clustering_service.py`)

**Görevi:** Konumları coğrafi bölgelere göre gruplama

**Algoritmalar:**

#### K-means Clustering

**Ne İşe Yarar?**
- Konumları belirli sayıda kümeye ayırır
- Her küme bir bölgeyi temsil eder
- Örnek: "500 kişi Kadıköy'de, 300 kişi Beşiktaş'ta yaşıyor"

**İşlem Adımları:**

1. **Koordinatları Hazırla:**
   ```python
   coords = df[['latitude', 'longitude']].values
   ```

2. **K-means Uygula:**
   ```python
   kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
   cluster_labels = kmeans.fit_predict(coords)
   ```

3. **Cluster ID'leri Ekle:**
   ```python
   df['cluster_id'] = cluster_labels
   ```

4. **Cluster Merkezlerini Hesapla:**
   ```python
   for i in range(n_clusters):
       cluster_data = df[df['cluster_id'] == i]
       cluster_centers[i] = {
           'latitude': cluster_data['latitude'].mean(),
           'longitude': cluster_data['longitude'].mean(),
           'count': len(cluster_data),
           'radius_km': calculate_radius(cluster_data)
       }
   ```

5. **Cluster Yarıçapını Hesapla:**
   ```python
   # Haversine formülü ile en uzak noktayı bul
   max_distance = 0.0
   for point in cluster_data:
       distance = haversine(center, point)
       max_distance = max(max_distance, distance)
   ```

**Haversine Mesafe Formülü:**
```python
def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Dünya yarıçapı (km)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat/2)**2 + 
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
         math.sin(dlon/2)**2)
    c = 2 * math.asin(math.sqrt(a))
    return R * c
```

**Otomatik Küme Sayısı:**
```python
if n_clusters is None:
    # sqrt(n_users / 2) formülü
    n_clusters = max(3, min(10, int(math.sqrt(len(df) / 2))))
```

#### DBSCAN Clustering (Alternatif)

**Ne İşe Yarar?**
- Yoğunluk tabanlı gruplama
- Küme sayısını otomatik belirler
- Gürültü noktaları tespit eder

**Parametreler:**
- `eps_km`: Komşuluk yarıçapı (km)
- `min_samples`: Minimum nokta sayısı

**Kullanım:**
```python
dbscan = DBSCAN(eps=eps_deg, min_samples=min_samples, metric='haversine')
cluster_labels = dbscan.fit_predict(coords_rad)
```

---

## 🔍 Sorgu İşlemleri ve Filtreler

### Polygon Sorgusu İş Akışı

**Endpoint:** `POST /api/v1/query/users-in-polygon`

**İşlem Adımları:**

1. **GeoJSON Polygon → Shapely Polygon:**
   ```python
   polygon = geo_service.create_polygon_from_geojson(request.polygon)
   ```

2. **Bounding Box Hesapla:**
   ```python
   min_lon, min_lat, max_lon, max_lat = geo_service.get_polygon_bounds(polygon)
   ```

3. **DuckDB ile İlk Filtreleme:**
   ```python
   df, data_sources = data_service.query_users_in_timerange(
       time_range=request.time_range,
       filters=request.filters,
       min_lon=min_lon, max_lon=max_lon,
       min_lat=min_lat, max_lat=max_lat
   )
   ```
   
   **Uygulanan Filtreler:**
   - ✅ Timestamp: `timestamp >= start AND timestamp <= end`
   - ✅ Bounding Box: `longitude BETWEEN min_lon AND max_lon AND latitude BETWEEN min_lat AND max_lat`
   - ✅ Accuracy: `horizontal_accuracy >= min_accuracy AND horizontal_accuracy <= max_accuracy`
   - ✅ Carrier: `carrier = 'Turkcell'`
   - ✅ Country: `country = 'TUR'`

4. **Precise Polygon Filtreleme:**
   ```python
   df_filtered = geo_service.filter_points_in_polygon(
       df=df,
       polygon=polygon,
       lat_col='latitude',
       lon_col='longitude'
   )
   ```
   
   **Neden İki Aşama?**
   - Bounding box çok hızlı ama yaklaşık
   - Precise polygon yavaş ama %100 doğru
   - Önce bounding box ile veri azaltılır (örn: 1M → 100K)
   - Sonra precise kontrol yapılır (100K → 50K)

5. **Unique Kullanıcıları Çıkar:**
   ```python
   unique_user_ids = data_service.get_unique_users(df_filtered)
   # df['maid'].unique().tolist()
   ```

6. **Limit Uygula:**
   ```python
   if request.limit and len(unique_user_ids) > request.limit:
       unique_user_ids = unique_user_ids[:request.limit]
   ```

7. **GeoJSON Oluştur (Opsiyonel):**
   ```python
   if request.include_geojson:
       geojson_data = geo_service.dataframe_to_geojson(
           df=df_filtered,
           limit=request.geojson_limit  # Varsayılan: 1000
       )
   ```

8. **Metadata Hesapla (Opsiyonel):**
   ```python
   if request.include_metadata:
       polygon_area = geo_service.calculate_polygon_area_km2(polygon)
       metadata = QueryMetadata(
           total_records=len(df_filtered),
           unique_users=len(unique_user_ids),
           query_execution_time_ms=execution_time,
           polygon_area_km2=polygon_area,
           data_sources=data_sources
       )
   ```

### Uygulanan Filtreler

#### 1. Timestamp Filtresi
```python
# Unix timestamp (saniye cinsinden)
timestamp >= start AND timestamp <= end
```

**Örnek:**
- `start: 1701388800` → 2024-12-01 00:00:00
- `end: 1704067199` → 2024-12-31 23:59:59

#### 2. Bounding Box Filtresi
```python
longitude >= min_lon AND longitude <= max_lon AND
latitude >= min_lat AND latitude <= max_lat
```

**Neden Kullanılır?**
- Polygon sorgusu öncesi hızlı ön filtreleme
- DuckDB SQL seviyesinde çok hızlı

#### 3. Accuracy Filtresi
```python
horizontal_accuracy >= min_accuracy AND horizontal_accuracy <= max_accuracy
```

**Örnek:**
- `min_accuracy: 50.0` → En az 50 metre hassasiyet
- `max_accuracy: 500.0` → En fazla 500 metre hassasiyet

**Neden Önemli?**
- Düşük accuracy = kötü GPS sinyali = yanlış konum
- Yüksek accuracy = iyi GPS sinyali = doğru konum

#### 4. Carrier Filtresi
```python
carrier = 'Turkcell'
```

**Desteklenen Değerler:**
- `'Turkcell'`
- `'Vodafone'`
- `'Türk Telekom'`

#### 5. Country Filtresi
```python
country = 'TUR'
```

**Partition Seviyesinde:**
- `data/final_filtered/year=2024/month=12/cntry=TUR/`
- Sadece ilgili ülke dosyaları okunur

---

## ⏰ Timestamp İşlemleri

### Timestamp Formatı

**Format:** Unix timestamp (saniye cinsinden, integer)

**Örnek:**
- `1701388800` → 2024-12-01 00:00:00 UTC
- `1704067199` → 2024-12-31 23:59:59 UTC

### Timestamp Dönüşümleri

#### Python'da Timestamp → DateTime
```python
from datetime import datetime

timestamp = 1701388800
dt = datetime.fromtimestamp(timestamp)
# 2024-12-01 00:00:00
```

#### DateTime → Timestamp
```python
from datetime import datetime

dt = datetime(2024, 12, 1, 0, 0, 0)
timestamp = int(dt.timestamp())
# 1701388800
```

#### Timestamp'ten Yıl/Ay Çıkarma
```python
start_date = datetime.fromtimestamp(time_range.start)
year = start_date.year  # 2024
month = start_date.month  # 12
```

### Partition Belirleme

**Veri Yapısı:**
```
data/final_filtered/
  year=2024/
    month=12/
      cntry=TUR/
        *.parquet
```

**Algoritma:**
```python
def _determine_partitions_from_timestamp(time_range, country):
    start_date = datetime.fromtimestamp(time_range.start)
    end_date = datetime.fromtimestamp(time_range.end)
    
    partitions = []
    current_date = start_date.replace(day=1)  # Ayın ilk günü
    
    while current_date <= end_date:
        partitions.append((
            current_date.year,
            current_date.month,
            country
        ))
        
        # Sonraki aya geç
        if current_date.month == 12:
            current_date = current_date.replace(year=current_date.year + 1, month=1)
        else:
            current_date = current_date.replace(month=current_date.month + 1)
    
    return partitions
```

**Örnek:**
- `start: 1701388800` (2024-12-01)
- `end: 1704067199` (2024-12-31)
- **Partitions:** `[(2024, 12, 'TUR')]`

**Çok Aylı Örnek:**
- `start: 1701388800` (2024-12-01)
- `end: 1706745599` (2025-02-28)
- **Partitions:** `[(2024, 12, 'TUR'), (2025, 1, 'TUR'), (2025, 2, 'TUR')]`

### Saat Bilgisi Çıkarma

**Ev/İş Yeri Tespiti İçin:**
```python
def _get_hour_from_timestamp(self, timestamp: int) -> int:
    dt = datetime.fromtimestamp(timestamp)
    return dt.hour  # 0-23
```

**Gece Saatleri:**
```python
night_hours = (22, 23, 0, 1, 2, 3, 4, 5, 6)
df_night = df[df['timestamp'].apply(lambda ts: datetime.fromtimestamp(ts).hour).isin(night_hours)]
```

**Gündüz Saatleri:**
```python
work_hours = (9, 10, 11, 12, 13, 14, 15, 16, 17)
df_work = df[df['timestamp'].apply(lambda ts: datetime.fromtimestamp(ts).hour).isin(work_hours)]
```

### Tarih Bilgisi Çıkarma

**Farklı Gün Sayısı İçin:**
```python
df['date'] = df['timestamp'].apply(lambda ts: datetime.fromtimestamp(ts).date())
unique_days = df.groupby('maid')['date'].nunique()
```

**Örnek:**
- `timestamp: 1701388800` → `date: 2024-12-01`
- `timestamp: 1701475200` → `date: 2024-12-02`
- `unique_days: 2`

---

## 🌍 Coğrafi İşlemler

### Koordinat Sistemleri

#### WGS84 (EPSG:4326)
- **Format:** Enlem/Boylam (latitude/longitude)
- **Birim:** Derece
- **Kullanım:** GPS koordinatları, harita görselleştirme
- **Örnek:** `(41.0082, 28.9784)` → İstanbul

#### UTM (Universal Transverse Mercator)
- **Format:** Metrik koordinatlar (x, y)
- **Birim:** Metre
- **Kullanım:** Alan hesaplamaları
- **Örnek:** Türkiye için UTM Zone 35N (EPSG:32635)

### Koordinat Dönüşümleri

#### WGS84 → UTM (Alan Hesaplama İçin)
```python
from pyproj import Transformer
from shapely.ops import transform

# Polygon merkezini bul
centroid = polygon.centroid
lon_center = centroid.x

# UTM zone belirle
utm_zone = int((lon_center + 180) / 6) + 1

# Projeksiyon oluştur
wgs84 = pyproj.CRS('EPSG:4326')
utm_crs = pyproj.CRS(f'EPSG:326{utm_zone:02d}')  # Kuzey yarıküre
if centroid.y < 0:
    utm_crs = pyproj.CRS(f'EPSG:327{utm_zone:02d}')  # Güney yarıküre

# Transformer oluştur
transformer = Transformer.from_crs(wgs84, utm_crs, always_xy=True)

# Polygon'u dönüştür
polygon_utm = transform(transformer.transform, polygon)

# Alan hesapla (metrekare)
area_m2 = polygon_utm.area
area_km2 = area_m2 / 1_000_000
```

**Neden UTM?**
- WGS84 ile alan hesaplanamaz (derece birimi)
- UTM metrik sistemde doğru alan verir

### Point-in-Polygon Kontrolü

#### Bounding Box (Hızlı, Yaklaşık)
```python
min_lon, min_lat, max_lon, max_lat = polygon.bounds

# SQL seviyesinde filtreleme
WHERE longitude >= min_lon AND longitude <= max_lon
  AND latitude >= min_lat AND latitude <= max_lat
```

#### Precise Polygon (Yavaş, %100 Doğru)
```python
from shapely.geometry import Point

point = Point(longitude, latitude)
is_inside = polygon.contains(point)
```

**İki Aşamalı Yaklaşım:**
1. Bounding box ile veri azalt (1M → 100K)
2. Precise polygon ile doğru filtreleme (100K → 50K)

### Mesafe Hesaplamaları

#### Haversine Formülü
```python
import math

def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Dünya yarıçapı (km)
    
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    
    c = 2 * math.asin(math.sqrt(a))
    distance = R * c
    
    return distance  # km
```

**Kullanım:**
- Cluster yarıçapı hesaplama
- İki konum arası mesafe

### Koordinat Yuvarlama

**Amaç:** Yakın konumları birleştirmek

```python
def _round_coordinates(lat, lon, precision_meters=50):
    # 1 derece ≈ 111 km
    precision_deg = precision_meters / 111000
    
    rounded_lat = round(lat / precision_deg) * precision_deg
    rounded_lon = round(lon / precision_deg) * precision_deg
    
    return rounded_lat, rounded_lon
```

**Örnek:**
- `(41.0082, 28.9784)` → `(41.0082, 28.9784)` (50m hassasiyet)
- `(41.0083, 28.9785)` → `(41.0082, 28.9784)` (aynı yuvarlanmış değer)

**Neden?**
- GPS koordinatları her zaman biraz farklıdır
- Aynı yerdeki iki ölçüm farklı koordinat verebilir
- Yuvarlama ile yakın konumlar birleştirilir

---

## 🚀 API Endpoint'leri

### 1. Health Check
```
GET /api/v1/health
```

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

### 2. Polygon Sorgusu
```
POST /api/v1/query/users-in-polygon
```

**Request:**
```json
{
  "polygon": {
    "type": "Polygon",
    "coordinates": [[[lon, lat], [lon, lat], ...]]
  },
  "time_range": {
    "start": 1701388800,
    "end": 1704067199
  },
  "filters": {
    "country": "TUR",
    "min_accuracy": 50.0,
    "max_accuracy": 500.0,
    "carrier": "Turkcell"
  },
  "include_metadata": true,
  "include_geojson": true,
  "limit": 10000,
  "geojson_limit": 1000
}
```

**Response:**
```json
{
  "unique_users": 1523,
  "user_ids": ["maid1", "maid2", ...],
  "metadata": {
    "total_records": 45231,
    "unique_users": 1523,
    "query_execution_time_ms": 234.56,
    "polygon_area_km2": 12.5432,
    "data_sources": ["data/.../part-00001.parquet"]
  },
  "geojson": {
    "type": "FeatureCollection",
    "features": [...]
  }
}
```

### 3. Konum Analizi (Ev/İş Yeri)
```
POST /api/v1/analyze/locations
```

**Request:**
```json
{
  "polygon": {...},
  "time_range": {...},
  "location_types": ["home", "work"],
  "filters": {...},
  "min_visits": 3,
  "min_days": 2,
  "include_clustering": true,
  "n_clusters": 5,
  "include_geojson": true
}
```

**Response:**
```json
{
  "requested_types": ["home", "work"],
  "results": [
    {
      "location_type": "home",
      "total_locations": 1523,
      "locations": [...],
      "geojson": {...},
      "metadata": {
        "total_users": 2000,
        "users_with_location": 1523,
        "detection_rate": 76.15,
        "average_confidence": 7.8,
        "clusters": [...]
      }
    },
    {
      "location_type": "work",
      "total_locations": 980,
      "locations": [...],
      "geojson": {...},
      "metadata": {...}
    }
  ],
  "summary": {
    "total_users": 2000,
    "total_locations": 2503,
    "query_execution_time_ms": 1234.56
  }
}
```

### 4. İstatistikler
```
GET /api/v1/stats
```

**Response:**
```json
{
  "total_parquet_files": 117,
  "partitions": [
    {
      "year": "2024",
      "month": "12",
      "country": "TUR"
    }
  ]
}
```

---

## 🔄 Veri Akışı

### Polygon Sorgusu Akışı

```
1. Frontend → API Request
   ↓
2. GeoJSON Polygon → Shapely Polygon
   ↓
3. Bounding Box Hesapla
   ↓
4. Timestamp → Partition Belirle (year/month/country)
   ↓
5. DuckDB SQL Sorgusu
   - Partition dosyalarını oku
   - Timestamp filtresi
   - Bounding box filtresi
   - Accuracy filtresi
   - Carrier filtresi
   ↓
6. DataFrame (Bounding box içindeki noktalar)
   ↓
7. Precise Polygon Filtreleme (Shapely)
   ↓
8. Unique Kullanıcıları Çıkar
   ↓
9. GeoJSON Oluştur (Opsiyonel)
   ↓
10. Metadata Hesapla (Opsiyonel)
    ↓
11. Response → Frontend
```

### Ev/İş Yeri Tespiti Akışı

```
1. Frontend → API Request (polygon, location_types)
   ↓
2. Polygon içindeki kullanıcıları bul
   ↓
3. Bu kullanıcıların TÜM hareketlerini al (polygon dışı dahil!)
   ↓
4. Her location_type için:
   a. Saat filtresi uygula (gece/gündüz)
   b. Koordinat yuvarla (yakın konumları birleştir)
   c. Konum sıklığını hesapla
   d. En sık görülen konumu bul
   e. Minimum ziyaret/gün filtresi
   f. Confidence skoru hesapla
   ↓
5. Clustering Uygula (Opsiyonel)
   - K-means ile grupla
   - Cluster merkezlerini hesapla
   - Cluster yarıçaplarını hesapla
   ↓
6. GeoJSON Oluştur
   ↓
7. Metadata Hesapla
   ↓
8. Response → Frontend
```

---

## ⚙️ Konfigürasyon

### Settings (`app/core/config.py`)

```python
class Settings(BaseSettings):
    # Uygulama Bilgileri
    APP_NAME: str = "Mobile Data Segmentation API"
    APP_VERSION: str = "1.0.0"
    
    # API Ayarları
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8001
    API_RELOAD: bool = True
    API_V1_PREFIX: str = "/api/v1"
    
    # Veri Yolu
    DATA_PATH: str = "./data/final_filtered"
    
    # CORS Ayarları
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:8001"
    ]
    
    # Sorgu Ayarları
    MAX_USERS_RETURN: int = 100000
    DEFAULT_ACCURACY_THRESHOLD: float = 1000.0
```

### Ortam Değişkenleri (`.env`)

```env
DATA_PATH=./data/final_filtered
API_HOST=0.0.0.0
API_PORT=8001
API_RELOAD=True
```

### Veri Yapısı

```
data/final_filtered/
  year=2024/
    month=12/
      cntry=TUR/
        part-00000.parquet
        part-00001.parquet
        ...
```

**Parquet Dosya Kolonları:**
- `maid`: Mobile Advertising ID (string)
- `latitude`: Enlem (float)
- `longitude`: Boylam (float)
- `timestamp`: Unix timestamp (int32)
- `horizontal_accuracy`: Konum hassasiyeti (float32, metre)
- `country`: Ülke kodu (string, örn: "TUR")
- `carrier`: Operatör (string, örn: "Turkcell")
- `geohash`: Geohash değeri (string)
- `state_hasc`, `city_hasc`: İdari bölümler
- `ipv4`, `ipv6`: IP adresleri
- `user_agent`: Tarayıcı bilgisi
- `id_type`, `postcode`: Ek metadata

---

## 📊 Özet Tablolar

### Kütüphane Kullanım Özeti

| Kütüphane | Versiyon | Kullanım Amacı | Kullanıldığı Yer |
|-----------|----------|----------------|------------------|
| FastAPI | 0.109.0 | Web framework | `main.py`, `routes.py` |
| DuckDB | 0.10.0 | Parquet sorgulama | `data_service.py` |
| Shapely | 2.0.2 | Coğrafi işlemler | `geo_service.py` |
| PyProj | 3.6.1 | Koordinat dönüşümü | `geo_service.py` |
| Pandas | 2.1.4 | Veri manipülasyonu | Tüm servisler |
| Scikit-learn | 1.3.2 | Clustering | `clustering_service.py` |
| PyArrow | 14.0.2 | Parquet formatı | `data_service.py` |
| Pydantic | 2.5.3 | Veri validasyonu | `schemas.py` |

### Filtre Özeti

| Filtre | SQL Seviyesi | Python Seviyesi | Açıklama |
|--------|--------------|-----------------|----------|
| Timestamp | ✅ | ❌ | `timestamp >= start AND timestamp <= end` |
| Bounding Box | ✅ | ❌ | `longitude BETWEEN min_lon AND max_lon` |
| Accuracy | ✅ | ❌ | `horizontal_accuracy BETWEEN min AND max` |
| Carrier | ✅ | ❌ | `carrier = 'Turkcell'` |
| Country | ✅ (Partition) | ❌ | `country = 'TUR'` |
| Precise Polygon | ❌ | ✅ | `polygon.contains(point)` |

### Algoritma Özeti

| Algoritma | Kütüphane | Kullanım | Parametreler |
|-----------|-----------|----------|--------------|
| Ev Tespiti | Custom | `location_analysis_service.py` | `min_visits=3`, `min_days=2`, `night_hours=(22-6)` |
| İş Yeri Tespiti | Custom | `location_analysis_service.py` | `min_visits=5`, `min_days=3`, `work_hours=(9-17)` |
| K-means | Scikit-learn | `clustering_service.py` | `n_clusters=5` |
| DBSCAN | Scikit-learn | `clustering_service.py` | `eps_km=0.5`, `min_samples=5` |
| Point-in-Polygon | Shapely | `geo_service.py` | - |
| Alan Hesaplama | PyProj + Shapely | `geo_service.py` | UTM zone otomatik |

---

## 🎯 Sonuç

Bu dokümantasyon, Mapin Data Dashboard projesinin tüm teknik detaylarını içermektedir. Proje, modern Python teknolojileri kullanarak büyük ölçekli mobil konum verilerini analiz etme ve coğrafi sorgular yapma yeteneğine sahiptir.

**Ana Özellikler:**
- ✅ Yüksek performanslı parquet sorgulama (DuckDB)
- ✅ Hassas coğrafi işlemler (Shapely + PyProj)
- ✅ Akıllı ev/iş yeri tespiti algoritmaları
- ✅ Coğrafi clustering (K-means)
- ✅ Standart GeoJSON çıktısı

**Kullanım Senaryoları:**
- Polygon içindeki kullanıcıları bulma
- Kullanıcıların ev/iş yerlerini tespit etme
- Coğrafi bölgelere göre gruplama
- Harita görselleştirmesi

---

**Son Güncelleme:** 2024-12
**Versiyon:** 1.0.0

