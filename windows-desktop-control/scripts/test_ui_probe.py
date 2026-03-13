import importlib.util
from pathlib import Path
from unittest import TestCase, mock


MODULE_PATH = Path(__file__).with_name('ui_probe.py')
spec = importlib.util.spec_from_file_location('ui_probe', MODULE_PATH)
ui_probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ui_probe)


class UIProbeTests(TestCase):
    def test_list_windows_returns_visible_titles(self):
        expected = [
            {"title": "微信"},
            {"title": "记事本"},
        ]
        with mock.patch.object(ui_probe, 'enumerate_visible_windows', return_value=expected):
            result = ui_probe.list_windows()

        self.assertTrue(result['ok'])
        self.assertEqual(result['windows'], expected)

    def test_find_window_title_contains_returns_match(self):
        windows = [
            {"title": "记事本"},
            {"title": "微信 - 文件传输助手"},
        ]
        with mock.patch.object(ui_probe, 'enumerate_visible_windows', return_value=windows):
            result = ui_probe.find_window_title_contains('文件传输助手')

        self.assertTrue(result['ok'])
        self.assertEqual(result['match']['title'], '微信 - 文件传输助手')

    def test_find_window_title_contains_returns_failure_when_missing(self):
        windows = [{"title": "记事本"}]
        with mock.patch.object(ui_probe, 'enumerate_visible_windows', return_value=windows):
            result = ui_probe.find_window_title_contains('文件传输助手')

        self.assertFalse(result['ok'])
        self.assertIsNone(result['match'])
