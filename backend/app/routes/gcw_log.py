"""Public Gateway CW net status. Contact logging stays in NetLogger."""
from datetime import datetime

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.db import get_connection

router = APIRouter(prefix="/gateway-cw/activity", tags=["Gateway CW"])


def initialize():
    with get_connection() as conn:
        conn.execute("""
            create table if not exists gcw_activity (
                singleton boolean primary key default true check (singleton),
                activity text,
                expires timestamptz,
                message text not null default ''
            );
            alter table gcw_activity add column if not exists frequency text;
            insert into gcw_activity (singleton) values (true) on conflict do nothing
        """)


class StartNet(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    frequency: str = Field(pattern=r"^[0-9]{1,5}(\.[0-9]{1,6})?$")
    message: str = Field(default="", max_length=300)

    @field_validator("frequency")
    @classmethod
    def positive(cls, value):
        if float(value) <= 0:
            raise ValueError("Enter a positive frequency in MHz")
        return value


class EndNet(BaseModel):
    model_config = ConfigDict(extra="forbid")
    session: datetime


def current(conn):
    row = conn.execute("""
        select frequency, message, expires from gcw_activity
        where expires > now() and frequency is not null
    """).fetchone()
    frequency, message, session = row or (None, "", None)
    return {"frequency": frequency, "message": message, "session": session}


@router.get("")
def read_activity(response: Response):
    response.headers["Cache-Control"] = "no-store"
    with get_connection() as conn:
        return current(conn)


@router.put("")
def publish(update: StartNet | EndNet):
    with get_connection() as conn:
        if isinstance(update, StartNet):
            result = conn.execute("""
                update gcw_activity set frequency=%s, message=%s, activity=null,
                    expires=now() + interval '2 hours'
                where frequency is null or expires is null or expires <= now()
            """, (update.frequency, update.message))
        else:
            # The public expiry timestamp identifies the session the visitor saw.
            result = conn.execute("""
                update gcw_activity set frequency=null, message='', expires=null, activity=null
                where expires=%s
            """, (update.session,))
        if not result.rowcount:
            raise HTTPException(409, "Net status has changed")
        return current(conn)
