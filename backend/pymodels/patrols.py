from __future__ import annotations
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime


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


class Category(BaseModel):
    urn: Optional[str] = ""
    jobTitle: Optional[str] = ""
    coefficient: Optional[str] = ""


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


class Shift(BaseModel):
    urn: Optional[str] = ""
    name: Optional[str] = ""
    code: Optional[str] = ""
    startTime: Optional[datetime] = None
    endTime: Optional[datetime] = None
    days: Optional[int] = 0
    updated: Optional[bool] = False
    deleted: Optional[bool] = False
    groupsUrns: Optional[List[Group]] = []


class User(BaseModel):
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
    shift: Optional[Shift] = None
    badgeSignature: Optional[str] = ""
    privileges: Optional[List[str]] = []
    certifications: Optional[List[Certification]] = []
    deleted: Optional[bool] = False
    groups: Optional[List[Group]] = []
    zones: Optional[List[Zone]] = []
    company: Optional[Group] = None
    extra: Optional[Dict[str, Any]] = {}
    motif: Optional[str] = ""
    acceptedTermsVersion: Optional[int] = 0
    fullName: Optional[str] = ""


class Comment(BaseModel):
    urn: Optional[str] = ""
    title: Optional[str] = ""
    content: Optional[str] = ""
    attachments: Optional[List[Attachment]] = []
    user: Optional[User] = None
    linkedTo: Optional[str] = ""
    createdAt: Optional[datetime] = None


class Task(BaseModel):
    urn: Optional[str] = ""
    description: Optional[str] = ""
    attachments: Optional[List[Attachment]] = []
    status: Optional[str] = ""
    priority: Optional[str] = ""
    repeat: Optional[str] = ""
    comment: Optional[Comment] = None
    startTime: Optional[datetime] = None
    endTime: Optional[datetime] = None
    users: Optional[List[User]] = []
    parent: Optional[str] = ""
    passengerGetOut: Optional[bool] = False
    repeatUntil: Optional[datetime] = None
    order: Optional[int] = 0
    patrolUrn: Optional[str] = ""
    controlPointUrn: Optional[str] = ""
    checkinUrn: Optional[str] = ""
    model: Optional[bool] = False


class Location(BaseModel):
    latitude: Optional[float] = 0.0
    longitude: Optional[float] = 0.0


class ChecklistItem(BaseModel):
    urn: Optional[str] = ""
    key: Optional[str] = ""
    value: Optional[str] = ""
    type: Optional[str] = ""


class Checkin(BaseModel):
    urn: Optional[str] = ""
    location: Optional[Location] = None
    locationSignature: Optional[str] = ""
    agent: Optional[User] = None
    date: Optional[datetime] = None
    message: Optional[str] = ""
    attachments: Optional[List[Attachment]] = []
    valid: Optional[bool] = False
    taskStatus: Optional[str] = ""
    patrolUrn: Optional[str] = ""
    controlPointUrn: Optional[str] = ""
    checklist: Optional[List[ChecklistItem]] = []


class Patrol(BaseModel):
    urn: Optional[str] = ""
    name: Optional[str] = ""
    route: Optional[str] = ""
    distance: Optional[int] = 0
    duration: Optional[int] = 0
    startTimes: Optional[List[datetime]] = []
    tasks: Optional[List[Task]] = []
    openCheckin: Optional[bool] = False
    canceled: Optional[bool] = False
    checkIns: Optional[List[Checkin]] = []
    groupsUrns: Optional[List[Group]] = []
    profile: Optional[Profile] = None
    startName: Optional[str] = ""
    endName: Optional[str] = ""
    direction: Optional[bool] = False
    permanentTimes: Optional[List[datetime]] = []
    createdAt: Optional[datetime] = None


class PatrolPage(BaseModel):
    content: Optional[List[Patrol]] = []
    totalElements: Optional[int] = 0
    totalPages: Optional[int] = 0
    size: Optional[int] = 0
    number: Optional[int] = 0
    numberOfElements: Optional[int] = 0
