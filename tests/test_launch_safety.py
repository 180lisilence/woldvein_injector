"""启动游戏命令行安全回归：AppID 白名单校验，杜绝命令注入。"""
import os
import sys
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


class TestLaunchSafety(unittest.TestCase):
    def setUp(self):
        from injector_core.injector import launch_game
        self.launch = launch_game

    def test_non_numeric_appid_rejected(self):
        """含 shell 元字符 / 非数字 / 空值的 AppID 必须被拒绝，且不触达启动器。"""
        called = []
        orig_startfile = os.startfile
        os.startfile = lambda url: called.append(url)
        try:
            for bad in [
                "2656540&calc", "2656540;whoami", "2656540|dir",
                "abc 123", "", None, "../x", "2656540`id`",
            ]:
                self.assertFalse(self.launch(bad), f"应拒绝非法 AppID: {bad!r}")
        finally:
            os.startfile = orig_startfile
        self.assertEqual(called, [], "非法 AppID 不得触达启动器")

    def test_valid_appid_invokes_startfile(self):
        """合法数字 AppID 才走系统启动协议。"""
        called = {}
        orig_startfile = os.startfile
        os.startfile = lambda url: called.update(url=url)
        try:
            self.assertTrue(self.launch("2656540"))
        finally:
            os.startfile = orig_startfile
        self.assertEqual(called.get("url"), "steam://run/2656540")


if __name__ == "__main__":
    unittest.main()
