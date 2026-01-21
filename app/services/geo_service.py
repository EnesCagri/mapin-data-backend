"""Geospatial operations service using Shapely"""
from typing import List, Tuple
from shapely.geometry import Polygon, Point
from shapely.ops import transform
import pandas as pd
import pyproj

from app.models.schemas import (
    GeoJSONGeometry,
    GeoJSONFeatureCollection,
    GeoJSONFeature,
    GeoJSONPointGeometry,
    GeoJSONFeatureProperties
)


class GeoService:
    """Service for handling geospatial operations"""
    
    def __init__(self):
        """Initialize GeoService"""
        pass
    
    def create_polygon_from_geojson(self, geojson: GeoJSONGeometry) -> Polygon:
        """
        Create a Shapely Polygon from GeoJSON geometry
        
        Args:
            geojson: GeoJSON geometry object
            
        Returns:
            Shapely Polygon object
        """
        # GeoJSON uses [longitude, latitude] format
        # Shapely also uses (lon, lat) or (x, y) format
        coordinates = geojson.coordinates[0]  # Get outer ring
        return Polygon(coordinates)
    
    def is_point_in_polygon(self, latitude: float, longitude: float, polygon: Polygon) -> bool:
        """
        Check if a point is inside a polygon
        
        Args:
            latitude: Point latitude
            longitude: Point longitude
            polygon: Shapely Polygon object
            
        Returns:
            True if point is inside polygon, False otherwise
        """
        point = Point(longitude, latitude)
        return polygon.contains(point)
    
    def filter_points_in_polygon(
        self,
        df: pd.DataFrame,
        polygon: Polygon,
        lat_col: str = 'latitude',
        lon_col: str = 'longitude'
    ) -> pd.DataFrame:
        """
        Filter a DataFrame to only include points within a polygon
        
        Args:
            df: DataFrame with latitude and longitude columns
            polygon: Shapely Polygon object
            lat_col: Name of latitude column
            lon_col: Name of longitude column
            
        Returns:
            Filtered DataFrame with only points inside polygon
        """
        if df.empty:
            return df
        
        # Create a boolean mask for points inside polygon
        # Vectorized approach using apply
        mask = df.apply(
            lambda row: self.is_point_in_polygon(
                row[lat_col],
                row[lon_col],
                polygon
            ),
            axis=1
        )
        
        return df[mask]
    
    def calculate_polygon_area_km2(self, polygon: Polygon) -> float:
        """
        Calculate the area of a polygon in square kilometers
        Uses an equal-area projection (Mollweide) for accurate area calculation
        
        Args:
            polygon: Shapely Polygon object in WGS84 coordinates
            
        Returns:
            Area in square kilometers
        """
        # Define coordinate systems
        wgs84 = pyproj.CRS('EPSG:4326')  # WGS84 (latitude/longitude)
        
        # Get the centroid of the polygon to choose appropriate UTM zone
        centroid = polygon.centroid
        lon_center = centroid.x
        
        # Determine UTM zone (simplified for global coverage)
        utm_zone = int((lon_center + 180) / 6) + 1
        utm_crs = pyproj.CRS(f'EPSG:326{utm_zone:02d}')  # Northern hemisphere
        
        # If centroid is in southern hemisphere, use southern UTM
        if centroid.y < 0:
            utm_crs = pyproj.CRS(f'EPSG:327{utm_zone:02d}')
        
        # Create transformer
        project = pyproj.Transformer.from_crs(wgs84, utm_crs, always_xy=True).transform
        
        # Transform polygon to equal-area projection
        polygon_projected = transform(project, polygon)
        
        # Calculate area in square meters and convert to square kilometers
        area_m2 = polygon_projected.area
        area_km2 = area_m2 / 1_000_000
        
        return area_km2
    
    def get_polygon_bounds(self, polygon: Polygon) -> Tuple[float, float, float, float]:
        """
        Get the bounding box of a polygon
        
        Args:
            polygon: Shapely Polygon object
            
        Returns:
            Tuple of (min_lon, min_lat, max_lon, max_lat)
        """
        bounds = polygon.bounds  # Returns (minx, miny, maxx, maxy)
        return bounds  # (min_lon, min_lat, max_lon, max_lat)
    
    def dataframe_to_geojson(
        self,
        df: pd.DataFrame,
        limit: int = 1000
    ) -> GeoJSONFeatureCollection:
        """
        Convert a DataFrame to GeoJSON FeatureCollection
        
        Args:
            df: DataFrame with location data
            limit: Maximum number of features to include
            
        Returns:
            GeoJSON FeatureCollection object
        """
        if df.empty:
            return GeoJSONFeatureCollection(
                type="FeatureCollection",
                features=[]
            )
        
        # Limit the number of points for performance
        df_limited = df.head(limit) if len(df) > limit else df
        
        features = []
        for _, row in df_limited.iterrows():
            # Create point geometry
            geometry = GeoJSONPointGeometry(
                type="Point",
                coordinates=[float(row['longitude']), float(row['latitude'])]
            )
            
            # Create properties
            properties = GeoJSONFeatureProperties(
                maid=str(row['maid']),
                timestamp=int(row['timestamp']),
                horizontal_accuracy=float(row['horizontal_accuracy']) if pd.notna(row.get('horizontal_accuracy')) else None,
                carrier=str(row['carrier']) if pd.notna(row.get('carrier')) else None,
                country=str(row['country']) if pd.notna(row.get('country')) else None
            )
            
            # Create feature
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


# Global instance
geo_service = GeoService()

