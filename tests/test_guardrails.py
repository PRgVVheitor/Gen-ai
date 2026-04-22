import unittest

from src.ecommerce_agent.guardrails import ensure_limit, validate_read_only_sql


class GuardrailsTests(unittest.TestCase):
    def test_accepts_select(self) -> None:
        sql = validate_read_only_sql("SELECT * FROM fat_pedidos")
        self.assertEqual(sql, "SELECT * FROM fat_pedidos")

    def test_accepts_with(self) -> None:
        sql = validate_read_only_sql(
            "WITH base AS (SELECT 1 AS id) SELECT id FROM base"
        )
        self.assertIn("WITH base", sql)

    def test_blocks_update(self) -> None:
        with self.assertRaises(ValueError):
            validate_read_only_sql("UPDATE fat_pedidos SET pedido_status = 'x'")

    def test_blocks_multiple_statements(self) -> None:
        with self.assertRaises(ValueError):
            validate_read_only_sql("SELECT * FROM fat_pedidos; DELETE FROM fat_pedidos")

    def test_adds_limit(self) -> None:
        sql = ensure_limit("SELECT * FROM fat_pedidos", 100)
        self.assertEqual(sql, "SELECT * FROM fat_pedidos LIMIT 100")


if __name__ == "__main__":
    unittest.main()
