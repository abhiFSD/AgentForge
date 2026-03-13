"""
CSV Parse Tool
Parse and analyze CSV files.
"""

import io
import csv
from typing import Dict, Any, Optional, List

from app.tools.registry import register_tool, ToolParameter


@register_tool(
    name="csv_parse",
    description="Parse a CSV file and return its contents as structured data. Can filter rows, select columns, or return statistics.",
    parameters=[
        ToolParameter(
            name="file_id",
            type="string",
            description="UUID of the CSV file to parse",
            required=True
        ),
        ToolParameter(
            name="action",
            type="string",
            description="Action to perform: 'preview' (first 10 rows), 'full' (all data), 'stats' (basic statistics), 'columns' (column names only). Default: 'preview'",
            required=False,
            default="preview"
        ),
        ToolParameter(
            name="columns",
            type="array",
            description="Optional list of column names to include. If not specified, all columns are included.",
            required=False
        ),
        ToolParameter(
            name="limit",
            type="number",
            description="Maximum number of rows to return (for 'preview' or 'full' actions). Default: 10 for preview, unlimited for full",
            required=False
        )
    ],
    category="core"
)
async def csv_parse_handler(arguments: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Parse CSV file
    
    Args:
        arguments: Tool arguments (file_id, action, columns, limit)
        context: Additional context (db session, s3 client, user_id)
    
    Returns:
        Dict with parsed data or statistics
    """
    from app.models.file import File
    
    file_id = arguments.get("file_id")
    action = arguments.get("action", "preview")
    columns_filter = arguments.get("columns")
    limit = arguments.get("limit")
    
    if not context:
        raise ValueError("Context required for CSV parsing")
    
    db = context.get("db")
    s3_client = context.get("s3_client")
    user_id = context.get("user_id")
    
    if not db or not s3_client or not user_id:
        raise ValueError("Missing required context: db, s3_client, user_id")
    
    # Get file from database
    file = db.query(File).filter(File.id == file_id).first()
    if not file:
        raise ValueError(f"File {file_id} not found")
    
    # Check file type
    if file.file_type not in ["csv", "text/csv"]:
        raise ValueError(f"File is not a CSV (type: {file.file_type})")
    
    # Download file from S3
    try:
        s3_response = s3_client.get_object(
            Bucket=context.get("s3_bucket"),
            Key=file.s3_key
        )
        csv_bytes = s3_response['Body'].read()
        csv_text = csv_bytes.decode('utf-8')
    except Exception as e:
        raise ValueError(f"Failed to download file from S3: {str(e)}")
    
    # Parse CSV
    try:
        csv_file = io.StringIO(csv_text)
        reader = csv.DictReader(csv_file)
        
        # Get all rows
        rows = list(reader)
        total_rows = len(rows)
        column_names = reader.fieldnames or []
        
        # Filter columns if specified
        if columns_filter:
            # Validate columns exist
            invalid_cols = set(columns_filter) - set(column_names)
            if invalid_cols:
                raise ValueError(f"Invalid columns: {', '.join(invalid_cols)}")
            
            rows = [{k: row[k] for k in columns_filter if k in row} for row in rows]
            column_names = columns_filter
        
        # Perform action
        if action == "columns":
            return {
                "columns": column_names,
                "total_rows": total_rows,
                "file_name": file.name
            }
        
        elif action == "stats":
            stats = generate_csv_stats(rows, column_names)
            return {
                "total_rows": total_rows,
                "total_columns": len(column_names),
                "columns": column_names,
                "statistics": stats,
                "file_name": file.name
            }
        
        elif action == "preview":
            preview_limit = limit or 10
            preview_rows = rows[:preview_limit]
            return {
                "rows": preview_rows,
                "total_rows": total_rows,
                "shown_rows": len(preview_rows),
                "columns": column_names,
                "file_name": file.name
            }
        
        elif action == "full":
            if limit:
                rows = rows[:limit]
            return {
                "rows": rows,
                "total_rows": total_rows,
                "shown_rows": len(rows),
                "columns": column_names,
                "file_name": file.name
            }
        
        else:
            raise ValueError(f"Invalid action: {action}")
    
    except Exception as e:
        raise ValueError(f"Failed to parse CSV: {str(e)}")


def generate_csv_stats(rows: List[Dict], columns: List[str]) -> Dict[str, Any]:
    """Generate basic statistics for CSV data"""
    stats = {}
    
    for col in columns:
        values = [row.get(col, "") for row in rows]
        non_empty = [v for v in values if v]
        
        # Try to detect numeric columns
        numeric_values = []
        for v in non_empty:
            try:
                numeric_values.append(float(v))
            except (ValueError, TypeError):
                pass
        
        col_stats = {
            "total_values": len(values),
            "non_empty": len(non_empty),
            "empty": len(values) - len(non_empty),
            "unique_values": len(set(non_empty))
        }
        
        # Add numeric stats if column is numeric
        if len(numeric_values) > len(non_empty) * 0.8:  # 80% numeric threshold
            col_stats["is_numeric"] = True
            col_stats["min"] = min(numeric_values) if numeric_values else None
            col_stats["max"] = max(numeric_values) if numeric_values else None
            col_stats["average"] = sum(numeric_values) / len(numeric_values) if numeric_values else None
        else:
            col_stats["is_numeric"] = False
            # Most common values for non-numeric
            if non_empty:
                value_counts = {}
                for v in non_empty:
                    value_counts[v] = value_counts.get(v, 0) + 1
                top_values = sorted(value_counts.items(), key=lambda x: x[1], reverse=True)[:5]
                col_stats["top_values"] = [{"value": v, "count": c} for v, c in top_values]
        
        stats[col] = col_stats
    
    return stats
