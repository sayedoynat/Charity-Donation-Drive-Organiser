"""Pydantic request and response schemas for the API."""

from pydantic import BaseModel, ConfigDict, Field


class PledgeCreate(BaseModel):
    drive_id: int = Field(gt=0)
    item_id: int = Field(gt=0)
    collection_point_id: int = Field(gt=0)
    donor_name: str = Field(min_length=1, max_length=120)
    donor_phone: str = Field(min_length=1, max_length=32)
    quantity: int = Field(gt=0)


class ReceiptCreate(BaseModel):
    quantity: int = Field(gt=0)


class PledgeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    drive_id: int
    item_id: int
    collection_point_id: int
    donor_name: str
    donor_phone: str
    pledged_quantity: int
    received_quantity: int
    remaining_quantity: int
    receipt_status: str


class PendingPledgeRead(PledgeRead):
    item_name: str
    collection_point_name: str


class ItemProgressRead(BaseModel):
    target_quantity: int
    received_quantity: int
    remaining_quantity: int
    progress_percentage: float
