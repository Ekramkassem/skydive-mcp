import asyncio
from types import SimpleNamespace
from unittest.mock import Mock

from openskydive.config import Config
from openskydive.server.session import Session
from openskydive.types import Frame


def test_observe_identifies_current_display_without_other_frame_capture():
    async def run():
        s = Session(Config())
        s.capture = SimpleNamespace(stop=Mock())
        s.displays = {1: {"id": 1}, 2: {"id": 2}}
        s.ring.push(Frame(b"fixture", 64, 40, s.clock.now(), meta={"display": 2}))
        try:
            result = await s.call("observe")
            assert result["display"] == 2
            assert result["displays"] == [{"id": 1}, {"id": 2}]
        finally:
            await s.close()
    asyncio.run(run())


def test_offline_visual_decider_reports_unsupported_without_guessing():
    async def run():
        s = Session(Config(decider="local"))
        s.capture = SimpleNamespace(stop=Mock())
        s.ring.push(Frame(b"fixture", 64, 40, s.clock.now()))
        try:
            for kind, options in [("predicate", None), ("choice", ["a", "b"]), ("score", None)]:
                q = {"name": "visual", "kind": kind, "instructions": "Read the image", "options": options}
                result, = await s.call("decide", questions=[q])
                assert result["backend"] == "local"
                assert result["unavailable_reason"] == "vision_backend_required"
                assert all(result[key] is None for key in ("probability", "choice", "score", "probabilities"))
        finally:
            await s.close()
    asyncio.run(run())


def test_describe_elements_only_returns_names_from_current_bound_frame():
    async def run():
        s = Session(Config())
        s.target_app = "fixture"
        s.capture_mode = "app"
        s.local = False
        s.ring.push(Frame(b"fixture", 64, 40, s.clock.now()), seq=1)
        s.elements.receive({
            "table": "fixture", "frame_seq": 1, "frame": [64, 40], "elements": [
                {"n": 1, "role": "AXButton", "title": "Apply", "value": "not exported",
                 "x": 1, "y": 1, "w": 5, "h": 5}
            ]
        })
        try:
            result = await s.call("elements")
            assert result["elements"] == [{"id": 1, "role": "AXButton", "name": "Apply", "enabled": True}]
            s.capture_mode = "screen"
            assert (await s.call("elements"))["status"] == "target_app_required"
        finally:
            await s.close()
    asyncio.run(run())


def test_element_table_is_not_reused_across_frames():
    async def run():
        s = Session(Config())
        s.target_app = "fixture"
        s.capture_mode = "app"
        s.local = False
        s.ring.push(Frame(b"fixture", 64, 40, s.clock.now()), seq=2)
        s.elements.receive({"table": "old", "frame_seq": 1, "frame": [64, 40], "elements": []})
        try:
            assert (await s.call("elements")) == {"status": "waiting_for_current_table", "elements": []}
        finally:
            await s.close()
    asyncio.run(run())
