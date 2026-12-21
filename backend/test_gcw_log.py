import os
import unittest
from unittest.mock import patch
from uuid import uuid4

import psycopg
from fastapi import HTTPException
from pydantic import ValidationError

from app.routes import gcw_log as log


class LogTests(unittest.TestCase):
    def setUp(self):
        self.data = dict(started="2026-01-01T01:00:00Z", band="40m", kind="Net",
                         control="AF0FR", stations=["W9ABC IL"], message="TEST",
                         context="Practice", source="https://example.org")

    def test_validation(self):
        for bad in (dict(stations=["W9ABC MO", "W9ABC"]), dict(stations=["name@email.org"]),
                    dict(source="javascript:alert(1)"), dict(started="2099-01-01T00:00:00Z")):
            with self.assertRaises(ValidationError):
                log.Entry(**(self.data | bad))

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
        self.enterContext(patch.dict(os.environ, GCW_LOG_KEY="test"))
        log.initialize()
        entry = log.Entry(**self.data)
        with self.assertRaises(HTTPException) as denied:
            log.publish(entry, "Bearer wrong")
        self.assertEqual(denied.exception.status_code, 403)
        self.assertEqual(log.archive(), [])
        published = log.publish(entry, "Bearer test")
        self.assertEqual(log.archive(), [published])
        with self.assertRaises(HTTPException) as duplicate:
            log.publish(entry, "Bearer test")
        self.assertEqual(duplicate.exception.status_code, 409)
