import unittest

from index import app, warehouses


class TestWarehouseInterface(unittest.TestCase):
    def setUp(self):
        warehouses.clear()
        app.config["TESTING"] = True
        self.client = app.test_client()

    def create_warehouse(self, name, volume):
        return self.client.post(
            "/",
            data={"name": name, "volume": volume},
            follow_redirects=True,
        )

    def test_creates_and_lists_multiple_warehouses(self):
        response = self.create_warehouse("Dry goods", "10")
        self.assertEqual(response.status_code, 200)
        response = self.create_warehouse("Cold storage", "25")

        self.assertIn(b"Dry goods", response.data)
        self.assertIn(b"Cold storage", response.data)
        self.assertIn(b"Volume: 10.0", response.data)
        self.assertIn(b"Current balance: 0", response.data)

    def test_adds_and_removes_items_from_selected_warehouse(self):
        self.create_warehouse("Small", "10")
        self.create_warehouse("Large", "20")

        response = self.client.post(
            "/warehouses/2/add",
            data={"amount": "12"},
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(warehouses[1]["stock"].saldo, 0)
        self.assertEqual(warehouses[2]["stock"].saldo, 12)

        response = self.client.post(
            "/warehouses/2/remove",
            data={"amount": "5"},
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(warehouses[2]["stock"].saldo, 7)
        self.assertIn(b"Current balance: 7.0", response.data)

    def test_rejects_invalid_warehouse_details_and_amounts(self):
        response = self.create_warehouse(" ", "10")
        self.assertEqual(response.status_code, 400)
        response = self.create_warehouse("Invalid volume", "nan")
        self.assertEqual(response.status_code, 400)

        self.create_warehouse("Valid", "10")
        response = self.client.post(
            "/warehouses/1/add",
            data={"amount": "-1"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(warehouses[1]["stock"].saldo, 0)

    def test_returns_not_found_for_unknown_warehouse(self):
        response = self.client.post("/warehouses/99/add", data={"amount": "1"})

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
