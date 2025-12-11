from __future__ import annotations
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime


class Category(BaseModel):
    urn: Optional[str] = ""
    jobTitle: Optional[str] = ""
    coefficient: Optional[str] = ""


class Zone(BaseModel):
    urn: Optional[str] = ""
    name: Optional[str] = ""
    wkt: Optional[str] = ""


class Group(BaseModel):
    urn: Optional[str] = ""
    name: Optional[str] = ""


class Profile(BaseModel):
    urn: Optional[str] = ""
    name: Optional[str] = ""
    zone: Optional[Zone] = None
    group: Optional[Group] = None
    metas: Optional[Dict[str, Any]] = {}
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None


class Attachment(BaseModel):
    urn: Optional[str] = ""
    type: Optional[str] = ""
    url: Optional[str] = ""
    createdAt: Optional[datetime] = None


class Certification(BaseModel):
    urn: Optional[str] = ""
    title: Optional[str] = ""
    expiryDate: Optional[datetime] = None
    startDate: Optional[datetime] = None
    attachment: Optional[Attachment] = None
    type: Optional[str] = ""
    alertDays: Optional[int] = 0


class GroupUrn(BaseModel):
    urn: Optional[str] = ""
    name: Optional[str] = ""


class ZoneUrn(BaseModel):
    urn: Optional[str] = ""
    name: Optional[str] = ""
    wkt: Optional[str] = ""


class Company(BaseModel):
    urn: Optional[str] = ""
    name: Optional[str] = ""


class Agent(BaseModel):
    urn: Optional[str] = ""
    username: Optional[str] = ""
    email: Optional[str] = ""
    firstName: Optional[str] = ""
    lastName: Optional[str] = ""
    uid: Optional[str] = ""
    enabled: Optional[bool] = False
    role: Optional[str] = ""
    jobTitle: Optional[str] = ""
    category: Optional[Category] = None
    profile: Optional[Profile] = None
    badgeSignature: Optional[str] = ""
    privileges: Optional[List[str]] = []
    certifications: Optional[List[Certification]] = []
    deleted: Optional[bool] = False
    groupsUrns: Optional[List[GroupUrn]] = []
    zonesUrns: Optional[List[ZoneUrn]] = []
    company: Optional[Company] = None
    extra: Optional[Dict[str, Any]] = {}
    motif: Optional[str] = ""
    acceptedTermsVersion: Optional[int] = 0
    categoryLabel: Optional[str] = ""
    fullName: Optional[str] = ""


class AgentPage(BaseModel):
    content: Optional[List[Agent]] = []
    totalElements: Optional[int] = 0
    totalPages: Optional[int] = 0
    size: Optional[int] = 0
    number: Optional[int] = 0
    numberOfElements: Optional[int] = 0
