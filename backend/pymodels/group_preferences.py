from typing import List, Optional
from pydantic import BaseModel


class Group(BaseModel):
    urn: Optional[str] = ""
    name: Optional[str] = ""


GroupListResponse = List[Group]


class Preference(BaseModel):
    key: Optional[str] = ""
    value: Optional[str] = "false"  # still a string, not a boolean


# The full response is just a list of preferences
PreferencesResponse = List[Preference]
