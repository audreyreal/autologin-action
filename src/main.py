from __future__ import annotations

"""Entry point for the NationStates autologin GitHub Action.

This script sequentially logs into a list of nations to prevent deletion
due to inactivity, checking the API rate limits appropriately.
"""
import asyncio
import os
import sys
from random import shuffle

import httpx


async def rate_limit(headers: httpx.Headers) -> None:
    """Pause execution based on NationStates API rate limit headers.

    Calculates the required delay to avoid hitting rate limits by spreading
    requests over the reset period. Also handles explicit 'Retry-After' headers.

    Args:
        headers: The HTTP response headers containing rate limit information.
    """
    requests_left = int(headers.get("RateLimit-Remaining", "50") or 1)
    seconds_until_reset = int(headers.get("RateLimit-Reset", "30"))
    # check if retry-after header exists
    if (retry_after := headers.get("Retry-After")) is not None:
        seconds_to_wait = float(retry_after)
        print(f"Retry-After encountered, waiting {seconds_to_wait} seconds...")
        await asyncio.sleep(seconds_to_wait)
    elif requests_left < 5:
        seconds_to_wait = float(seconds_until_reset / requests_left)
        await asyncio.sleep(seconds_to_wait)


async def ping_nation(client: httpx.AsyncClient, nation: str, password: str) -> None:
    """Logs into a nation to prevent deletion.

    Args:
        client: The HTTPX AsyncClient to use for the request.
        nation: The name of the nation to log into.
        password: The password for the nation.
    """
    params = {"nation": nation, "q": "ping"}
    headers = {"X-Password": password}

    try:
        response = await client.get(
            "https://www.nationstates.net/cgi-bin/api.cgi",
            params=params,
            headers=headers,
        )
        response.raise_for_status()
    except httpx.HTTPStatusError as err:
        if err.response.status_code == 403:
            print(f"Authentication failed for {nation} (Check password).")
        else:
            print(f"Failed to ping {nation}.")
    except httpx.RequestError:
        print(f"Network error on nation {nation}.")
    finally:
        # Rate limit
        await rate_limit(response.headers)


async def process_nations() -> int:
    """Loads environment variables and processes each nation.

    Returns:
        True if successful, False otherwise.
    """
    default_password = os.environ.get("PASSWORD")
    if not default_password:
        print("Error: PASSWORD environment variable not set.")
        return 1

    nations_list = os.environ.get("NATIONS")
    if not nations_list:
        print("Error: NATIONS environment variable not set.")
        return 1

    main_nation = os.environ.get("MAIN_NATION")
    if not main_nation:
        print("Error: MAIN_NATION environment variable not set.")
        return 1

    user_agent = f"Autologin Github Action/1.0.0 (by: Sweeze; in use by {main_nation})"

    async with httpx.AsyncClient(
        headers={"User-Agent": user_agent}, timeout=15.0
    ) as client:
        # randomize order of nations
        nations = nations_list.splitlines()
        shuffle(nations)
        for line in nations:
            line = line.strip()
            if not line:
                continue

            if "," in line:
                nation, custom_pwd = line.split(",", 1)
                await ping_nation(client, nation.strip(), custom_pwd.strip())
            else:
                await ping_nation(client, line, default_password)

    return 0


def main() -> None:
    """Main execution block."""
    sys.exit(asyncio.run(process_nations()))


if __name__ == "__main__":
    main()
