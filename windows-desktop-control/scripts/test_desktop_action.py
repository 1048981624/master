import importlib.util
from pathlib import Path
from unittest import TestCase, mock


MODULE_PATH = Path(__file__).with_name('desktop_action.py')
spec = importlib.util.spec_from_file_location('desktop_action', MODULE_PATH)
desktop_action = importlib.util.module_from_spec(spec)
spec.loader.exec_module(desktop_action)


class DesktopActionTests(TestCase):
    def test_activate_and_search_runs_expected_steps(self):
        calls = []

        def fake_run(command):
            calls.append(command)
            return {"ok": True}

        with mock.patch.object(desktop_action, 'run_command', side_effect=fake_run):
            result = desktop_action.activate_and_search('微信', '文件传输助手')

        self.assertTrue(result['ok'])
        self.assertIn('window_control.ps1', calls[0][4])
        self.assertIn('-Action', calls[0])
        self.assertIn('activate', calls[0])
        self.assertIn('-Title', calls[0])
        self.assertIn('input_control.ps1', calls[1][4])
        self.assertIn('press', calls[1])
        self.assertIn('^f', calls[1])
        self.assertIn('input_control.ps1', calls[2][4])
        self.assertIn('type', calls[2])
        self.assertIn('文件传输助手', calls[2])

    def test_activate_and_verify_calls_verifier(self):
        calls = []

        def fake_run(command):
            calls.append(command)
            return {"ok": True}

        with mock.patch.object(desktop_action, 'run_command', side_effect=fake_run):
            result = desktop_action.activate_and_verify('微信', '微信')

        self.assertTrue(result['ok'])
        self.assertIn('window_control.ps1', calls[0][4])
        self.assertIn('verify_state.py', calls[1][1])

    def test_open_wechat_file_transfer_runs_search_then_verify(self):
        with mock.patch.object(desktop_action, 'activate_and_search', return_value={'ok': True, 'step': 'search'}) as search_mock:
            with mock.patch.object(desktop_action, 'capture_screenshot', return_value={'ok': True, 'path': 'C:/tmp/wechat.png'}) as shot_mock:
                with mock.patch.object(desktop_action, 'verify_file_exists', return_value={'ok': True, 'actual': True}) as file_mock:
                    with mock.patch.object(desktop_action, 'verify_image_text_contains', return_value={'ok': True, 'text': '文件传输助手'}) as ocr_mock:
                        with mock.patch.object(desktop_action, 'activate_and_verify', return_value={'ok': True, 'step': 'verify'}) as verify_mock:
                            result = desktop_action.open_wechat_file_transfer()

        self.assertTrue(result['ok'])
        search_mock.assert_called_once_with('微信', '文件传输助手')
        shot_mock.assert_called_once()
        file_mock.assert_called_once_with('C:/tmp/wechat.png')
        ocr_mock.assert_called_once_with('C:/tmp/wechat.png', '文件传输助手', '0,90,420,420')
        verify_mock.assert_called_once_with('微信', '文件传输助手')
        self.assertEqual(result['screenshot']['path'], 'C:/tmp/wechat.png')

    def test_open_wechat_file_transfer_fails_when_screenshot_missing(self):
        with mock.patch.object(desktop_action, 'activate_and_search', return_value={'ok': True, 'step': 'search'}):
            with mock.patch.object(desktop_action, 'capture_screenshot', return_value={'ok': True, 'path': 'C:/tmp/wechat.png'}):
                with mock.patch.object(desktop_action, 'verify_file_exists', return_value={'ok': False, 'actual': False}):
                    result = desktop_action.open_wechat_file_transfer()

        self.assertFalse(result['ok'])
        self.assertEqual(result['stage'], 'screenshot-verify')

    def test_open_wechat_file_transfer_fails_when_ocr_does_not_find_text(self):
        with mock.patch.object(desktop_action, 'activate_and_search', return_value={'ok': True, 'step': 'search'}):
            with mock.patch.object(desktop_action, 'capture_screenshot', return_value={'ok': True, 'path': 'C:/tmp/wechat.png'}):
                with mock.patch.object(desktop_action, 'verify_file_exists', return_value={'ok': True, 'actual': True}):
                    with mock.patch.object(desktop_action, 'verify_image_text_contains', return_value={'ok': False, 'reason': 'ocr-failed'}):
                        result = desktop_action.open_wechat_file_transfer()

        self.assertFalse(result['ok'])
        self.assertEqual(result['stage'], 'ocr-verify')

    def test_send_to_chat_by_name_routes_to_wechat_adapter(self):
        with mock.patch.object(desktop_action, 'send_to_wechat_chat_by_name', return_value={'ok': True, 'adapter': 'wechat'}) as adapter_mock:
            result = desktop_action.send_to_chat_by_name('wechat', '文件传输助手', '你好')

        self.assertTrue(result['ok'])
        adapter_mock.assert_called_once_with('文件传输助手', '你好')

    def test_send_to_current_chat_routes_to_wechat_adapter(self):
        with mock.patch.object(desktop_action, 'send_to_wechat_current_chat', return_value={'ok': True, 'adapter': 'wechat'}) as adapter_mock:
            result = desktop_action.send_to_current_chat('wechat', '你好')

        self.assertTrue(result['ok'])
        adapter_mock.assert_called_once_with('你好')

    def test_send_to_wechat_chat_by_name_invokes_adapter_script(self):
        calls = []

        def fake_run(command):
            calls.append(command)
            return {'ok': True, 'adapter': 'wechat'}

        with mock.patch.object(desktop_action, 'run_command', side_effect=fake_run):
            result = desktop_action.send_to_wechat_chat_by_name('文件传输助手', '你好')

        self.assertTrue(result['ok'])
        self.assertIn('wechat_adapter.py', calls[0][1])
        self.assertIn('send-by-name', calls[0])
        self.assertIn('文件传输助手', calls[0])
        self.assertIn('你好', calls[0])

    def test_send_to_wechat_current_chat_invokes_adapter_script(self):
        calls = []

        def fake_run(command):
            calls.append(command)
            return {'ok': True, 'adapter': 'wechat'}

        with mock.patch.object(desktop_action, 'run_command', side_effect=fake_run):
            result = desktop_action.send_to_wechat_current_chat('你好')

        self.assertTrue(result['ok'])
        self.assertIn('wechat_adapter.py', calls[0][1])
        self.assertIn('send-current', calls[0])
        self.assertIn('你好', calls[0])

    def test_send_to_chat_by_name_rejects_unknown_app(self):
        result = desktop_action.send_to_chat_by_name('qq', '测试', '你好')
        self.assertFalse(result['ok'])
        self.assertEqual(result['reason'], 'unsupported-app')

    def test_main_routes_send_to_chat_by_name(self):
        with mock.patch.object(desktop_action, 'send_to_chat_by_name', return_value={'ok': True, 'adapter': 'wechat'}) as fn:
            rc = desktop_action.main(['send-to-chat-by-name', '--app', 'wechat', '--chat-name', '文件传输助手', '--text', '你好'])

        self.assertEqual(rc, 0)
        fn.assert_called_once_with('wechat', '文件传输助手', '你好')

    def test_main_routes_send_to_current_chat(self):
        with mock.patch.object(desktop_action, 'send_to_current_chat', return_value={'ok': True, 'adapter': 'wechat'}) as fn:
            rc = desktop_action.main(['send-to-current-chat', '--app', 'wechat', '--text', '你好'])

        self.assertEqual(rc, 0)
        fn.assert_called_once_with('wechat', '你好')
