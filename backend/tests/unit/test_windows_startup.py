import asyncio
import sys

import pytest

import run_dev


@pytest.mark.skipif(sys.platform != "win32", reason="Windows startup configuration")
def test_windows_launcher_sets_proactor_before_starting_uvicorn(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_set_policy = asyncio.set_event_loop_policy
    configured_policies: list[asyncio.AbstractEventLoopPolicy] = []
    uvicorn_calls: list[tuple[tuple[object, ...], dict[str, object]]] = []

    def set_policy(policy: asyncio.AbstractEventLoopPolicy) -> None:
        configured_policies.append(policy)
        original_set_policy(policy)

    def run_uvicorn(*args: object, **kwargs: object) -> None:
        assert isinstance(
            asyncio.get_event_loop_policy(), asyncio.WindowsProactorEventLoopPolicy
        )
        uvicorn_calls.append((args, kwargs))

    monkeypatch.setattr(asyncio, "set_event_loop_policy", set_policy)
    monkeypatch.setattr(run_dev.uvicorn, "run", run_uvicorn)

    run_dev.main()

    assert len(configured_policies) == 1
    assert isinstance(configured_policies[0], asyncio.WindowsProactorEventLoopPolicy)
    assert len(uvicorn_calls) == 1
    assert uvicorn_calls[0][0] == ("app.main:app",)
    assert uvicorn_calls[0][1]["loop"] == "asyncio"
    assert not uvicorn_calls[0][1].get("reload", False)
