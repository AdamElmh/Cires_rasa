from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime


class Location(BaseModel):  # Is also /devices/last-locations end points data model
    urn: Optional[str] = ""
    latitude: Optional[float] = 0.0
    longitude: Optional[float] = 0.0
    elevation: Optional[float] = 0.0
    altitude: Optional[float] = 0.0
    accuracy: Optional[float] = 0.0
    time: Optional[datetime] = ""
    metas: Optional[dict[str, Any]] = {}
    subject: Optional[str] = ""
    source: Optional[str] = ""


class Profile(BaseModel):
    urn: Optional[str] = ""
    name: Optional[str] = ""


class User(BaseModel):
    urn: Optional[str] = ""
    userName: Optional[str] = ""
    firstName: Optional[str] = ""
    lastName: Optional[str] = ""
    profile: Optional[Profile] = None


class Vehicle(BaseModel):
    licensePlate: Optional[str] = ""
    label: Optional[str] = ""
    rfid: Optional[str] = ""


class RealTimeLocations(BaseModel):
    location: Optional[Location] = None
    user: Optional[User] = None
    vehicle: Optional[Vehicle] = None
