"""عينة محلية لعقد الحجز وإعادة التسليم باستخدام وجهة اصطناعية."""

import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Event


class Workflow:
    def __init__(self, database, deliver, reconcile, limit=2):
        self.database = database
        self.deliver = deliver
        self.reconcile = reconcile
        self.limit = limit
        with closing(sqlite3.connect(database, isolation_level=None)) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS receipt (id PRIMARY KEY, value, state, attempts)"
            )

    def handle(self, event_id, value):
        if not event_id or not isinstance(value, str) or not value:
            return "invalid"
        with closing(sqlite3.connect(self.database)) as db:
            with db:
                db.execute("BEGIN IMMEDIATE")
                prior = db.execute(
                    "SELECT value, state, attempts FROM receipt WHERE id = ?",
                    (event_id,),
                ).fetchone()
                if prior is None:
                    db.execute(
                        "INSERT INTO receipt VALUES (?, ?, 'in-flight', 1)",
                        (event_id, value),
                    )
                else:
                    saved_value, state, attempts = prior
                    if saved_value != value:
                        return "conflict"
                    if state == "unknown":
                        return self.resolve(db, event_id)
                    if state != "retryable":
                        return state
                    if attempts >= self.limit:
                        return "exhausted"
                    db.execute(
                        "UPDATE receipt SET state = 'in-flight', attempts = attempts + 1 "
                        "WHERE id = ?",
                        (event_id,),
                    )

            try:
                self.deliver(event_id, value)
            except TimeoutError:
                state = "unknown"
            except ConnectionRefusedError:
                state = "retryable"
            else:
                state = "done"
            with db:
                db.execute("UPDATE receipt SET state = ? WHERE id = ?", (state, event_id))
            return state

    def resolve(self, db, event_id):
        if not self.reconcile(event_id):
            return "unknown"
        db.execute("UPDATE receipt SET state = 'done' WHERE id = ?", (event_id,))
        return "done"


class WorkflowExamples(unittest.TestCase):
    def setUp(self):
        self.directory = self.enterContext(tempfile.TemporaryDirectory())
        self.effects = {}
        self.calls = []
        self.database = Path(self.directory) / "receipt.sqlite3"
        self.workflow = Workflow(self.database, self.record, self.effects.__contains__)

    def record(self, event_id, value):
        self.calls.append(event_id)
        self.effects[event_id] = value

    def test_concurrent_and_sequential_duplicate(self):
        entered, release = Event(), Event()

        def wait_then_record(event_id, value):
            entered.set()
            if not release.wait(5):
                raise AssertionError("لم ينته التسليم المتزامن في المهلة.")
            self.record(event_id, value)

        self.workflow.deliver = wait_then_record
        with ThreadPoolExecutor(max_workers=1) as executor:
            first = executor.submit(self.workflow.handle, "order-1", "blue")
            try:
                self.assertTrue(entered.wait(5))
                self.assertEqual(self.workflow.handle("order-1", "blue"), "in-flight")
            finally:
                release.set()
            self.assertEqual(first.result(timeout=5), "done")
        self.assertEqual(self.workflow.handle("order-1", "blue"), "done")
        self.assertEqual(self.calls, ["order-1"])

    def test_conflicting_duplicate(self):
        self.assertEqual(self.workflow.handle("order-2", "blue"), "done")
        self.assertEqual(self.workflow.handle("order-2", "red"), "conflict")
        self.assertEqual(self.calls, ["order-2"])
        self.assertEqual(self.effects["order-2"], "blue")

    def test_reconcile_timeout_after_effect(self):
        def record_then_timeout(event_id, value):
            self.record(event_id, value)
            raise TimeoutError()

        self.workflow.deliver = record_then_timeout
        self.assertEqual(self.workflow.handle("order-3", "blue"), "unknown")
        resumed = Workflow(self.database, self.record, self.effects.__contains__)
        self.assertEqual(resumed.handle("order-3", "blue"), "done")
        self.assertEqual(self.calls, ["order-3"])

    def test_skip_retry_when_effect_cannot_be_reconciled(self):
        def timeout(event_id, _value):
            self.calls.append(event_id)
            raise TimeoutError()

        self.workflow.deliver = timeout
        self.assertEqual(self.workflow.handle("order-4", "blue"), "unknown")
        self.assertEqual(self.workflow.handle("order-4", "blue"), "unknown")
        self.assertEqual(self.calls, ["order-4"])

    def test_absent_lookup_does_not_authorize_retry_after_timeout(self):
        def defer_effect(event_id, _value):
            self.calls.append(event_id)
            raise TimeoutError()

        self.workflow.deliver = defer_effect
        self.assertEqual(self.workflow.handle("order-7", "blue"), "unknown")
        self.assertEqual(self.workflow.handle("order-7", "blue"), "unknown")
        self.assertEqual(self.effects, {})
        self.effects["order-7"] = "blue"
        self.assertEqual(self.workflow.handle("order-7", "blue"), "done")
        self.assertEqual(self.calls, ["order-7"])

    def test_reject_invalid_input_before_claim_and_effect(self):
        self.assertEqual(self.workflow.handle("order-5", None), "invalid")
        self.assertEqual(self.calls, [])
        self.assertEqual(self.workflow.handle("order-5", "blue"), "done")

    def test_stop_after_retry_limit(self):
        def refuse(event_id, _value):
            self.calls.append(event_id)
            raise ConnectionRefusedError()

        self.workflow.deliver = refuse
        self.assertEqual(self.workflow.handle("order-6", "blue"), "retryable")
        self.assertEqual(self.workflow.handle("order-6", "blue"), "retryable")
        self.assertEqual(self.workflow.handle("order-6", "blue"), "exhausted")
        self.assertEqual(self.calls, ["order-6", "order-6"])
        self.assertEqual(self.effects, {})


if __name__ == "__main__":
    unittest.main(verbosity=2)
