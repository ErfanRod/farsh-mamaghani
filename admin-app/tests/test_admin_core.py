import json
from pathlib import Path
import tempfile
import unittest

from core.data_manager import DataManager
from core.price_engine import (
    MODE_FIXED,
    MODE_MULTIPLIER,
    MODE_PERCENTAGE,
    apply_preview_to_products,
    build_bulk_preview,
    build_individual_preview,
    undo_last_adjustment,
)
from core.validator import validate_catalog


class TestAdminCore(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        root = Path(self.tmp_dir.name)
        self.products_dir = root / "products"
        self.images_dir = self.products_dir / "images"
        self.images_dir.mkdir(parents=True)
        self.json_path = self.products_dir / "carpets.json"

        self.seed = [
            {
                "id": "carpet-001",
                "name": "فرش الف",
                "image": "shared.jpg",
                "images": ["shared.jpg"],
                "price": 10000000,
                "currency": "TOMAN",
                "dimensions": "3 × 2 متر",
                "description": "توضیح الف",
                "category": "افشان",
                "is_active": True,
            },
            {
                "id": "carpet-002",
                "name": "فرش ب",
                "image": "shared.jpg",
                "images": ["shared.jpg", "only_b.jpg"],
                "price": 20000000,
                "currency": "TOMAN",
                "dimensions": "4 × 3 متر",
                "description": "توضیح ب",
                "category": "لچک ترنج",
                "is_active": True,
            },
        ]
        self.json_path.write_text(json.dumps(self.seed, ensure_ascii=False), encoding="utf-8")
        (self.images_dir / "shared.jpg").write_bytes(b"fakejpg")
        (self.images_dir / "only_b.jpg").write_bytes(b"fakejpg")

        self.manager = DataManager(app_base_dir=root / "admin-app")
        ok, _ = self.manager.set_json_path(self.json_path)
        self.assertTrue(ok)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_multiplier_decimal_accuracy(self):
        preview = build_bulk_preview(self.manager.products, MODE_MULTIPLIER, "1.1")
        self.assertEqual([r.new_price for r in preview.rows], [11000000, 22000000])
        self.assertEqual(preview.total_difference, 3000000)

    def test_fixed_amount_positive_and_negative(self):
        inc = build_bulk_preview(self.manager.products, MODE_FIXED, "1000000")
        self.assertEqual([r.new_price for r in inc.rows], [11000000, 21000000])

        dec = build_bulk_preview(self.manager.products, MODE_FIXED, "-5000000")
        self.assertEqual([r.new_price for r in dec.rows], [5000000, 15000000])

    def test_percentage_adjustment_and_negative_rejection(self):
        inc = build_bulk_preview(self.manager.products, MODE_PERCENTAGE, "10")
        self.assertEqual([r.new_price for r in inc.rows], [11000000, 22000000])

        dec = build_bulk_preview(self.manager.products, MODE_PERCENTAGE, "-15")
        self.assertEqual([r.new_price for r in dec.rows], [8500000, 17000000])

        with self.assertRaises(ValueError):
            build_bulk_preview(self.manager.products, MODE_FIXED, "-15000000")

    def test_surgical_undo_preserves_unrelated_edits(self):
        preview = build_bulk_preview(self.manager.products, MODE_MULTIPLIER, "1.2")
        entry = apply_preview_to_products(self.manager.products, preview)
        self.manager.append_price_history(entry)
        self.assertEqual(self.manager.products[0]["price"], 12000000)

        # Simulate unrelated edit AFTER price adjustment
        self.manager.products[0]["name"] = "فرش الف ویرایش‌شده"

        undone, count, missing = undo_last_adjustment(self.manager.products, self.manager.price_history)
        self.assertIsNotNone(undone)
        self.assertEqual(count, 2)
        self.assertEqual(missing, [])
        self.assertEqual(self.manager.products[0]["price"], 10000000)
        # Unrelated edit MUST remain intact
        self.assertEqual(self.manager.products[0]["name"], "فرش الف ویرایش‌شده")

    def test_individual_price_change(self):
        preview = build_individual_preview(self.manager.products[0], "15500000")
        entry = apply_preview_to_products(self.manager.products, preview)
        self.assertEqual(self.manager.products[0]["price"], 15500000)
        self.assertEqual(entry["previous_prices"]["carpet-001"], 10000000)

    def test_image_reference_safety_on_delete(self):
        ok, _ = self.manager.delete_product("carpet-002", delete_unused_images=True)
        self.assertTrue(ok)
        # shared.jpg is still used by carpet-001 -> MUST NOT be deleted
        self.assertTrue((self.images_dir / "shared.jpg").exists())
        # only_b.jpg was exclusive to carpet-002 -> safely deleted
        self.assertFalse((self.images_dir / "only_b.jpg").exists())

    def test_backup_validation_and_restore(self):
        backup_file = Path(self.tmp_dir.name) / "export.json"
        ok, _ = self.manager.export_backup(backup_file)
        self.assertTrue(ok)

        self.manager.products[0]["price"] = 99999999
        self.manager.save_products()

        ok_restore, _ = self.manager.restore_from_backup(backup_file)
        self.assertTrue(ok_restore)
        self.assertEqual(self.manager.products[0]["price"], 10000000)

    def test_invalid_json_rejected(self):
        valid, errors = validate_catalog([{"id": "carpet-001", "name": "", "price": -50}])
        self.assertFalse(valid)
        self.assertGreater(len(errors), 0)


if __name__ == "__main__":
    unittest.main()