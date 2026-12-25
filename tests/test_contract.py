"""Contract tests for jellyfinsingle-adapter (cloud.lazycat.app.jellyfinsingle)."""

from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]


class AdapterContractTest(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        required = ['package.yml', 'lzc-manifest.yml', 'lzc-build.yml', 'lazycat-action.yml', 'icon.png']
        for rel in required:
            self.assertTrue((ROOT / rel).is_file(), f"missing {rel}")

    def test_package_and_action_config(self) -> None:
        pkg = yaml.safe_load((ROOT / "package.yml").read_text(encoding="utf-8"))
        self.assertEqual(pkg.get("package"), 'cloud.lazycat.app.jellyfinsingle')
        self.assertTrue(pkg.get("version"))

        cfg = yaml.safe_load((ROOT / "lazycat-action.yml").read_text(encoding="utf-8"))
        self.assertEqual(cfg.get("version"), 2)
        self.assertEqual(cfg["build"]["compat_check"], "strict")
        self.assertEqual(cfg["images"][0]["service"], 'jellyfin')
        self.assertEqual(cfg["images"][0]["delivery"]["mode"], "lazycat")
        self.assertFalse(cfg["stores"]["official"]["create_if_missing"])

    def test_manifest_upgrade_compatibility(self) -> None:
        mf = yaml.safe_load((ROOT / "lzc-manifest.yml").read_text(encoding="utf-8"))
        app = mf.get("application", {})
        self.assertEqual(app.get("subdomain"), 'jellyfinsingle')
        self.assertEqual(bool(app.get("multi_instance", False)), False)
        services = mf.get("services") or {}
        self.assertIn('jellyfin', services)
        self.assertEqual(services['jellyfin'].get("binds") or [], ['/lzcapp/var/config:/config', '/lzcapp/var/cache:/cache', '/lzcapp/run/mnt/media:/media/'])
        self.assertTrue(bool(app.get("gpu_accel")))
        self.assertTrue(bool(app.get("background_task")))
        self.assertIn("/", app.get("public_path") or [])
        self.assertTrue(len(app.get("injects") or []) >= 1)


if __name__ == "__main__":
    unittest.main()
