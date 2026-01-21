"""Location Analysis Service - Ev ve İş Yeri Tespiti"""
import pandas as pd
from typing import List, Optional, Tuple
from datetime import datetime
import math


class LocationAnalysisService:
    """Ev ve iş yeri konumlarını tespit eden servis"""
    
    def __init__(self):
        """Initialize LocationAnalysisService"""
        # Ev tespiti için gece saatleri (22:00 - 06:00)
        self.night_hours = (22, 23, 0, 1, 2, 3, 4, 5, 6)
        # İş yeri tespiti için gündüz saatleri (09:00 - 17:00)
        self.work_hours = (9, 10, 11, 12, 13, 14, 15, 16, 17)
        # Konum hassasiyeti (metre cinsinden - yakın konumları birleştirmek için)
        self.location_precision = 50  # 50 metre içindeki konumlar aynı sayılır
    
    def _get_hour_from_timestamp(self, timestamp: int) -> int:
        """Timestamp'ten saat bilgisini çıkar"""
        try:
            dt = datetime.fromtimestamp(timestamp)
            return dt.hour
        except:
            return 12  # Varsayılan
    
    def _round_coordinates(self, lat: float, lon: float, precision_meters: float = 50) -> Tuple[float, float]:
        """
        Koordinatları belirli hassasiyete yuvarla
        Bu sayede yakın konumlar birleştirilir
        """
        # 1 derece yaklaşık 111 km
        # precision_meters / 111000 = hassasiyet derece cinsinden
        precision_deg = precision_meters / 111000
        
        rounded_lat = round(lat / precision_deg) * precision_deg
        rounded_lon = round(lon / precision_deg) * precision_deg
        
        return rounded_lat, rounded_lon
    
    def _calculate_location_frequency(
        self,
        df: pd.DataFrame,
        hour_filter: Optional[Tuple[int, ...]] = None,
        min_visits: int = 3
    ) -> pd.DataFrame:
        """
        Kullanıcıların konumlarını sıklığa göre analiz et
        
        Args:
            df: Kullanıcı verileri DataFrame
            hour_filter: Saat filtresi (örn: gece saatleri)
            min_visits: Minimum ziyaret sayısı
            
        Returns:
            Her kullanıcı için en sık görülen konumlar
        """
        if df.empty:
            return pd.DataFrame()
        
        # Saat filtresi uygula
        if hour_filter:
            df['hour'] = df['timestamp'].apply(self._get_hour_from_timestamp)
            df = df[df['hour'].isin(hour_filter)]
        
        if df.empty:
            return pd.DataFrame()
        
        # Koordinatları yuvarla (yakın konumları birleştir)
        df['rounded_lat'], df['rounded_lon'] = zip(*df.apply(
            lambda row: self._round_coordinates(
                row['latitude'],
                row['longitude'],
                self.location_precision
            ),
            axis=1
        ))
        
        # Her kullanıcı için konum sıklığını hesapla
        location_counts = df.groupby(['maid', 'rounded_lat', 'rounded_lon']).agg({
            'timestamp': 'count',
            'latitude': 'mean',  # Gerçek ortalama koordinat
            'longitude': 'mean',
            'horizontal_accuracy': 'mean'
        }).reset_index()
        
        location_counts.columns = [
            'maid', 'rounded_lat', 'rounded_lon', 'visit_count',
            'avg_latitude', 'avg_longitude', 'avg_accuracy'
        ]
        
        # Minimum ziyaret sayısı filtresi
        location_counts = location_counts[location_counts['visit_count'] >= min_visits]
        
        # Her kullanıcı için en sık görülen konumu bul
        top_locations = location_counts.sort_values(
            'visit_count',
            ascending=False
        ).groupby('maid').first().reset_index()
        
        return top_locations
    
    def detect_home_locations(
        self,
        df: pd.DataFrame,
        min_night_visits: int = 3,
        min_days: int = 2
    ) -> pd.DataFrame:
        """
        Ev konumlarını tespit et (gece saatlerinde en sık görülen konum)
        
        Args:
            df: Kullanıcı verileri DataFrame
            min_night_visits: Minimum gece ziyareti sayısı
            min_days: Minimum farklı gün sayısı
            
        Returns:
            Ev konumları DataFrame (maid, latitude, longitude, visit_count, confidence)
        """
        if df.empty:
            return pd.DataFrame()
        
        # Gece saatlerindeki konumları analiz et
        home_locations = self._calculate_location_frequency(
            df,
            hour_filter=self.night_hours,
            min_visits=min_night_visits
        )
        
        if home_locations.empty:
            return pd.DataFrame()
        
        # Farklı gün sayısını hesapla
        df_night = df[df['timestamp'].apply(self._get_hour_from_timestamp).isin(self.night_hours)]
        df_night['date'] = df_night['timestamp'].apply(lambda ts: datetime.fromtimestamp(ts).date())
        
        # Her kullanıcı için farklı gün sayısı
        unique_days = df_night.groupby('maid')['date'].nunique().reset_index()
        unique_days.columns = ['maid', 'unique_days']
        
        # Ev konumlarına gün sayısını ekle
        home_locations = home_locations.merge(unique_days, on='maid', how='left')
        home_locations['unique_days'] = home_locations['unique_days'].fillna(0)
        
        # Minimum gün filtresi
        home_locations = home_locations[home_locations['unique_days'] >= min_days]
        
        # Confidence skoru hesapla (ziyaret sayısı ve gün sayısına göre)
        home_locations['confidence'] = (
            home_locations['visit_count'] * 0.6 +
            home_locations['unique_days'] * 0.4
        )
        
        # Sütunları düzenle
        home_locations = home_locations[[
            'maid', 'avg_latitude', 'avg_longitude',
            'visit_count', 'unique_days', 'avg_accuracy', 'confidence'
        ]]
        home_locations.columns = [
            'maid', 'latitude', 'longitude',
            'visit_count', 'unique_days', 'accuracy', 'confidence'
        ]
        
        return home_locations
    
    def detect_work_locations(
        self,
        df: pd.DataFrame,
        min_work_visits: int = 5,
        min_days: int = 3
    ) -> pd.DataFrame:
        """
        İş yeri konumlarını tespit et (gündüz saatlerinde en sık görülen konum)
        
        Args:
            df: Kullanıcı verileri DataFrame
            min_work_visits: Minimum iş saati ziyareti sayısı
            min_days: Minimum farklı gün sayısı
            
        Returns:
            İş yeri konumları DataFrame
        """
        if df.empty:
            return pd.DataFrame()
        
        # Gündüz saatlerindeki konumları analiz et
        work_locations = self._calculate_location_frequency(
            df,
            hour_filter=self.work_hours,
            min_visits=min_work_visits
        )
        
        if work_locations.empty:
            return pd.DataFrame()
        
        # Farklı gün sayısını hesapla
        df_work = df[df['timestamp'].apply(self._get_hour_from_timestamp).isin(self.work_hours)]
        df_work['date'] = df_work['timestamp'].apply(lambda ts: datetime.fromtimestamp(ts).date())
        
        unique_days = df_work.groupby('maid')['date'].nunique().reset_index()
        unique_days.columns = ['maid', 'unique_days']
        
        work_locations = work_locations.merge(unique_days, on='maid', how='left')
        work_locations['unique_days'] = work_locations['unique_days'].fillna(0)
        
        # Minimum gün filtresi
        work_locations = work_locations[work_locations['unique_days'] >= min_days]
        
        # Confidence skoru
        work_locations['confidence'] = (
            work_locations['visit_count'] * 0.6 +
            work_locations['unique_days'] * 0.4
        )
        
        # Sütunları düzenle
        work_locations = work_locations[[
            'maid', 'avg_latitude', 'avg_longitude',
            'visit_count', 'unique_days', 'avg_accuracy', 'confidence'
        ]]
        work_locations.columns = [
            'maid', 'latitude', 'longitude',
            'visit_count', 'unique_days', 'accuracy', 'confidence'
        ]
        
        return work_locations
    
    def get_user_locations(
        self,
        df: pd.DataFrame,
        location_type: str = "home",
        min_visits: int = 3,
        min_days: int = 2
    ) -> pd.DataFrame:
        """
        Kullanıcıların ev veya iş yeri konumlarını getir
        
        Args:
            df: Kullanıcı verileri DataFrame
            location_type: "home" veya "work"
            min_visits: Minimum ziyaret sayısı
            min_days: Minimum gün sayısı
            
        Returns:
            Konumlar DataFrame
        """
        if location_type.lower() == "home":
            return self.detect_home_locations(df, min_night_visits=min_visits, min_days=min_days)
        elif location_type.lower() == "work":
            return self.detect_work_locations(df, min_work_visits=min_visits, min_days=min_days)
        else:
            raise ValueError(f"Unknown location type: {location_type}. Use 'home' or 'work'.")


# Global instance
location_analysis_service = LocationAnalysisService()

