"""Run with python -m unittest test_lab in the combined lab."""
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
import orders
import assistant
import routing


class DemoTests(unittest.TestCase):
    def test_batch(self):
        with tempfile.TemporaryDirectory() as directory:
            client = TestClient(orders.create_app(str(Path(directory) / "test.sqlite")))
            rows = []
            for number, (basket, charge, status) in enumerate([
                (50000, 4000, "paid"), (49900, 4000, "paid"),
                (35000, 0, "paid"), (25000, 4000, "cancelled")
            ]):
                rows.append(dict(order_id=str(number), subtotal_paise=basket,
                                 delivery_paise=charge, status=status))
            def post(item):
                return client.post("/webhook/orders", json=item)
            fees = [post(item).json()["difference_paise"] for item in rows]
            self.assertEqual(fees, [4000, 0, -4000, 4000])
            self.assertTrue(post(rows[0]).json()["duplicate"])
            self.assertEqual(post(dict(rows[0], delivery_paise=0)).status_code, 409)

    def test_enquiry_review(self):
        client = TestClient(routing.app)
        for text, queue in [("Please track my order", "delivery"),
                            ("I want a refund and a bulk discount", "human_review")]:
            result = client.post("/enquiries", json={"message": text}).json()
            self.assertEqual(result["queue"], queue)
            self.assertTrue(result["requires_approval"])

    def test_total_price(self):
        for basket, amount in [("1 indigo scarf and 1 canvas tote", "₹1,050"),
                               ("1 tote", "₹490"), ("2 totes", "₹900")]:
            result = assistant.answer(f"What is the total price of {basket}?")
            self.assertEqual(result["answer"], amount + " including delivery")
            self.assertIn("P01", result["source"]["ids"])
        self.assertIsNone(assistant.answer("Total price of 2 totes and a hat")["source"])

    def test_sources(self):
        client = TestClient(assistant.app)
        for text, expected in [("What is the delivery fee?", "P01"),
                               ("How do I wash my scarf?", "S03"),
                               ("Is there a warranty?", None)]:
            source = client.post("/ask", json={"question": text}).json()["source"]
            self.assertEqual(source and source["id"], expected)
