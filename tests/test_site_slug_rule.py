# -*- coding: utf-8 -*-
import unittest
import sys
import os
import shutil
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
WP_VAULT_DIR = ROOT_DIR / "WP_Vault_Manager"
if str(WP_VAULT_DIR) not in sys.path:
    sys.path.insert(0, str(WP_VAULT_DIR))

from engine.backup_engine import BackupEngine, BACKUPS_DIR


class TestSiteSlugRule(unittest.TestCase):
    """Test suite per la regola di generazione automatica cartella sito al primo backup."""

    def setUp(self):
        self.engine = BackupEngine()

    def test_slug_generation_standard_domain(self):
        slug = self.engine.get_site_slug({"url": "https://www.nuovosito.it"})
        self.assertEqual(slug, "nuovosito_it")

    def test_slug_generation_with_subfolder(self):
        slug = self.engine.get_site_slug({"url": "https://www.example-school.org/campus/"})
        self.assertEqual(slug, "example_school_org_campus")

    def test_slug_generation_agency(self):
        slug = self.engine.get_site_slug({"url": "https://example-agency.com"})
        self.assertEqual(slug, "example_agency_com")

    def test_slug_generation_complex_url(self):
        slug = self.engine.get_site_slug({"url": "http://sub.dominio-test.org:8080/app/?param=1#anchor"})
        self.assertEqual(slug, "sub_dominio_test_org_app")

    def test_first_backup_auto_creates_folder(self):
        test_site = {
            "id": "site_unit_test_auto",
            "name": "Test Portale Auto",
            "url": "https://www.test-portale-auto.com/suite"
        }
        slug = self.engine.get_site_slug(test_site)
        self.assertEqual(slug, "test_portale_auto_com_suite")

        target_dir, returned_slug = self.engine.get_site_backup_dir(test_site)
        self.assertEqual(returned_slug, slug)
        self.assertTrue(os.path.exists(target_dir), "La cartella deve essere creata automaticamente")

        # Cleanup test folder
        shutil.rmtree(target_dir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
