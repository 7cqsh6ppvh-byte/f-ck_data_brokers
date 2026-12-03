"""Regression coverage for international keyboard input and menu selection."""

import contextlib
import ctypes
import io
import os
import sys
import unittest
from unittest.mock import patch

import fuck_data_brokers as app


class Terminal(io.StringIO):
    def isatty(self):
        return True


class NavigationTests(unittest.TestCase):
    @unittest.skipUnless(os.name == 'nt', 'native Windows console')
    def test_windows_console_preserves_unicode_and_quit_cancel(self):
        import msvcrt
        prefix = 'Città \U00020bb7\u200c\u200d\u202f'
        reads = iter([prefix + '\x11', prefix + 'ABC\r\n'])

        def read(handle, buffer, size, count, control):
            self.assertEqual(control._obj.wakeup_mask, 1 << 17)
            text = next(reads)
            if text.endswith('\r\n'):
                self.assertEqual(control._obj.initial_chars, len(prefix.encode('utf-16-le')) // 2)
            data = text.encode('utf-16-le')
            ctypes.memmove(buffer, data, len(data))
            count._obj.value = len(data) // 2
            return 1

        terminal = Terminal()
        with patch.object(ctypes, 'WinDLL') as get_library, patch.object(msvcrt, 'get_osfhandle', return_value=0), \
                patch.object(terminal, 'fileno', return_value=0), \
                patch.object(sys, 'stdin', terminal), contextlib.redirect_stdout(terminal), \
                patch.object(app, 'confirm_quit', return_value=False):
            get_library.return_value.ReadConsoleW.side_effect = read
            self.assertEqual(app.read_prompt('Secret: ', secret=True), prefix + 'ABC')
        self.assertNotIn(prefix, terminal.getvalue())

    def test_jurisdiction_reprompts_then_accepts_local_digits(self):
        with patch.object(app, 'ask', side_effect=['²', '9' * 5000, '٠١']), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(app.pick_place(''), next(iter(app.PLACES)))

    def test_menu_rejects_malformed_numbers_without_running_an_action(self):
        out = io.StringIO()
        with patch.object(app, 'load') as load, \
                patch.object(app, 'read_prompt', side_effect=['²', '9' * 5000, EOFError]), \
                contextlib.redirect_stdout(out):
            app.menu()
        load.assert_not_called()
        self.assertEqual(out.getvalue().count('Choose a listed number'), 2)

    def test_local_zero_offers_the_same_quit_confirmation(self):
        with patch.object(app, 'read_prompt', return_value='٠'), \
                patch.object(app, 'confirm_quit', return_value=True) as confirmation, \
                contextlib.redirect_stdout(io.StringIO()):
            app.menu()
        confirmation.assert_called_once_with()
