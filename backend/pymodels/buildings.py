from __future__ import annotations
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime


class Location(BaseModel):
    latitude: Optional[float] = 0.0
    longitude: Optional[float] = 0.0


class Attachment(BaseModel):
    urn: Optional[str] = ""
    type: Optional[str] = ""
    url: Optional[str] = ""
    createdAt: Optional[datetime] = None


class ChecklistItem(BaseModel):
    urn: Optional[str] = ""
    key: Optional[str] = ""
    value: Optional[str] = ""
    type: Optional[str] = ""


class Coordinates(BaseModel):
    top: Optional[float] = 0.0
    left: Optional[float] = 0.0


class ControlPoint(BaseModel):
    urn: Optional[str] = ""
    locationSignature: Optional[str] = ""
    name: Optional[str] = ""
    checkInStrategy: Optional[str] = ""
    location: Optional[Location] = None
    oppositeLocation: Optional[Location] = None
    attachments: Optional[List[Attachment]] = []
    checklist: Optional[List[ChecklistItem]] = []
    indoor: Optional[bool] = False
    deleted: Optional[bool] = False
    linkedTo: Optional[str] = ""
    coordinates: Optional[Coordinates] = None
    newLocation: Optional[Location] = None
    isPassenger: Optional[bool] = False
    isConnectionPoint: Optional[bool] = False


class Floor(BaseModel):
    urn: Optional[str] = ""
    number: Optional[int] = 0
    attachment: Optional[Attachment] = None


class Building(BaseModel):
    urn: Optional[str] = ""
    name: Optional[str] = ""
    latitude: Optional[float] = 0.0
    longitude: Optional[float] = 0.0
    floors: Optional[List[Floor]] = []


class BuildingPage(BaseModel):
    content: Optional[List[Any]] = []
    totalElements: Optional[int] = 0
    totalPages: Optional[int] = 0
    size: Optional[int] = 0
    number: Optional[int] = 0
    numberOfElements: Optional[int] = 0
