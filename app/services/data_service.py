"""Data service for querying parquet files using DuckDB"""
import duckdb
import pandas as pd
from pathlib import Path
from typing import List, Optional, Tuple
from datetime import datetime

from app.core.config import settings
from app.models.schemas import TimeRangeFilter, QueryFilters


class DataService:
    """Service for querying mobile data from parquet files"""
    
    def __init__(self, data_path: Optional[str] = None):
        """
        Initialize DataService
        
        Args:
            data_path: Path to the data directory (defaults to settings.DATA_PATH)
        """
        self.data_path = Path(data_path) if data_path else settings.data_path_obj
        self.connection = None
    
    def _get_connection(self) -> duckdb.DuckDBPyConnection:
        """Get or create DuckDB connection"""
        if self.connection is None:
            self.connection = duckdb.connect(database=':memory:')
        return self.connection
    
    def _find_parquet_files(
        self,
        year: Optional[int] = None,
        month: Optional[int] = None,
        country: Optional[str] = None
    ) -> List[Path]:
        """
        Find parquet files based on partition filters
        
        Args:
            year: Year filter
            month: Month filter
            country: Country code filter
            
        Returns:
            List of paths to parquet files
        """
        search_path = self.data_path
        
        # Navigate through partitioned structure
        if year:
            search_path = search_path / f"year={year}"
            if not search_path.exists():
                return []
        
        if month and year:
            search_path = search_path / f"month={month}"
            if not search_path.exists():
                return []
        
        if country and year and month:
            search_path = search_path / f"cntry={country}"
            if not search_path.exists():
                return []
        
        # Find all parquet files in the search path
        if search_path.is_dir():
            parquet_files = list(search_path.rglob("*.parquet"))
        else:
            parquet_files = []
        
        return parquet_files
    
    def _determine_partitions_from_timestamp(
        self,
        time_range: TimeRangeFilter,
        country: Optional[str] = None
    ) -> List[Tuple[int, int, Optional[str]]]:
        """
        Determine which year/month/country partitions to query based on timestamp range
        
        Args:
            time_range: Time range filter
            country: Country code
            
        Returns:
            List of (year, month, country) tuples
        """
        start_date = datetime.fromtimestamp(time_range.start)
        end_date = datetime.fromtimestamp(time_range.end)
        
        partitions = []
        
        # Generate all year-month combinations in the range
        current_date = start_date.replace(day=1)
        while current_date <= end_date:
            partitions.append((
                current_date.year,
                current_date.month,
                country
            ))
            
            # Move to next month
            if current_date.month == 12:
                current_date = current_date.replace(year=current_date.year + 1, month=1)
            else:
                current_date = current_date.replace(month=current_date.month + 1)
        
        return partitions
    
    def query_users_in_timerange(
        self,
        time_range: TimeRangeFilter,
        filters: Optional[QueryFilters] = None,
        min_lon: Optional[float] = None,
        max_lon: Optional[float] = None,
        min_lat: Optional[float] = None,
        max_lat: Optional[float] = None
    ) -> Tuple[pd.DataFrame, List[str]]:
        """
        Query mobile data within a time range and optional bounding box
        
        Args:
            time_range: Time range filter
            filters: Additional query filters
            min_lon: Minimum longitude (bounding box) - None for no filter
            max_lon: Maximum longitude (bounding box) - None for no filter
            min_lat: Minimum latitude (bounding box) - None for no filter
            max_lat: Maximum latitude (bounding box) - None for no filter
            
        Returns:
            Tuple of (DataFrame with results, List of queried file paths)
        """
        if filters is None:
            filters = QueryFilters()
        
        # Determine which partitions to query
        partitions = self._determine_partitions_from_timestamp(time_range, filters.country)
        
        all_files = []
        for year, month, country in partitions:
            files = self._find_parquet_files(year, month, country)
            all_files.extend(files)
        
        if not all_files:
            return pd.DataFrame(), []
        
        # Build SQL query
        conn = self._get_connection()
        
        # Create a list of file paths as strings
        file_paths = [str(f) for f in all_files]
        
        # Build WHERE clauses
        where_clauses = [
            f"timestamp >= {time_range.start}",
            f"timestamp <= {time_range.end}"
        ]
        
        # Add bounding box filter if provided (None means no filter)
        if min_lon is not None and max_lon is not None:
            where_clauses.append(f"longitude >= {min_lon} AND longitude <= {max_lon}")
        
        if min_lat is not None and max_lat is not None:
            where_clauses.append(f"latitude >= {min_lat} AND latitude <= {max_lat}")
        
        # Add accuracy filter
        if filters.min_accuracy is not None:
            where_clauses.append(f"horizontal_accuracy >= {filters.min_accuracy}")
        
        if filters.max_accuracy is not None:
            where_clauses.append(f"horizontal_accuracy <= {filters.max_accuracy}")
        
        # Add carrier filter
        if filters.carrier is not None:
            where_clauses.append(f"carrier = '{filters.carrier}'")
        
        # Add country filter (if not already filtered by partition)
        if filters.country is not None:
            where_clauses.append(f"country = '{filters.country}'")
        
        where_clause = " AND ".join(where_clauses)
        
        # Read parquet files with filters
        # DuckDB can read multiple parquet files efficiently
        if len(file_paths) == 1:
            file_pattern = f"'{file_paths[0]}'"
        else:
            # Use list of files
            file_pattern = str(file_paths)
        
        query = f"""
        SELECT 
            maid,
            latitude,
            longitude,
            horizontal_accuracy,
            timestamp,
            country,
            carrier,
            geohash
        FROM read_parquet({file_pattern})
        WHERE {where_clause}
        """
        
        try:
            df = conn.execute(query).fetchdf()
            return df, [str(f) for f in all_files]
        except Exception as e:
            print(f"Error executing query: {e}")
            # Fallback: read files individually and concatenate
            dfs = []
            for file_path in file_paths:
                try:
                    temp_df = pd.read_parquet(file_path)
                    # Apply filters manually
                    mask = (temp_df['timestamp'] >= time_range.start) & \
                           (temp_df['timestamp'] <= time_range.end)
                    
                    if min_lon is not None and max_lon is not None:
                        mask &= (temp_df['longitude'] >= min_lon) & (temp_df['longitude'] <= max_lon)
                    
                    if min_lat is not None and max_lat is not None:
                        mask &= (temp_df['latitude'] >= min_lat) & (temp_df['latitude'] <= max_lat)
                    
                    if filters.min_accuracy is not None:
                        mask &= temp_df['horizontal_accuracy'] >= filters.min_accuracy
                    
                    if filters.max_accuracy is not None:
                        mask &= temp_df['horizontal_accuracy'] <= filters.max_accuracy
                    
                    if filters.carrier is not None:
                        mask &= temp_df['carrier'] == filters.carrier
                    
                    if filters.country is not None:
                        mask &= temp_df['country'] == filters.country
                    
                    dfs.append(temp_df[mask])
                except Exception as file_error:
                    print(f"Error reading {file_path}: {file_error}")
                    continue
            
            if dfs:
                return pd.concat(dfs, ignore_index=True), [str(f) for f in all_files]
            else:
                return pd.DataFrame(), [str(f) for f in all_files]
    
    def get_unique_users(self, df: pd.DataFrame) -> List[str]:
        """
        Get unique user IDs from DataFrame
        
        Args:
            df: DataFrame with 'maid' column
            
        Returns:
            List of unique user IDs
        """
        if df.empty or 'maid' not in df.columns:
            return []
        
        unique_users = df['maid'].unique().tolist()
        return unique_users
    
    def close(self):
        """Close DuckDB connection"""
        if self.connection:
            self.connection.close()
            self.connection = None


# Global instance
data_service = DataService()

