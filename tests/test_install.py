"""在独立的模拟主目录中测试安装器，不改真实用户配置。"""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]


class InstallTest(unittest.TestCase):
    def setUp(self):
        space = tempfile.TemporaryDirectory()
        self.addCleanup(space.cleanup)
        self.home = Path(space.name)
        self.src = self.home / "test source"
        self.src.mkdir()
        for name in ("config.toml", "focus.config.toml", "install.py"):
            shutil.copyfile(REPO / name, self.src / name)
        self.target = self.home / "user config"
        self.main = self.target / "config.toml"
        self.focus = self.target / "focus.config.toml"
        self.env = dict(os.environ, HOME=str(self.home), CODEX_HOME=str(self.target))
        # 单元测试不依赖 Codex 登录或远端模型。
        self.env["PATH"] = str(self.home / "empty-bin")

    def run_cli(self, *flags, ok=True):
        result = subprocess.run(
            [sys.executable, str(self.src / "install.py"), *flags],
            cwd=self.home, env=self.env, capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)

    def test_dry_run(self):
        self.run_cli()
        self.run_cli("--check", "--focus")
        self.assertFalse(self.target.exists())

    def test_fresh_install_then_repeat(self):
        self.run_cli("--install")
        self.assertFalse(self.focus.exists())
        stat = self.main.stat()
        self.assertEqual(self.main.read_bytes(), (REPO / "config.toml").read_bytes())
        if os.name == "posix":
            self.assertEqual(stat.st_mode & 0o777, 0o600)
        self.run_cli("--install", "--focus")
        self.assertEqual(self.main.stat().st_mtime_ns, stat.st_mtime_ns)
        self.assertEqual(self.focus.read_bytes(), (REPO / "focus.config.toml").read_bytes())

    def test_empty_config_and_home_fallback(self):
        del self.env["CODEX_HOME"]
        cfg = self.home / ".codex" / "config.toml"
        cfg.parent.mkdir()
        cfg.write_bytes(b"  \n")
        self.run_cli("--install")
        self.assertEqual(cfg.read_bytes(), (REPO / "config.toml").read_bytes())

    def test_any_conflict_preserves_all_files(self):
        self.target.mkdir()
        self.focus.write_text("# keep\n", encoding="utf-8")
        self.run_cli("--install", "--focus", ok=False)
        self.assertFalse(self.main.exists())
        self.assertEqual(self.focus.read_text(encoding="utf-8"), "# keep\n")
        self.main.write_text('model = "custom"\n', encoding="utf-8")
        self.run_cli("--install", ok=False)
        self.assertEqual(self.main.read_text(encoding="utf-8"), 'model = "custom"\n')

    @unittest.skipUnless(os.name == "posix", "POSIX symlink")
    def test_symlink_not_followed(self):
        self.target.mkdir()
        self.main.symlink_to(self.home / "other.toml")
        self.run_cli("--install", ok=False)
        self.assertTrue(self.main.is_symlink())
        self.assertFalse((self.home / "other.toml").exists())

    def test_invalid_toml_not_installed(self):
        (self.src / "config.toml").write_text("model = [", encoding="utf-8")
        self.run_cli("--install", ok=False)
        self.assertFalse(self.main.exists())

    def test_model_value_is_read_from_source(self):
        # 修改样本后，安装器不应再写回原有的模型名。
        sample = b'model = "next-example"\n'
        (self.src / "config.toml").write_bytes(sample)
        self.run_cli("--install")
        self.assertEqual(self.main.read_bytes(), sample)


if __name__ == "__main__":
    unittest.main()
