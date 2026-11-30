import os
import re
import struct
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "steam-muvm")
GUEST_PID = 4242
HOST_PID = 987654


def load_proxy(proc_root):
    source = re.search(r"python3 -c '(.*?)' ", open(SCRIPT).read(), re.S).group(1)
    source = source.replace("asyncio.run(main())", "")

    def fake_open(path, *args, **kwargs):
        if path.startswith("/proc/"):
            path = os.path.join(proc_root, path[len("/proc/"):])
        return open(path, *args, **kwargs)

    namespace = {"open": fake_open}
    exec(source, namespace)
    return namespace["host_pid"]


def pid_message(msg_type=9, pid=GUEST_PID):
    return struct.pack("<IB", 13, msg_type) + b"\xaa\xbb\xcc\xdd" + struct.pack("<I", pid) + b"\x11\x22\x33\x44"


class HostPidTest(unittest.TestCase):
    def setUp(self):
        self.proc = tempfile.TemporaryDirectory()
        self.host_pid = load_proxy(self.proc.name)

    def tearDown(self):
        self.proc.cleanup()

    def write_environ(self, *entries, pid=GUEST_PID):
        os.makedirs(os.path.join(self.proc.name, str(pid)))
        with open(os.path.join(self.proc.name, str(pid), "environ"), "wb") as f:
            f.write(b"\0".join(entries) + b"\0")

    def test_fixture_is_17_bytes_with_pid_at_9(self):
        msg = pid_message()
        self.assertEqual(len(msg), 17)
        self.assertEqual(msg[4], 9)
        self.assertEqual(struct.unpack_from("<I", msg, 9)[0], GUEST_PID)

    def test_replaces_pid_from_environ(self):
        self.write_environ(b"HOME=/home/u", b"STEAM_MUVM_PID=%d" % HOST_PID, b"X=1")
        msg = pid_message()
        out = self.host_pid(msg)
        self.assertEqual(len(out), 17)
        self.assertEqual(out[:9], msg[:9])
        self.assertEqual(struct.unpack_from("<I", out, 9)[0], HOST_PID)
        self.assertEqual(out[13:], msg[13:])

    def test_other_types_pass_through(self):
        self.write_environ(b"STEAM_MUVM_PID=%d" % HOST_PID)
        for msg_type in (0, 8, 10, 255):
            msg = pid_message(msg_type)
            self.assertIs(self.host_pid(msg), msg)

    def test_other_lengths_pass_through(self):
        self.write_environ(b"STEAM_MUVM_PID=%d" % HOST_PID)
        msg = pid_message()
        for candidate in (msg[:16], msg + b"\0", msg[:4], b""):
            self.assertIs(self.host_pid(candidate), candidate)

    def test_missing_environ_returns_original(self):
        msg = pid_message()
        self.assertIs(self.host_pid(msg), msg)

    def test_environ_without_variable_returns_original(self):
        self.write_environ(b"HOME=/home/u", b"STEAM_MUVM_PIDX=1")
        msg = pid_message()
        self.assertIs(self.host_pid(msg), msg)

    def test_non_numeric_variable_returns_original(self):
        self.write_environ(b"STEAM_MUVM_PID=abc")
        msg = pid_message()
        self.assertIs(self.host_pid(msg), msg)


if __name__ == "__main__":
    unittest.main()
