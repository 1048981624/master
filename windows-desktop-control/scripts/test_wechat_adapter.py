import importlib.util
from pathlib import Path
from unittest import TestCase, mock


MODULE_PATH = Path(__file__).with_name('wechat_adapter.py')
spec = importlib.util.spec_from_file_location('wechat_adapter', MODULE_PATH)
wechat_adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wechat_adapter)


class WeChatAdapterTests(TestCase):
    def test_send_by_name_uses_existing_window_when_found(self):
        with mock.patch.object(wechat_adapter, 'find_windows_by_title', return_value=[{'handle': 123, 'title': '文件传输助手'}]):
            with mock.patch.object(wechat_adapter, 'send_text_to_window', return_value={'ok': True, 'handle': 123}) as send_mock:
                result = wechat_adapter.send_by_name('文件传输助手', '你好')

        self.assertTrue(result['ok'])
        send_mock.assert_called_once_with(123, '你好')

    def test_send_by_name_returns_not_found_when_missing(self):
        with mock.patch.object(wechat_adapter, 'find_windows_by_title', return_value=[]):
            result = wechat_adapter.send_by_name('不存在', '你好')

        self.assertFalse(result['ok'])
        self.assertEqual(result['reason'], 'chat-window-not-found')

    def test_send_current_uses_foreground_window(self):
        with mock.patch.object(wechat_adapter, 'get_foreground_window', return_value={'handle': 456, 'title': '文件传输助手'}):
            with mock.patch.object(wechat_adapter, 'send_text_to_window', return_value={'ok': True, 'handle': 456}) as send_mock:
                result = wechat_adapter.send_current('你好')

        self.assertTrue(result['ok'])
        send_mock.assert_called_once_with(456, '你好')

    def test_send_current_rejects_non_wechat_window(self):
        with mock.patch.object(wechat_adapter, 'get_foreground_window', return_value={'handle': 789, 'title': '记事本'}):
            result = wechat_adapter.send_current('你好')

        self.assertFalse(result['ok'])
        self.assertEqual(result['reason'], 'foreground-not-wechat')
