from typing import List, Optional
from pydantic import BaseModel


class IssueType(BaseModel):
    typeUrn: Optional[str] = ""
    typeName: Optional[str] = ""
    count: Optional[int] = 0


class DashboardStats(BaseModel):
    activeIssues: Optional[int] = 0
    finalisedPatrols: Optional[int] = 0
    activePatrols: Optional[int] = 0
    agentsTotalCount: Optional[int] = 0
    validCheckins: Optional[int] = 0
    inValidCheckins: Optional[int] = 0
    plannedPatrols: Optional[int] = 0
    totalPatrols: Optional[int] = 0
    nbOfInfractionReports: Optional[int] = 0
    nbOfIncidentReports: Optional[int] = 0
    nbOfGmms: Optional[int] = 0
    nbOfIntrusionMassives: Optional[int] = 0
    nbOfMarchandiseIllicite: Optional[int] = 0
    nbOfeloignementAutocar: Optional[int] = 0
    issueTypes: Optional[List[IssueType]] = []
