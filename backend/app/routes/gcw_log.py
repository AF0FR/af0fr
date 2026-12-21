import os
import re
import secrets
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field, HttpUrl, field_validator
from psycopg.types.json import Jsonb

from app.db import get_connection

router = APIRouter(prefix="/gateway-cw/log", tags=["Gateway CW"])


def initialize():
    with get_connection() as conn:
        conn.execute("""
            create table if not exists gcw_log (
                started timestamptz not null,
                band text not null,
                entry jsonb not null,
                primary key (started, band)
            )
        """)


class Entry(BaseModel):
    started: datetime
    kind: Literal["Net", "Roundtable", "Special event"]
    band: str = Field(pattern=r"^[1-9][0-9]{0,2}m$")
    control: str = Field(pattern=r"^[A-Z0-9/]{3,16}$")
    stations: list[str] = Field(max_length=500)
    message: str = Field(default="", max_length=300, pattern=r"^[A-Z0-9 ]*$")
    context: str = Field(default="", max_length=600)
    source: HttpUrl | None = None

    @field_validator("started")
    @classmethod
    def past(cls, value):
        if value.tzinfo is None or value > datetime.now(timezone.utc):
            raise ValueError("Use a past time with time zone")
        return value.astimezone(timezone.utc)

    @field_validator("stations")
    @classmethod
    def check_stations(cls, values):
        calls = set()
        for line in values:
            call = line.split(" ")[0]
            if not re.fullmatch(r"(?=[A-Z0-9/]*[0-9])(?=[A-Z0-9/]*[A-Z])[A-Z0-9/]{3,16}(?: [A-Z]{2})?", line) or call in calls:
                raise ValueError("Use one unique call and optional state per line")
            calls.add(call)
        return values


@router.get("")
def archive():
    with get_connection() as conn:
        return [row[0] for row in conn.execute("select entry from gcw_log order by started desc")]


@router.post("", status_code=201)
def publish(entry: Entry, authorization: str = Header(default="")):
    key = os.getenv("GCW_LOG_KEY", "").strip()
    if not key or not secrets.compare_digest(authorization.encode(), ("Bearer " + key).encode()):
        raise HTTPException(403, "Publishing requires the net control key")
    if entry.message.strip() and (not entry.context.strip() or not entry.source):
        raise HTTPException(422, "Include context and a source for each message")
    with get_connection() as conn:
        result = conn.execute("""
            insert into gcw_log values (%s, %s, %s)
            on conflict do nothing returning entry
        """, (entry.started, entry.band, Jsonb(entry.model_dump(mode="json")))).fetchone()
        if not result:
            raise HTTPException(409, "That band and time are already logged")
        return result[0]
