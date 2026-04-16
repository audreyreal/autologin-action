"""Entry point for the NationStates autologin GitHub Action.

This script sequentially logs into a list of nations to prevent deletion
due to inactivity, checking the API rate limits appropriately.
"""
import email.message 
# this looks weird but i guess it's the proper type?
# mypy says that urllib.request.urlopen returns an HTTPResponse object
# which has a headers attribute that is an email.message.Message object
# so this is correct
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from random import shuffle


def rate_limit(headers: email.message.Message) -> None:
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
        time.sleep(seconds_to_wait)
    elif requests_left < 5:
        seconds_to_wait = float(seconds_until_reset / requests_left)
        time.sleep(seconds_to_wait)


def ping_nation(user_agent: str, nation: str, password: str) -> None:
    """Logs into a nation to prevent deletion.

    Args:
        user_agent: The User-Agent string to use for the request.
        nation: The name of the nation to log into.
        password: The password for the nation.
    """
    query_string = urllib.parse.urlencode({"nation": nation, "q": "ping"})
    url = f"https://www.nationstates.net/cgi-bin/api.cgi?{query_string}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": user_agent, "X-Password": password},
    )

    try:
        with urllib.request.urlopen(req, timeout=15.0) as response:
            rate_limit(response.headers)
    except urllib.error.HTTPError as err:
        if err.code == 403:
            print(f"Authentication failed for {nation} (Check password).")
        else:
            print(f"Failed to ping {nation}: HTTP {err.code}.")
        rate_limit(err.headers)
    except urllib.error.URLError as err:
        print(f"Network error on nation {nation}: {err.reason}.")
    except TimeoutError:
        print(f"Timeout error on nation {nation}.")


def process_nations() -> int:
    """Loads environment variables and processes each nation.

    Returns:
        0 if successful, 1 otherwise.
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

    user_agent = f"Autologin Github Action/1.1.1 (by: Sweeze; in use by {main_nation})"

    # randomize order of nations
    nations = nations_list.splitlines()
    shuffle(nations)
    # main processing loop
    for line in nations:
        line = line.strip()
        if not line:
            continue

        if "," in line:
            nation, custom_pwd = line.split(",", 1)
            ping_nation(user_agent, nation.strip(), custom_pwd.strip())
        else:
            ping_nation(user_agent, line, default_password)

    return 0


def main() -> None:
    """Main execution block."""
    sys.exit(process_nations())


if __name__ == "__main__":
    main()

