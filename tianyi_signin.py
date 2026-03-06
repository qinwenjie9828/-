#!/usr/bin/env python3
"""天翼云盘自动签到脚本（适配 GitHub Actions）。"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

BASE_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36"
    ),
    "Referer": "https://m.cloud.189.cn/",
}


class TianyiSignError(RuntimeError):
    """签到失败异常。"""


def request_json(url: str, params: dict[str, Any], cookie: str) -> dict[str, Any]:
    query = urllib.parse.urlencode(params)
    req = urllib.request.Request(
        url=f"{url}?{query}",
        headers={**BASE_HEADERS, "Cookie": cookie},
        method="GET",
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            body = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise TianyiSignError(f"HTTP 错误：{exc.code}, 响应：{body[:200]}") from exc
    except urllib.error.URLError as exc:
        raise TianyiSignError(f"网络错误：{exc}") from exc

    try:
        return json.loads(body)
    except json.JSONDecodeError as exc:
        raise TianyiSignError(f"接口返回不是 JSON：{body[:200]}") from exc


def do_sign(cookie: str, dry_run: bool = False) -> dict[str, Any]:
    rand = f"{time.time():.17f}{random.randint(100, 999)}"
    url = "https://m.cloud.189.cn/mkt/userSign.action"
    params = {
        "rand": rand,
        "clientType": "TELEANDROID",
        "version": "10.1.1",
        "model": "Pixel+7",
    }

    if dry_run:
        return {"dryRun": True, "url": url, "params": params}

    return request_json(url, params, cookie)


def do_lottery(cookie: str, activity_id: str, task_id: str, dry_run: bool = False) -> dict[str, Any]:
    url = "https://m.cloud.189.cn/v2/drawPrizeMarketDetails.action"
    params = {
        "activityId": activity_id,
        "taskId": task_id,
        "noCache": f"{int(time.time() * 1000)}{random.randint(100, 999)}",
    }

    if dry_run:
        return {"dryRun": True, "url": url, "params": params}

    return request_json(url, params, cookie)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="天翼云盘自动签到脚本")
    parser.add_argument("--dry-run", action="store_true", help="仅打印将要请求的接口，不实际请求")
    parser.add_argument("--skip-lottery", action="store_true", help="仅执行签到，不执行抽奖")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    cookie = os.getenv("TIAN_YI_COOKIE", "")

    if not args.dry_run and not cookie.strip():
        print("执行失败：COOKIE 为空，请设置环境变量 TIAN_YI_COOKIE", file=sys.stderr)
        return 3

    try:
        sign_result = do_sign(cookie, dry_run=args.dry_run)
        print("[签到结果]", json.dumps(sign_result, ensure_ascii=False))

        if not args.skip_lottery:
            tasks = [("ACT_SIGNIN", "TASK_SIGNIN"), ("ACT_SIGNIN", "TASK_SIGNIN_PHOTOS")]
            for activity_id, task_id in tasks:
                lottery_result = do_lottery(cookie, activity_id, task_id, dry_run=args.dry_run)
                print(f"[抽奖结果 {task_id}]", json.dumps(lottery_result, ensure_ascii=False))

    except TianyiSignError as exc:
        print(f"执行失败：{exc}", file=sys.stderr)
        return 4

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
