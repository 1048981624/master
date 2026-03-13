import importlib.util
from pathlib import Path
from unittest import TestCase, mock


MODULE_PATH = Path(__file__).with_name('verify_state.py')
spec = importlib.util.spec_from_file_location('verify_state', MODULE_PATH)
verify_state = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify_state)


class VerifyStateTests(TestCase):
    def test_foreground_title_contains_passes(self):
        with mock.patch.object(verify_state, 'get_foreground_window_title', return_value='微信 - 文件传输助手'):
            result = verify_state.foreground_title_contains('文件传输助手')

        self.assertTrue(result['ok'])
        self.assertEqual(result['actual'], '微信 - 文件传输助手')

    def test_foreground_title_contains_fails(self):
        with mock.patch.object(verify_state, 'get_foreground_window_title', return_value='记事本'):
            result = verify_state.foreground_title_contains('文件传输助手')

        self.assertFalse(result['ok'])
        self.assertEqual(result['actual'], '记事本')

    def test_image_text_contains_passes_when_backend_finds_text(self):
        with mock.patch.object(verify_state, 'extract_text_from_image', return_value={'ok': True, 'text': '微信 文件传输助手'}):
            result = verify_state.image_text_contains('shot.png', '文件传输助手')

        self.assertTrue(result['ok'])
        self.assertIn('文件传输助手', result['text'])

    def test_image_text_contains_fails_when_backend_missing(self):
        with mock.patch.object(verify_state, 'extract_text_from_image', return_value={'ok': False, 'message': 'OCR backend unavailable'}):
            result = verify_state.image_text_contains('shot.png', '文件传输助手')

        self.assertFalse(result['ok'])
        self.assertEqual(result['reason'], 'ocr-failed')

    def test_get_tesseract_cmd_prefers_installed_default_path(self):
        with mock.patch.object(verify_state.Path, 'exists', autospec=True, side_effect=lambda self: str(self) == 'C:\\Program Files\\Tesseract-OCR\\tesseract.exe'):
            cmd = verify_state.get_tesseract_cmd()

        self.assertEqual(cmd, 'C:/Program Files/Tesseract-OCR/tesseract.exe')

    def test_parse_region_parses_valid_csv(self):
        region = verify_state.parse_region('10,20,30,40')
        self.assertEqual(region, (10, 20, 30, 40))

    def test_parse_region_rejects_invalid_csv(self):
        with self.assertRaises(ValueError):
            verify_state.parse_region('10,20,30')
