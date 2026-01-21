"""API routes for mobile data segmentation"""
from fastapi import APIRouter, HTTPException, status
from typing import List
import time

from app.models.schemas import (
    PolygonQueryRequest,
    UserQueryResponse,
    QueryMetadata,
    HealthResponse,
    ErrorResponse,
    LocationAnalysisRequest,
    LocationAnalysisResponse,
    LocationAnalysisMetadata,
    LocationTypeResult,
    ClusterInfo,
    GeoJSONFeatureCollection,
    GeoJSONFeature,
    GeoJSONPointGeometry,
    GeoJSONFeatureProperties
)
from app.services.data_service import data_service
from app.services.geo_service import geo_service
from app.services.location_analysis_service import location_analysis_service
from app.services.clustering_service import clustering_service
from app.core.config import settings
import pandas as pd

# Create router
router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    
    Returns API status and version information
    """
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION
    )


@router.post(
    "/query/users-in-polygon",
    response_model=UserQueryResponse,
    status_code=status.HTTP_200_OK,
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"}
    }
)
async def query_users_in_polygon(request: PolygonQueryRequest):
    """
    Query unique users within a polygon area for a given time range
    
    This endpoint allows you to find all unique mobile device users (identified by maid)
    that were present within a specified geographic polygon during a time period.
    
    Args:
        request: Polygon query request with geometry, time range, and filters
        
    Returns:
        List of unique user IDs and optional metadata
        
    Raises:
        HTTPException: If query fails or invalid parameters
    """
    start_time = time.time()
    
    try:
        # Step 1: Create Shapely polygon from GeoJSON
        polygon = geo_service.create_polygon_from_geojson(request.polygon)
        
        # Step 2: Get bounding box for initial filtering
        min_lon, min_lat, max_lon, max_lat = geo_service.get_polygon_bounds(polygon)
        
        # Step 3: Query data from parquet files with bounding box filter
        df, data_sources = data_service.query_users_in_timerange(
            time_range=request.time_range,
            filters=request.filters,
            min_lon=min_lon,
            max_lon=max_lon,
            min_lat=min_lat,
            max_lat=max_lat
        )
        
        # Step 4: Apply precise point-in-polygon filtering
        if not df.empty:
            df_filtered = geo_service.filter_points_in_polygon(
                df=df,
                polygon=polygon,
                lat_col='latitude',
                lon_col='longitude'
            )
        else:
            df_filtered = df
        
        # Step 5: Extract unique users
        unique_user_ids = data_service.get_unique_users(df_filtered)
        
        # Apply limit if specified
        if request.limit and len(unique_user_ids) > request.limit:
            unique_user_ids = unique_user_ids[:request.limit]
        
        # Step 6: Generate GeoJSON if requested
        geojson_data = None
        if request.include_geojson and not df_filtered.empty:
            geojson_data = geo_service.dataframe_to_geojson(
                df=df_filtered,
                limit=request.geojson_limit
            )
        
        # Step 7: Calculate metadata if requested
        metadata = None
        if request.include_metadata:
            # Calculate polygon area
            try:
                polygon_area = geo_service.calculate_polygon_area_km2(polygon)
            except Exception as e:
                print(f"Error calculating polygon area: {e}")
                polygon_area = None
            
            execution_time_ms = (time.time() - start_time) * 1000
            
            metadata = QueryMetadata(
                total_records=len(df_filtered),
                unique_users=len(unique_user_ids),
                time_range=request.time_range,
                query_execution_time_ms=round(execution_time_ms, 2),
                polygon_area_km2=round(polygon_area, 4) if polygon_area else None,
                data_sources=data_sources
            )
        
        # Step 8: Return response
        return UserQueryResponse(
            unique_users=len(unique_user_ids),
            user_ids=unique_user_ids,
            metadata=metadata,
            geojson=geojson_data
        )
    
    except ValueError as e:
        # Validation errors
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid request parameters: {str(e)}"
        )
    
    except Exception as e:
        # Internal errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing query: {str(e)}"
        )


@router.get("/stats")
async def get_data_stats():
    """
    Get statistics about available data
    
    Returns information about the data partitions available
    """
    try:
        data_path = settings.data_path_obj
        
        if not data_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Data path not found: {data_path}"
            )
        
        # Find all parquet files
        parquet_files = list(data_path.rglob("*.parquet"))
        
        # Extract partition information
        partitions = set()
        for file in parquet_files:
            # Parse partition info from path
            parts = file.parts
            partition_info = {}
            for part in parts:
                if '=' in part:
                    key, value = part.split('=', 1)
                    partition_info[key] = value
            
            if partition_info:
                partition_key = (
                    partition_info.get('year'),
                    partition_info.get('month'),
                    partition_info.get('cntry')
                )
                partitions.add(partition_key)
        
        return {
            "total_parquet_files": len(parquet_files),
            "partitions": [
                {
                    "year": p[0],
                    "month": p[1],
                    "country": p[2]
                }
                for p in sorted(partitions)
            ]
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving stats: {str(e)}"
        )


@router.post(
    "/analyze/locations",
    response_model=LocationAnalysisResponse,
    status_code=status.HTTP_200_OK,
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"}
    }
)
async def analyze_locations(request: LocationAnalysisRequest):
    """
    DOĞRU MANTIK:
    1. Polygon içinde görünen kullanıcıları bul
    2. Bu kullanıcıların TÜM hareketlerini al (polygon dışı dahil)
    3. Bu kullanıcıların ev/iş yeri konumlarını tespit et (nerede olursa olsun)
    
    Örnek: Polygon Taksim ise:
    - Taksim'de görülen kullanıcıları bul
    - Bu kullanıcıların evleri Kadıköy'de olabilir
    - İş yerleri Maslak'ta olabilir
    
    Args:
        request: Location analysis request with location_types list
        
    Returns:
        Detected home/work locations for users seen in polygon
    """
    start_time = time.time()
    
    try:
        # Step 1: Create Shapely polygon from GeoJSON
        polygon = geo_service.create_polygon_from_geojson(request.polygon)
        
        # Step 2: Get bounding box for initial filtering
        min_lon, min_lat, max_lon, max_lat = geo_service.get_polygon_bounds(polygon)
        
        # Step 3: Polygon içindeki kullanıcıları bul
        df_polygon, _ = data_service.query_users_in_timerange(
            time_range=request.time_range,
            filters=request.filters,
            min_lon=min_lon,
            max_lon=max_lon,
            min_lat=min_lat,
            max_lat=max_lat
        )
        
        if df_polygon.empty:
            return LocationAnalysisResponse(
                requested_types=request.location_types,
                results=[],
                summary={
                    "total_users": 0,
                    "total_locations": 0,
                    "query_execution_time_ms": (time.time() - start_time) * 1000
                }
            )
        
        # Step 4: Polygon içinde görünen kullanıcıları bul (precise filtering)
        df_polygon_filtered = geo_service.filter_points_in_polygon(
            df=df_polygon,
            polygon=polygon,
            lat_col='latitude',
            lon_col='longitude'
        )
        
        if df_polygon_filtered.empty:
            return LocationAnalysisResponse(
                requested_types=request.location_types,
                results=[],
                summary={
                    "total_users": 0,
                    "total_locations": 0,
                    "query_execution_time_ms": (time.time() - start_time) * 1000
                }
            )
        
        # Step 5: Polygon içinde görünen unique kullanıcıları al
        users_in_polygon = df_polygon_filtered['maid'].unique().tolist()
        total_users = len(users_in_polygon)
        
        # Step 6: Bu kullanıcıların TÜM hareketlerini al (polygon sınırı olmadan!)
        # BÜTÜN VERİYİ ÇEK - ev ve iş yeri polygon dışında olabilir
        df_all_users, data_sources = data_service.query_users_in_timerange(
            time_range=request.time_range,
            filters=request.filters,
            min_lon=None,  # Polygon filtresi yok!
            max_lon=None,
            min_lat=None,
            max_lat=None
        )
        
        # Sadece polygon içinde görünen kullanıcıların verilerini filtrele
        df_filtered = df_all_users[df_all_users['maid'].isin(users_in_polygon)]
        
        # Step 5: Process each requested location type
        results = []
        total_locations_all = 0
        
        for loc_type in request.location_types:
            # Detect locations for this type
            detected_locations = location_analysis_service.get_user_locations(
                df=df_filtered,
                location_type=loc_type,
                min_visits=request.min_visits,
                min_days=request.min_days
            )
            
            # Apply clustering if requested
            cluster_info = {}
            if request.include_clustering and not detected_locations.empty:
                clustered_df, cluster_info = clustering_service.kmeans_cluster(
                    detected_locations,
                    n_clusters=request.n_clusters or 5,
                    lat_col='latitude',
                    lon_col='longitude'
                )
                detected_locations = clustered_df
            
            # Prepare locations list
            locations_list = []
            for _, row in detected_locations.iterrows():
                location_dict = {
                    'maid': str(row['maid']),
                    'latitude': float(row['latitude']),
                    'longitude': float(row['longitude']),
                    'visit_count': int(row.get('visit_count', 0)),
                    'unique_days': int(row.get('unique_days', 0)),
                    'accuracy': float(row.get('accuracy', 0)) if pd.notna(row.get('accuracy')) else None,
                    'confidence': float(row.get('confidence', 0)) if 'confidence' in row else None
                }
                if 'cluster_id' in row:
                    location_dict['cluster_id'] = int(row['cluster_id'])
                locations_list.append(location_dict)
            
            # Generate GeoJSON
            geojson_data = None
            if request.include_geojson and not detected_locations.empty:
                features = []
                for _, row in detected_locations.iterrows():
                    geometry = GeoJSONPointGeometry(
                        type="Point",
                        coordinates=[float(row['longitude']), float(row['latitude'])]
                    )
                    
                    properties = GeoJSONFeatureProperties(
                        maid=str(row['maid']),
                        timestamp=None,
                        horizontal_accuracy=float(row.get('accuracy')) if pd.notna(row.get('accuracy')) else None,
                        carrier=None,
                        country=None,
                        location_type=loc_type,
                        visit_count=int(row.get('visit_count', 0)),
                        unique_days=int(row.get('unique_days', 0)) if 'unique_days' in row else None,
                        confidence=float(row['confidence']) if 'confidence' in row and pd.notna(row.get('confidence')) else None,
                        cluster_id=int(row['cluster_id']) if 'cluster_id' in row and pd.notna(row.get('cluster_id')) else None
                    )
                    
                    feature = GeoJSONFeature(
                        type="Feature",
                        geometry=geometry,
                        properties=properties
                    )
                    features.append(feature)
                
                geojson_data = GeoJSONFeatureCollection(
                    type="FeatureCollection",
                    features=features
                )
            
            # Calculate metadata for this location type
            users_with_location = len(detected_locations)
            detection_rate = (users_with_location / total_users * 100) if total_users > 0 else 0.0
            
            avg_confidence = detected_locations['confidence'].mean() if 'confidence' in detected_locations.columns and not detected_locations.empty else 0.0
            avg_visits = detected_locations['visit_count'].mean() if not detected_locations.empty else 0.0
            avg_days = detected_locations['unique_days'].mean() if not detected_locations.empty else 0.0
            
            # Prepare cluster info with user counts
            clusters_list = []
            for cluster_id, info in cluster_info.items():
                if isinstance(cluster_id, int):  # Skip noise points
                    # Get users in this cluster
                    cluster_users = detected_locations[
                        detected_locations['cluster_id'] == cluster_id
                    ]['maid'].tolist()
                    
                    clusters_list.append(ClusterInfo(
                        cluster_id=cluster_id,
                        latitude=info['latitude'],
                        longitude=info['longitude'],
                        user_count=len(cluster_users),
                        location_count=info['count'],
                        radius_km=info.get('radius_km', 0.0),
                        user_ids=cluster_users[:50],  # Limit to first 50 for performance
                        cluster_label=f"Cluster {cluster_id} - {len(cluster_users)} kişi"
                    ))
            
            # Create cluster distribution summary
            cluster_distribution = {}
            for cluster in clusters_list:
                cluster_distribution[f"Cluster_{cluster.cluster_id}"] = cluster.user_count
            
            metadata = LocationAnalysisMetadata(
                total_users=total_users,
                users_with_location=users_with_location,
                detection_rate=round(detection_rate, 2),
                average_confidence=round(avg_confidence, 2),
                average_visits=round(avg_visits, 2),
                average_days=round(avg_days, 2),
                clusters=clusters_list,
                cluster_distribution=cluster_distribution,
                query_execution_time_ms=(time.time() - start_time) * 1000
            )
            
            # Create result for this location type
            result = LocationTypeResult(
                location_type=loc_type,
                total_locations=len(locations_list),
                locations=locations_list,
                geojson=geojson_data,
                metadata=metadata
            )
            
            results.append(result)
            total_locations_all += len(locations_list)
        
        # Step 6: Create summary
        summary = {
            "total_users": total_users,
            "total_locations": total_locations_all,
            "location_types_analyzed": len(request.location_types),
            "query_execution_time_ms": round((time.time() - start_time) * 1000, 2)
        }
        
        # Step 7: Return response
        return LocationAnalysisResponse(
            requested_types=request.location_types,
            results=results,
            summary=summary
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid request parameters: {str(e)}"
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing location analysis: {str(e)}"
        )

