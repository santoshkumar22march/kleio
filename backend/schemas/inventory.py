"""
Pydantic schemas for Inventory model validation
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import date, datetime, timedelta
from decimal import Decimal


class InventoryCreate(BaseModel):
    """Schema for creating a new inventory item"""
    item_name: str = Field(..., min_length=1, max_length=100, description="Name of the item")
    category: str = Field(..., min_length=1, max_length=50, description="Category (vegetables, fruits, etc.)")
    quantity: Decimal = Field(..., gt=0, decimal_places=2, description="Quantity amount")
    unit: str = Field(..., min_length=1, max_length=20, description="Unit (kg, liters, pieces, etc.)")
    estimated_shelf_life_days: Optional[int] = Field(default=None, ge=1, le=3650, description="Estimated shelf life in days (1-3650)")
    expiry_date: Optional[date] = Field(default=None, description="Expiry date (optional)")
    photo_url: Optional[str] = Field(default=None, max_length=255)

    @field_validator('item_name', 'category', 'unit')
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        """Remove leading/trailing whitespace and validate not empty"""
        v = v.strip()
        if not v:
            raise ValueError("Field cannot be empty or only whitespace")
        return v

    @field_validator('item_name')
    @classmethod
    def validate_item_name(cls, v: str) -> str:
        """Validate item name contains valid characters"""
        if len(v) < 2:
            raise ValueError("Item name must be at least 2 characters")
        # Check for only special characters
        if not any(c.isalnum() for c in v):
            raise ValueError("Item name must contain at least one alphanumeric character")
        return v

    @field_validator('expiry_date')
    @classmethod
    def validate_expiry_date(cls, v: Optional[date]) -> Optional[date]:
        """Validate expiry date is not too far in the past"""
        if v is not None:
            # Allow dates up to 7 days in the past (for items just expired)
            min_date = date.today() - timedelta(days=7)
            if v < min_date:
                raise ValueError(f"Expiry date cannot be more than 7 days in the past (minimum: {min_date})")
        return v

    @field_validator('quantity')
    @classmethod
    def validate_quantity(cls, v: Decimal) -> Decimal:
        """Validate quantity is reasonable"""
        if v > 10000:
            raise ValueError("Quantity seems unreasonably large (maximum: 10000)")
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "item_name": "Tomatoes",
                "category": "vegetables",
                "quantity": 2.0,
                "unit": "kg",
                "expiry_date": "2025-10-10"
            }
        }


class InventoryUpdate(BaseModel):
    """Schema for updating inventory item"""
    quantity: Optional[Decimal] = Field(default=None, gt=0, decimal_places=2)
    expiry_date: Optional[date] = None
    status: Optional[str] = Field(default=None, pattern="^(active|consumed|expired|discarded)$")
    
    class Config:
        json_schema_extra = {
            "example": {
                "quantity": 1.5,
                "expiry_date": "2025-10-12"
            }
        }


class InventoryMarkUsed(BaseModel):
    """Schema for marking item as used/consumed"""
    quantity_used: Optional[Decimal] = Field(default=None, gt=0, description="Amount consumed (optional, defaults to all)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "quantity_used": 0.5
            }
        }


class InventoryResponse(BaseModel):
    """Schema for inventory item response"""
    id: int
    firebase_uid: str
    item_name: str
    category: str
    quantity: float
    unit: str
    added_date: date
    expiry_date: Optional[date]
    status: str
    photo_url: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True
        json_encoders = {
            date: lambda v: v.isoformat() if v else None,
            datetime: lambda v: v.isoformat() if v else None,
        }
        json_schema_extra = {
            "example": {
                "id": 1,
                "firebase_uid": "abc123",
                "item_name": "Tomatoes",
                "category": "vegetables",
                "quantity": 2.0,
                "unit": "kg",
                "added_date": "2025-10-03",
                "expiry_date": "2025-10-10",
                "status": "active",
                "photo_url": None,
                "created_at": "2025-10-03T10:00:00"
            }
        }


class BulkInventoryCreate(BaseModel):
    """Schema for bulk adding inventory items (from photo detection)"""
    items: List[InventoryCreate] = Field(..., min_length=1, max_length=50)
    
    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "item_name": "Tomatoes",
                        "category": "vegetables",
                        "quantity": 2.0,
                        "unit": "kg"
                    },
                    {
                        "item_name": "Onions",
                        "category": "vegetables",
                        "quantity": 1.0,
                        "unit": "kg"
                    }
                ]
            }
        }

