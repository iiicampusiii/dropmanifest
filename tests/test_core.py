import unittest

from dropmanifest.core import (
    MARKER_ID,
    REASON_BUDGET,
    REASON_EMPTY,
    REASON_LIMIT,
    DropManifestError,
    Item,
    assemble,
    exit_code,
)


class AdmissionTests(unittest.TestCase):
    def test_complete_when_everything_fits(self):
        payload, manifest = assemble([Item("a", "hello"), Item("b", "world")], budget_bytes=1000)
        self.assertTrue(manifest.complete)
        self.assertEqual(payload, "hello\n\nworld")
        self.assertEqual(manifest.used_bytes, len("hello\n\nworld".encode("utf-8")))
        self.assertEqual(exit_code(manifest), 0)

    def test_elision_is_recorded_with_reason_and_bytes(self):
        payload, manifest = assemble([Item("big", "x" * 100), Item("small", "ok")], budget_bytes=20)
        self.assertFalse(manifest.complete)
        self.assertEqual([e.id for e in manifest.elided], ["big"])
        self.assertEqual(manifest.elided[0].reason, REASON_BUDGET)
        self.assertEqual(manifest.elided[0].bytes, 100)
        self.assertEqual([row["id"] for row in manifest.included], ["small"])
        self.assertEqual(exit_code(manifest), 4)

    def test_allow_elide_returns_3(self):
        _, manifest = assemble([Item("big", "x" * 100)], budget_bytes=10)
        self.assertEqual(exit_code(manifest, allow_elide=True), 3)

    def test_bytes_not_chars(self):
        _, manifest = assemble([Item("u", "éééé")], budget_bytes=5)  # 8 bytes in UTF-8
        self.assertFalse(manifest.complete)
        self.assertEqual(manifest.elided[0].bytes, 8)

    def test_single_item_larger_than_budget_is_elided(self):
        payload, manifest = assemble([Item("only", "0123456789")], budget_bytes=5)
        self.assertEqual(payload, "")
        self.assertEqual(manifest.used_bytes, 0)
        self.assertEqual(manifest.elided[0].reason, REASON_BUDGET)
        self.assertEqual(manifest.elided[0].bytes, 10)

    def test_max_item_bytes(self):
        _, manifest = assemble(
            [Item("a", "12345"), Item("b", "ok")], budget_bytes=100, max_item_bytes=4
        )
        self.assertEqual([e.id for e in manifest.elided], ["a"])
        self.assertEqual(manifest.elided[0].reason, REASON_LIMIT)

    def test_empty_item_is_elided(self):
        _, manifest = assemble([Item("e", ""), Item("f", "x")], budget_bytes=100)
        self.assertEqual([e.id for e in manifest.elided], ["e"])
        self.assertEqual(manifest.elided[0].reason, REASON_EMPTY)
        self.assertEqual(manifest.elided[0].bytes, 0)
        self.assertFalse(manifest.complete)

    def test_exact_budget_is_complete(self):
        payload, manifest = assemble([Item("a", "abcde"), Item("b", "f")], budget_bytes=8)
        self.assertTrue(manifest.complete)
        self.assertEqual(manifest.used_bytes, 8)
        self.assertEqual(payload, "abcde\n\nf")

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(DropManifestError):
            assemble([Item("a", "x"), Item("a", "y")], budget_bytes=100)

    def test_invalid_budget(self):
        for bad in (0, -1, True, 1.5, "10"):
            with self.subTest(budget=bad):
                with self.assertRaises(DropManifestError):
                    assemble([Item("a", "x")], budget_bytes=bad)

    def test_invalid_max_item(self):
        for bad in (0, -2, True):
            with self.subTest(max_item=bad):
                with self.assertRaises(DropManifestError):
                    assemble([Item("a", "x")], budget_bytes=100, max_item_bytes=bad)

    def test_determinism(self):
        items = [Item("a", "hello"), Item("b", "world"), Item("c", "third")]
        first_payload, first = assemble(items, budget_bytes=12)
        second_payload, second = assemble(items, budget_bytes=12)
        self.assertEqual(first_payload, second_payload)
        self.assertEqual(first.to_dict(), second.to_dict())

    def test_input_not_mutated(self):
        items = [Item("a", "hello"), Item("b", "world")]
        snapshot = [(i.id, i.text, i.priority) for i in items]
        assemble(items, budget_bytes=5)
        self.assertEqual([(i.id, i.text, i.priority) for i in items], snapshot)

    def test_elided_text_never_appears_in_payload(self):
        payload, _ = assemble([Item("big", "SECRETMARKER" + "z" * 90)], budget_bytes=10)
        self.assertNotIn("SECRETMARKER", payload)

    def test_accounting_invariant(self):
        items = [Item("a", "hello"), Item("b", "world!!"), Item("c", "x" * 30), Item("d", "")]
        payload, manifest = assemble(items, budget_bytes=40)
        self.assertEqual(manifest.used_bytes, len(payload.encode("utf-8")))
        self.assertLessEqual(manifest.used_bytes, 40)
        self.assertIn("c", [e.id for e in manifest.elided])

    def test_priority_orders_admission(self):
        payload, manifest = assemble(
            [Item("low", "0123456789", priority=0), Item("high", "ABCDEFGHIJ", priority=10)],
            budget_bytes=12,
        )
        self.assertEqual([row["id"] for row in manifest.included], ["high"])
        self.assertEqual(manifest.elided[0].id, "low")


class MarkerTests(unittest.TestCase):
    def test_marker_lists_elided_ids_and_bytes(self):
        payload, manifest = assemble(
            [
                Item("one", "1234567890"),
                Item("two", "abcdefghij"),
                Item("keep", "k"),
            ],
            budget_bytes=200,
            max_item_bytes=5,
            marker=True,
        )
        self.assertFalse(manifest.complete)
        self.assertIsNotNone(manifest.marker)
        self.assertIn("one", manifest.marker)
        self.assertIn("two", manifest.marker)
        self.assertIn("20 bytes omitted", manifest.marker)
        self.assertIn(MARKER_ID, [row["id"] for row in manifest.included])
        self.assertLessEqual(manifest.used_bytes, 200)

    def test_marker_omitted_when_no_budget(self):
        _, manifest = assemble([Item("big", "x" * 50)], budget_bytes=10, marker=True)
        self.assertIsNone(manifest.marker)
        self.assertEqual(manifest.used_bytes, 0)

    def test_marker_counts_toward_budget(self):
        _, manifest = assemble(
            [Item("keep", "k"), Item("big", "y" * 200)],
            budget_bytes=30,
            marker=True,
        )
        if manifest.marker is not None:
            self.assertLessEqual(manifest.used_bytes, 30)
            self.assertIn(MARKER_ID, [row["id"] for row in manifest.included])
        else:
            self.assertNotIn(MARKER_ID, [row["id"] for row in manifest.included])


if __name__ == "__main__":
    unittest.main()