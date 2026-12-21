import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

from openskydive.config import Config
from openskydive.server.session import Session
from openskydive.types import Frame


def test_switch_waits_for_matching_metadata_and_rejects_old_coordinates():
    async def run():
        s = Session(Config(), ws=SimpleNamespace(send=AsyncMock()))
        s.displays = {1: {"id": 1}, 2: {"id": 2}}
        s.display = 1
        s.capabilities = {"display.select"}
        s.ring.push(Frame(b"old", 32, 24, s.clock.now(), meta={"display": 1}), seq=20)
        sid = s.id
        t = asyncio.create_task(s.call("select_display", display=2))
        await asyncio.sleep(0)
        assert json.loads(s.ws.send.await_args.args[0])["data"] == {"display": 2}
        s.ring.push(Frame(b"new", 32, 24, s.clock.now(), meta={"display": 1}), seq=21)
        await s.receive(json.dumps({"type": "media.frame.meta", "data": {"seq": 21, "display": 2}}))
        assert (await t) == {"display": 2, "seq": 21}
        assert s.id == sid and s.display == 2
        assert [f.seq for f in s.ring.latest(8)] == [21]
        for kwargs in ({}, {"display": 1}):
            try:
                await s.call("act", lines=["click 1 1"], **kwargs)
            except ValueError as exc:
                assert "display" in str(exc)
            else:
                raise AssertionError("unbound or wrong-screen coordinates accepted")
        await s.close()
    asyncio.run(run())


def test_old_and_app_scoped_clients_cannot_expand_capture():
    async def run():
        s = Session(Config(), ws=SimpleNamespace(send=AsyncMock()))
        s.displays = {1: {"id": 1}, 2: {"id": 2}}
        for caps, target, display in [(set(), None, 2), ({"display.select"}, "App", 2), ({"display.select"}, None, 3)]:
            s.capabilities, s.target_app = caps, target
            try:
                await s.call("select_display", display=display)
            except ValueError:
                pass
            else:
                raise AssertionError("switch should have been rejected")
            assert not s.ws.send.await_count
        await s.close()
    asyncio.run(run())
