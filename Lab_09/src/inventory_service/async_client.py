"""Асинхронний клієнт HTTPX із Semaphore, timeout, retry та Task/gather."""

import asyncio
import httpx


async def fetch_with_retry(
    client: httpx.AsyncClient,
    url: str,
    semaphore: asyncio.Semaphore,
    retries: int = 2,
    timeout: float = 2.0,
) -> dict:
    async with semaphore:
        last_exc: Exception | None = None
        for attempt in range(retries + 1):
            try:
                resp = await client.get(url, timeout=timeout)
                resp.raise_for_status()
                return resp.json()
            except (httpx.HTTPError, asyncio.TimeoutError) as exc:
                last_exc = exc
                if attempt < retries:
                    await asyncio.sleep(0.05 * (attempt + 1))
        raise RuntimeError(f"Request failed after retries: {last_exc}")


async def fetch_parallel_devices(client: httpx.AsyncClient, device_ids: list[int]) -> list[dict]:
    sem = asyncio.Semaphore(3)
    tasks = [
        asyncio.create_task(fetch_with_retry(client, f"/devices/{did}", sem))
        for did in device_ids
    ]
    return await asyncio.gather(*tasks)
