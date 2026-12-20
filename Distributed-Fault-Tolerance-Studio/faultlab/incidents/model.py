"""Incident response records, status and action validation."""
from typing import Literal
from pydantic import Field, field_validator
from faultlab.model import StrictModel

Severity = Literal['critical','high','medium','low']
Status = Literal['detected','acknowledged','mitigating','resolved','reviewed']

TRANSITIONS = {
    'detected': {'acknowledged'},
    'acknowledged': {'mitigating','resolved'},
    'mitigating': {'resolved'},
    'resolved': {'mitigating','reviewed'},
    'reviewed': set(),
}

class IncidentInput(StrictModel):
    title: str = Field(min_length=1,max_length=120)
    service: str = Field(min_length=1,max_length=80)
    severity: Severity = 'medium'
    impact: str = Field(min_length=1,max_length=2000)
    result_id: int | None = Field(default=None,ge=1)

    @field_validator('title','service','impact')
    @classmethod
    def nonblank(cls,value):
        value=value.strip()
        if not value:
            raise ValueError('Text is required')
        return value

class RevisionInput(StrictModel):
    revision: int = Field(ge=1)

class TransitionInput(RevisionInput):
    status: Status
    note: str = Field(min_length=1,max_length=2000)

class NoteInput(RevisionInput):
    note: str = Field(min_length=1,max_length=2000)
    category: Literal['observation','decision','communication','experiment'] = 'observation'

class ActionInput(RevisionInput):
    title: str = Field(min_length=1,max_length=200)
    assignee: str = Field(min_length=1,max_length=100)
    due_hours: int = Field(default=24,ge=1,le=8760)

class ActionUpdate(RevisionInput):
    done: bool

class ReviewInput(RevisionInput):
    cause: str = Field(min_length=1,max_length=4000)
    prevention: str = Field(min_length=1,max_length=4000)
    lessons: str = Field(min_length=1,max_length=4000)
