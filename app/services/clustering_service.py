"""Clustering Service - K-means clustering"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from sklearn.cluster import KMeans
import math


class ClusteringService:
    """Konum verilerini kümeleyen servis"""
    
    def __init__(self):
        """Initialize ClusteringService"""
        pass
    
    def kmeans_cluster(
        self,
        df: pd.DataFrame,
        n_clusters: int = 5,
        lat_col: str = 'latitude',
        lon_col: str = 'longitude'
    ) -> Tuple[pd.DataFrame, Dict]:
        """
        K-means clustering uygula
        
        Args:
            df: Konum verileri DataFrame
            n_clusters: Küme sayısı
            lat_col: Latitude sütun adı
            lon_col: Longitude sütun adı
            
        Returns:
            Tuple of (DataFrame with cluster labels, cluster centers dict)
        """
        if df.empty or len(df) < n_clusters:
            return df, {}
        
        # Koordinatları hazırla
        coords = df[[lat_col, lon_col]].values
        
        # K-means uygula
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(coords)
        
        # Cluster etiketlerini ekle
        df_result = df.copy()
        df_result['cluster_id'] = cluster_labels
        
        # Cluster merkezlerini hesapla
        cluster_centers = {}
        for i in range(n_clusters):
            cluster_data = df_result[df_result['cluster_id'] == i]
            if not cluster_data.empty:
                cluster_centers[i] = {
                    'latitude': float(cluster_data[lat_col].mean()),
                    'longitude': float(cluster_data[lon_col].mean()),
                    'count': len(cluster_data),
                    'radius_km': self._calculate_cluster_radius(cluster_data, lat_col, lon_col)
                }
        
        return df_result, cluster_centers
    
    def _calculate_cluster_radius(
        self,
        cluster_data: pd.DataFrame,
        lat_col: str,
        lon_col: str
    ) -> float:
        """
        Cluster'ın yarıçapını hesapla (km cinsinden)
        
        Args:
            cluster_data: Cluster verileri
            lat_col: Latitude sütun adı
            lon_col: Longitude sütun adı
            
        Returns:
            Yarıçap (km)
        """
        if len(cluster_data) < 2:
            return 0.0
        
        center_lat = cluster_data[lat_col].mean()
        center_lon = cluster_data[lon_col].mean()
        
        max_distance = 0.0
        for _, row in cluster_data.iterrows():
            distance = self._haversine_distance(
                center_lat, center_lon,
                row[lat_col], row[lon_col]
            )
            max_distance = max(max_distance, distance)
        
        return round(max_distance, 2)
    
    def _haversine_distance(
        self,
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float
    ) -> float:
        """
        İki koordinat arasındaki mesafeyi hesapla (Haversine formülü)
        
        Returns:
            Mesafe (km)
        """
        R = 6371  # Dünya yarıçapı (km)
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = (
            math.sin(dlat / 2) ** 2 +
            math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
            math.sin(dlon / 2) ** 2
        )
        
        c = 2 * math.asin(math.sqrt(a))
        distance = R * c
        
        return distance
    

# Global instance
clustering_service = ClusteringService()

