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


class DriveCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    organiser_name: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)


class DriveRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    organiser_name: str
    status: str


class ItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    target_quantity: int = Field(gt=0)


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    drive_id: int
    name: str
    description: str | None
    target_quantity: int


class CollectionPointCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    address: str = Field(min_length=1, max_length=500)
    contact_details: str | None = Field(default=None, max_length=200)


class CollectionPointRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    drive_id: int
    name: str
    address: str
    contact_details: str | None
    is_active: bool
