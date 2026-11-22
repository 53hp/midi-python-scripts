"""MIDI output ports.

On the pedal, OUT A / OUT B are /dev/ttySC0 and /dev/ttySC1 -- the two UARTs of
the SC16IS752 SPI bridge -- and OUT C (optional) is the Pi's own PL011 on
/dev/ttyAMA0.  All three run at the MIDI rate of 31250 baud, 8N1.

Off-hardware (development on a laptop) the same interface is backed by a
simulator that just timestamps what would have gone out.
"""

from __future__ import annotations

import threading
import time
from typing import Dict, List, Optional, Sequence

MIDI_BAUD = 31250

# Realtime bytes
CLOCK = 0xF8
START = 0xFA
CONTINUE = 0xFB
STOP = 0xFC
ACTIVE_SENSING = 0xFE
SYSTEM_RESET = 0xFF


class MidiPort:
    """Base interface.  Subclasses only have to implement _write()."""

    def __init__(self, name: str):
        self.name = name
        self.bytes_sent = 0
        self.last_activity = 0.0
        self._lock = threading.Lock()

    # -- to implement ----------------------------------------------------

    def _write(self, data: bytes) -> None:  # pragma: no cover - interface
        raise NotImplementedError

    def close(self) -> None:
        pass

    # -- public ----------------------------------------------------------

    def send(self, data: bytes) -> None:
        if not data:
            return
        with self._lock:
            self._write(data)
            self.bytes_sent += len(data)
            self.last_activity = time.monotonic()

    def note_off_all(self) -> None:
        """Panic: CC123 all-notes-off + CC120 all-sound-off on every channel.

        Some older gear ignores CC123, so we follow with explicit note-offs
        across the full range only when hard_panic() is called.
        """
        buf = bytearray()
        for ch in range(16):
            buf += bytes([0xB0 | ch, 120, 0])   # all sound off
            buf += bytes([0xB0 | ch, 123, 0])   # all notes off
            buf += bytes([0xB0 | ch, 64, 0])    # sustain pedal up
            buf += bytes([0xB0 | ch, 121, 0])   # reset all controllers
            buf += bytes([0xE0 | ch, 0, 64])    # pitch bend centre
        self.send(bytes(buf))

    def hard_panic(self) -> None:
        """Brute-force note-off for gear that ignores the CCs. ~1.5 s of data."""
        self.note_off_all()
        for ch in range(16):
            buf = bytearray()
            for note in range(128):
                buf += bytes([0x80 | ch, note, 0])
            self.send(bytes(buf))

    def __repr__(self) -> str:
        return "<%s %s>" % (type(self).__name__, self.name)


class SerialMidiPort(MidiPort):
    """A real UART.  Uses pyserial, which handles the non-standard 31250 baud
    on Linux via the BOTHER termios ioctl."""

    def __init__(self, name: str, device: str, baud: int = MIDI_BAUD):
        super().__init__(name)
        import serial  # imported lazily so the module works on dev machines

        self.device = device
        self._port = serial.Serial(
            port=device,
            baudrate=baud,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=0,
            write_timeout=0.25,
        )
        self._port.reset_output_buffer()

    def _write(self, data: bytes) -> None:
        self._port.write(data)

    def close(self) -> None:
        try:
            self.note_off_all()
            self._port.flush()
        finally:
            self._port.close()


class SimulatedMidiPort(MidiPort):
    """Records traffic instead of transmitting it.  Used by the test suite and
    by `run.py --simulate` so the whole app can run on a laptop."""

    def __init__(self, name: str, log: Optional[List] = None, echo: bool = False):
        super().__init__(name)
        self.log: List = log if log is not None else []
        self.echo = echo
        self._t0 = time.monotonic()

    def _write(self, data: bytes) -> None:
        stamp = time.monotonic() - self._t0
        self.log.append((stamp, self.name, bytes(data)))
        if self.echo:
            print("%8.3f  %-5s  %s" % (stamp, self.name, data.hex(" ")))


class PortSet:
    """The pedal's outputs, addressed by index (0 = A, 1 = B, 2 = C)."""

    LABELS = ("A", "B", "C")

    def __init__(self, ports: Sequence[MidiPort]):
        self.ports: List[MidiPort] = list(ports)

    def __len__(self) -> int:
        return len(self.ports)

    def __iter__(self):
        return iter(self.ports)

    def __getitem__(self, i: int) -> MidiPort:
        return self.ports[i]

    def send(self, mask: int, data: bytes) -> None:
        """Send to every port whose bit is set in `mask` (bit0 = A, bit1 = B)."""
        for i, port in enumerate(self.ports):
            if mask & (1 << i):
                port.send(data)

    def broadcast(self, data: bytes) -> None:
        for port in self.ports:
            port.send(data)

    def all_notes_off(self) -> None:
        for port in self.ports:
            port.note_off_all()

    def close(self) -> None:
        for port in self.ports:
            try:
                port.close()
            except Exception:
                pass

    def activity(self, within: float = 0.08) -> Dict[int, bool]:
        now = time.monotonic()
        return {i: (now - p.last_activity) < within for i, p in enumerate(self.ports)}


def open_ports(devices: Sequence[str], simulate: bool = False,
               echo: bool = False) -> PortSet:
    """Open the configured devices, falling back to simulation per-port so a
    missing OUT C (which is a DNP option on the board) doesn't kill startup."""
    out: List[MidiPort] = []
    shared_log: List = []
    for i, dev in enumerate(devices):
        label = PortSet.LABELS[i] if i < len(PortSet.LABELS) else str(i)
        if simulate or not dev:
            out.append(SimulatedMidiPort(label, shared_log, echo=echo))
            continue
        try:
            out.append(SerialMidiPort(label, dev))
        except Exception as exc:  # pragma: no cover - hardware dependent
            print("midipedal: OUT %s (%s) unavailable: %s" % (label, dev, exc))
            out.append(SimulatedMidiPort(label, shared_log, echo=echo))
    return PortSet(out)
