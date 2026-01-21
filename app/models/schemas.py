"""Pydantic models for request/response validation"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator
from datetime import datetime


class GeoJSONGeometry(BaseModel):
    """GeoJSON Geometry object for Polygon"""
    type: str = Field(..., description="Geometry type (must be 'Polygon')")
    coordinates: List[List[List[float]]] = Field(
        ...,
        description="Polygon coordinates as [[[lon, lat], [lon, lat], ...]]"
    )
    
    @field_validator('type')
    @classmethod
    def validate_type(cls, v: str) -> str:
        if v != "Polygon":
            raise ValueError("Only Polygon geometry type is supported")
        return v
    
    @field_validator('coordinates')
    @classmethod
    def validate_coordinates(cls, v: List[List[List[float]]]) -> List[List[List[float]]]:
        if not v or not v[0]:
            raise ValueError("Polygon coordinates cannot be empty")
        
        # Check if polygon is closed (first and last point are the same)
        first_ring = v[0]
        if len(first_ring) < 4:
            raise ValueError("Polygon must have at least 4 points (including closing point)")
        
        # Validate coordinate values (longitude: -180 to 180, latitude: -90 to 90)
        for ring in v:
            for point in ring:
                if len(point) != 2:
                    raise ValueError("Each coordinate must be [longitude, latitude]")
                lon, lat = point
                if not (-180 <= lon <= 180):
                    raise ValueError(f"Longitude {lon} must be between -180 and 180")
                if not (-90 <= lat <= 90):
                    raise ValueError(f"Latitude {lat} must be between -90 and 90")
        
        return v


class TimeRangeFilter(BaseModel):
    """Time range filter for queries"""
    start: int = Field(..., description="Start timestamp (Unix epoch in seconds)", gt=0)
    end: int = Field(..., description="End timestamp (Unix epoch in seconds)", gt=0)
    
    @field_validator('end')
    @classmethod
    def validate_end_after_start(cls, v: int, info) -> int:
        if 'start' in info.data and v <= info.data['start']:
            raise ValueError("End timestamp must be after start timestamp")
        return v


class QueryFilters(BaseModel):
    """Additional filters for the query"""
    country: Optional[str] = Field(None, description="Country code (e.g., 'TUR')")
    min_accuracy: Optional[float] = Field(
        None,
        description="Minimum horizontal accuracy in meters",
        gt=0
    )
    max_accuracy: Optional[float] = Field(
        None,
        description="Maximum horizontal accuracy in meters",
        gt=0
    )
    carrier: Optional[str] = Field(None, description="Mobile carrier filter")


class PolygonQueryRequest(BaseModel):
    """Request model for polygon-based user query"""
    polygon: GeoJSONGeometry = Field(..., description="GeoJSON Polygon geometry")
    time_range: TimeRangeFilter = Field(..., description="Time range filter")
    filters: Optional[QueryFilters] = Field(
        default_factory=QueryFilters,
        description="Additional optional filters"
    )
    include_metadata: bool = Field(
        True,
        description="Include query metadata in response"
    )
    include_geojson: bool = Field(
        True,
        description="Include GeoJSON FeatureCollection in response for map visualization"
    )
    limit: Optional[int] = Field(
        None,
        description="Maximum number of unique users to return",
        gt=0,
        le=100000
    )
    geojson_limit: Optional[int] = Field(
        1000,
        description="Maximum number of points to include in GeoJSON (for performance)",
        gt=0,
        le=10000
    )


class QueryMetadata(BaseModel):
    """Metadata about the query execution"""
    total_records: int = Field(..., description="Total number of records matched")
    unique_users: int = Field(..., description="Number of unique users found")
    time_range: TimeRangeFilter = Field(..., description="Time range used in query")
    query_execution_time_ms: float = Field(..., description="Query execution time in milliseconds")
    polygon_area_km2: Optional[float] = Field(None, description="Polygon area in square kilometers")
    data_sources: List[str] = Field(
        default_factory=list,
        description="List of parquet files queried"
    )


class GeoJSONPointGeometry(BaseModel):
    """GeoJSON Point Geometry"""
    type: str = Field(default="Point", description="Geometry type")
    coordinates: List[float] = Field(..., description="[longitude, latitude]")


class GeoJSONFeatureProperties(BaseModel):
    """Properties for a GeoJSON Feature"""
    maid: str = Field(..., description="Mobile advertising ID")
    timestamp: Optional[int] = Field(None, description="Unix timestamp")
    horizontal_accuracy: Optional[float] = Field(None, description="Location accuracy in meters")
    carrier: Optional[str] = Field(None, description="Mobile carrier")
    country: Optional[str] = Field(None, description="Country code")
    # Additional properties for location analysis
    location_type: Optional[str] = Field(None, description="Location type: home or work")
    visit_count: Optional[int] = Field(None, description="Number of visits to this location")
    unique_days: Optional[int] = Field(None, description="Number of unique days")
    confidence: Optional[float] = Field(None, description="Detection confidence score")
    cluster_id: Optional[int] = Field(None, description="Cluster ID if clustering applied")


class GeoJSONFeature(BaseModel):
    """GeoJSON Feature"""
    type: str = Field(default="Feature", description="Feature type")
    geometry: GeoJSONPointGeometry = Field(..., description="Point geometry")
    properties: GeoJSONFeatureProperties = Field(..., description="Feature properties")


class GeoJSONFeatureCollection(BaseModel):
    """GeoJSON FeatureCollection"""
    type: str = Field(default="FeatureCollection", description="FeatureCollection type")
    features: List[GeoJSONFeature] = Field(..., description="List of features")


class UserQueryResponse(BaseModel):
    """Response model for user query"""
    unique_users: int = Field(..., description="Number of unique users found")
    user_ids: List[str] = Field(..., description="List of unique user IDs (maid)")
    metadata: Optional[QueryMetadata] = Field(None, description="Query execution metadata")
    geojson: Optional[GeoJSONFeatureCollection] = Field(
        None,
        description="GeoJSON FeatureCollection with location data for map visualization"
    )


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="API status")
    version: str = Field(..., description="API version")
    timestamp: datetime = Field(default_factory=datetime.now, description="Current server time")


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")


class LocationAnalysisRequest(BaseModel):
    """Request model for location analysis (home/work detection)"""
    polygon: GeoJSONGeometry = Field(..., description="GeoJSON Polygon geometry")
    time_range: TimeRangeFilter = Field(..., description="Time range filter")
    location_types: List[str] = Field(
        ["home"],
        description="Location types to detect: 'home', 'work', or both ['home', 'work']"
    )
    filters: Optional[QueryFilters] = Field(
        default_factory=QueryFilters,
        description="Additional optional filters"
    )
    min_visits: int = Field(
        3,
        description="Minimum number of visits to detect location",
        gt=0
    )
    min_days: int = Field(
        2,
        description="Minimum number of different days",
        gt=0
    )
    include_clustering: bool = Field(
        True,
        description="Apply K-means clustering to locations"
    )
    n_clusters: Optional[int] = Field(
        None,
        description="Number of clusters (auto if None)",
        gt=0,
        le=20
    )
    include_geojson: bool = Field(
        True,
        description="Include GeoJSON in response"
    )
    
    @field_validator('location_types')
    @classmethod
    def validate_location_types(cls, v: List[str]) -> List[str]:
        valid_types = ['home', 'work']
        for loc_type in v:
            if loc_type.lower() not in valid_types:
                raise ValueError(f"Invalid location type: {loc_type}. Must be one of {valid_types}")
        if not v:
            raise ValueError("At least one location type must be specified")
        return [lt.lower() for lt in v]


class ClusterInfo(BaseModel):
    """Cluster information"""
    cluster_id: int = Field(..., description="Cluster ID")
    latitude: float = Field(..., description="Cluster center latitude")
    longitude: float = Field(..., description="Cluster center longitude")
    user_count: int = Field(..., description="Number of unique users in this cluster")
    location_count: int = Field(..., description="Number of location points in cluster")
    radius_km: float = Field(..., description="Cluster radius in kilometers")
    user_ids: List[str] = Field(default_factory=list, description="List of user IDs in this cluster")
    cluster_label: Optional[str] = Field(None, description="Human-readable cluster label (e.g., 'Kadıköy Bölgesi')")


class LocationAnalysisMetadata(BaseModel):
    """Metadata for location analysis"""
    total_users: int = Field(..., description="Total users analyzed")
    users_with_location: int = Field(..., description="Users with detected location")
    detection_rate: float = Field(..., description="Detection rate (percentage)")
    average_confidence: float = Field(..., description="Average confidence score")
    average_visits: float = Field(..., description="Average number of visits")
    average_days: float = Field(..., description="Average number of days")
    clusters: List[ClusterInfo] = Field(
        default_factory=list,
        description="Location clusters with user distribution"
    )
    cluster_distribution: Dict[str, int] = Field(
        default_factory=dict,
        description="User distribution across clusters (cluster_id -> user_count)"
    )
    query_execution_time_ms: float = Field(..., description="Query execution time")


class LocationTypeResult(BaseModel):
    """Results for a specific location type"""
    location_type: str = Field(..., description="Location type: home or work")
    total_locations: int = Field(..., description="Total number of detected locations")
    locations: List[Dict[str, Any]] = Field(
        ...,
        description="List of detected locations with user info"
    )
    geojson: Optional[GeoJSONFeatureCollection] = Field(
        None,
        description="GeoJSON FeatureCollection with locations"
    )
    metadata: LocationAnalysisMetadata = Field(..., description="Analysis metadata for this type")


class LocationAnalysisResponse(BaseModel):
    """Response model for location analysis - supports multiple location types"""
    requested_types: List[str] = Field(..., description="Requested location types")
    results: List[LocationTypeResult] = Field(
        ...,
        description="Results for each requested location type"
    )
    summary: Dict[str, Any] = Field(
        default_factory=dict,
        description="Summary statistics across all location types"
    )

