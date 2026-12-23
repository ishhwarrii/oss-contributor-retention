import time

import requests

URL = "https://api.github.com/graphql"


def wait_time(response, attempt):
    headers = response.headers
    if "retry-after" in headers:
        return int(headers["retry-after"])
    if headers.get("x-ratelimit-remaining") == "0":
        return max(int(headers["x-ratelimit-reset"]) - time.time(), 0) + 5
    if response.status_code in (403, 429):
        return 60 * 2 ** attempt
    if response.status_code >= 500:
        return 2 ** attempt
    return None


def make_fetch(token, send=requests.post, sleep=time.sleep):
    def fetch(query, variables):
        for attempt in range(5):
            response = send(
                URL,
                json={"query": query, "variables": variables},
                headers={"Authorization": f"Bearer {token}"},
                timeout=30,
            )
            body = response.json() if response.status_code == 200 else None
            if body and not body.get("errors"):
                return body

            delay = wait_time(response, attempt)
            if delay is None:
                if body:
                    return body
                response.raise_for_status()
            sleep(delay)

        raise RuntimeError("GitHub request failed after 5 attempts")

    return fetch
