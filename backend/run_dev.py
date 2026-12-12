import asyncio
import sys

import uvicorn


def main() -> None:
    if sys.platform != "win32":
        raise SystemExit("This development launcher is for Windows only.")
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        loop="asyncio",
        workers=1,
    )


if __name__ == "__main__":
    main()
