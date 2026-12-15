"""Run lamp + embedded X5 S in lockstep per transaction, ending at DMA setup."""

import struct

from it32_replay import (
    CLOSE,
    R0,
    READY,
    SHA,
    UC_HOOK_CODE,
    VALUE,
    Flash,
    bypass,
    hook,
    packet,
)


class Link:
    def __init__(self, **options):
        self.f = f = Flash(bitbang=True, **options)
        self.s = s = f.s
        self.b = f.b
        self.out = bytearray()
        self.bits = []
        self.rf = []
        self.reply = b""
        self.history = None

        def tx(x, *_):
            self.bits.append(x.reg_read(R0 + 2))
            if len(self.bits) == 8:
                self.out.append(sum(v << (7 - i) for i, v in enumerate(self.bits)))
                self.bits.clear()

        def rx(x, *_):
            if s.bits:
                return
            assert self.out and not self.bits
            if self.history is not None:
                f.sync(0x2000, 0x1000)
            msg = bytes(self.out)
            self.reply = f.feed(msg)
            if self.history is not None:
                f.sync(0x2000, 0x3000)
                self.history.append((msg, self.reply))
                self.out.clear()
            assert self.reply, (
                msg.hex(),
                self.b.get(0x20000A05),
                self.b.get(0x20000A1B),
            )
            s.bits.extend((v >> n) & 1 for v in self.reply for n in range(7, -1, -1))

        def radio(x, *_):
            self.rf.append(s.read(0x2D7, 4))
            bypass(x)

        hook(s.cpu, UC_HOOK_CODE, 0x80081D2, tx)
        hook(s.cpu, UC_HOOK_CODE, 0x80080C8, rx)
        hook(s.cpu, UC_HOOK_CODE, 0x8009128, radio)
        f.put(0x40020010, 0x300)
        for a in (0x803E484, 0x803E508, 0x8036BB8, 0x8031908):
            hook(f.u, UC_HOOK_CODE, a, bypass)
        f.u.ctl_remove_cache(0x8000000, 0x8120000)

    def transaction(self, address, cmd):
        self.out.clear()
        self.rf.clear()
        self.reply = b""
        self.f.sync(0x2000, 0x1000)
        assert self.b.get(0x20000A05) == 0
        status = self.s.call(address)
        self.f.sync(0x2000, 0x3000)
        msg = bytes(self.out)
        assert not status and msg[0] == cmd and not self.s.bits and not self.bits, (
            status,
            msg.hex(),
            self.reply.hex(),
        )
        if cmd == 0xD0:
            assert (
                len(msg) == 1
                and len(self.reply) == 24
                and self.s.read(0x390, 24) == msg + self.reply[:-1]
            )
            return self.reply
        assert msg == packet(msg[:-1]) and self.reply == msg[:1]
        return msg

    def dma(self, kind=4):
        s = self.s
        s.wr(0x185, 0)
        s.wr(0x186, 0xE0 | kind)
        s.call(0x8007334)
        dev, n, dst, src = struct.unpack("<4I", s.cpu.mem_read(0x40020030, 16))
        assert (
            dev & 1
            and dst == 0x4001300C
            and (src, n)
            == [
                (0x200001A2, 81),
                (0x200001F3, 81),
                (0x20000244, 15),
                (0x20000253, 67),
                (0x20000400, 81),
            ][kind]
        ), (dev, n, hex(dst), hex(src))
        data = bytes(s.cpu.mem_read(src, n))
        if kind == 4:
            assert data[-1] == (4 * sum(data[:-1]) + 2) & 255 and data[36] in (1, 3)
        return data

    def poll(self):
        s = self.s
        s.wr(0x15E, 1)
        s.wr(0x12A, 1)
        status = self.transaction(0x80085EC, 0xD0)
        s.wr(0x15E, 2)
        s.wr(0x186, 32)
        s.call(0x8009FA8)
        s.call(0x8009C6C)
        report = self.transaction(0x8008574, 0xB0)
        assert s.read(0x3C0, 24) == report[:-1]
        return status, report, self.dma()

    def prepare(self, hss):
        s = self.s
        s.wr(0x11D, 26 if hss else 10)
        s.wr(0x12A, 1)
        req = self.transaction(0x800844C, 0xB6)
        assert (
            len(req) == 9 and req[1] == hss and self.b.get(0x20000B4A) == 10 + 16 * hss
        ), (req.hex(), self.b.get(0x20000B4A))
        return req, tuple(self.rf)


