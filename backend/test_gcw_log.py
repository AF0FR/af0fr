import os
import unittest
from unittest.mock import patch
from uuid import uuid4

import psycopg
from fastapi import HTTPException, Response
from pydantic import ValidationError

from app.routes import gcw_log as log


class LogTests(unittest.TestCase):
    def test_validation(self):
        for frequency in ("", "0.000", "-1", "7 MHz", "7.1234567"):
            with self.assertRaises(ValidationError):
                log.StartNet(frequency=frequency)
        with self.assertRaises(ValidationError):
            log.StartNet(frequency="7.055", message="x" * 301)

    @unittest.skipUnless(os.getenv("GCW_TEST_URL"), "Requires disposable PostgreSQL")
    def test_publish(self):
        dsn = os.environ["GCW_TEST_URL"]
        schema = "test_" + uuid4().hex
        with psycopg.connect(dsn) as conn:
            conn.execute("create schema " + schema)

        def cleanup():
            with psycopg.connect(dsn) as conn:
                conn.execute("drop schema " + schema + " cascade")

        self.addCleanup(cleanup)
        self.enterContext(patch.object(log, "get_connection", lambda: psycopg.connect(
            dsn, options="-c search_path=" + schema)))
        log.initialize()
        offline = {"frequency": None, "message": "", "session": None}
        self.assertEqual(log.read_activity(Response()), offline)
        start = log.StartNet(frequency="7.055", message="Historical dispatch")
        live = log.publish(start)
        self.assertEqual(live["frequency"], "7.055")
        self.assertEqual(live["message"], start.message)
        self.assertEqual(log.read_activity(Response()), live)
        with self.assertRaises(HTTPException) as conflict:
            log.publish(start)
        self.assertEqual(conflict.exception.status_code, 409)
        end = log.EndNet(session=live["session"])
        self.assertEqual(log.publish(end), offline)
        self.assertEqual(log.publish(log.StartNet(frequency="3.55"))["message"], "")
        with self.assertRaises(HTTPException):
            log.publish(end)
        with log.get_connection() as conn:
            conn.execute("update gcw_activity set expires=now()-interval '1 minute'")
        self.assertEqual(log.read_activity(Response()), offline)
        self.assertEqual(log.publish(start)["message"], start.message)