def sweep():
    link = Link()
    f = link.f
    b = link.b
    b.set(0x20000115, 0)
    rows = {}
    polls = shots = edges = 0

    def check(phase, code):
        nonlocal polls
        d, p, c = link.poll()
        polls += 1
        assert d[14] == min(code, 80) and d[2] & 3 == 1 and b.get(VALUE) == code, (
            code,
            b.get(VALUE),
            d.hex(),
        )
        assert (
            d[-1] == (sum(d[:-1]) + 209) & 255
            and p[8] & 64
            and b.get(0x1000FA3E) == 100
        )
        key = (phase, code)
        # Full bytes, including the change flag and checksum. The comparison
        # for 'steady' uses a second poll after each actual transition.
        if phase in ("steady", "busy", "after-0", "after-1"):
            assert rows.setdefault(key, (d, p, c)) == (d, p, c), (
                key,
                rows[key],
                d,
                p,
                c,
            )
            if code >= 80:
                assert rows[phase, 100] == (d, p, c), (phase, code, d, p, c)
        print("D0/B0/DMA", phase, code, d.hex(), p.hex(), c.hex())
        return d, p, c

    def state(v):
        for a in (READY, 0x20000B3C, 0x20000B3D):
            b.set(a, v)

    for code in list(range(100, 69, -1)) + list(range(71, 101)):
        state(1)
        old = b.get(VALUE)
        if code != old:
            x = 285 if code < old else 35
            b.touch(x, 66, 1)
            check("held", old)
            b.touch(x, 66, 2)
            edges += 1
        check("released", code)
        b.settle(4)
        d, p, c = check("steady", code)
        cf = f.feed(b"\xcf")
        assert len(cf) == 5 and cf[-1] == (sum(cf[:4]) + 208) & 255
        if code >= 80:
            assert cf == rows.setdefault("cf", cf)
        q = bytearray(p[:-1])
        q[8] &= 191
        assert f.feed(packet(bytes(q))) == b"\xb0" and not b.get(0x1000FA3E)
        assert f.feed(p) == b"\xb0" and b.get(0x1000FA3E) == 100
        for i in range(100):
            b.call(0x802F254)
            assert b.get(0x1000FA3E) == 99 - i
        state(0)
        busy = check("busy", code)
        assert d[9] != busy[0][9]
        for hss in (0, 1):
            state(1)
            f.adc(495)
            req, radio = link.prepare(hss)
            if code >= 80:
                assert rows.setdefault(("B6", hss), (req, radio)) == (req, radio)
            f.hits.clear()
            f.loads.clear()
            f.sync()
            shots += 1
            assert (
                f.hits[-1] == CLOSE
                and all(f.loads)
                and len(f.loads) == (82 if hss else 2)
            )
            print(
                "trigger",
                code,
                req.hex(),
                [x.hex() for x in radio],
                f.loads[:3],
                "cf",
                cf.hex(),
            )
            check("after-" + str(hss), code)
    assert rows["steady", 77][-1] != rows["steady", 80][-1]
    assert rows["steady", 73][-1] != rows["steady", 77][-1]
    b.heap("sweep")
    print(
        "PASS",
        SHA,
        "31 codes,",
        edges,
        "touch changes,",
        polls,
        "DMA transactions,",
        shots,
        "normal/HSS shots, 61 half-press flag and timeout sequences",
    )


if __name__ == "__main__":
    sweep()
