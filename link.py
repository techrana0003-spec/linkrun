import os
import time
import random
import asyncio
import aiohttp
import logging
from datetime import datetime
from colorama import Fore, init
from typing import Optional

# Initialize colorama
init(autoreset=True)

# --- Config ---
URL = "https://mastertopupbazar.top/smtp/mail.php"
MIN_INTERVAL = 10  # Min 10 seconds
MAX_INTERVAL = 20  # Max 20 seconds
MAX_RETRIES = 1
TIMEOUT = aiohttp.ClientTimeout(total=30)

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Mozilla/5.0 (Linux; Android 11; Mobile) AppleWebKit/537.36 Chrome/120.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 11_6) AppleWebKit/537.36 Chrome/120.0 Safari/537.36",
]

PROXY: Optional[str] = os.getenv("HTTP_PROXY")

# --- Logging ---
log_file = "auto_reload.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.FileHandler(log_file), logging.StreamHandler()]
)

# --- Statistics ---
stats = {"success": 0, "failure": 0}


async def fetch_url(session, url):
    headers = {"User-Agent": random.choice(USER_AGENTS)}
    start_time = time.time()

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            async with session.get(url, headers=headers, proxy=PROXY, timeout=TIMEOUT) as response:
                elapsed = round(time.time() - start_time, 2)

                if response.status == 200:
                    logging.info(Fore.GREEN + f"✅ Success | {response.status} | {elapsed}s")
                    stats["success"] += 1
                    return True
                else:
                    logging.warning(Fore.YELLOW + f"⚠️ Status: {response.status} | {elapsed}s")
                    stats["failure"] += 1

        except Exception as e:
            logging.error(Fore.RED + f"❌ Error Attempt {attempt}: {e}")

        await asyncio.sleep(1)

    logging.critical(Fore.RED + "🚨 All retries failed!")
    stats["failure"] += 1
    return False


async def worker(worker_id: int):
    async with aiohttp.ClientSession() as session:
        while True:
            await fetch_url(session, URL)
            delay = random.uniform(MIN_INTERVAL, MAX_INTERVAL)
            logging.info(Fore.MAGENTA + f"[Worker {worker_id}] ⏳ Next in {delay:.2f}s...\n")
            await asyncio.sleep(delay)


async def main():
    logging.info(Fore.CYAN + "🚀 Auto Reload System Started...")
    tasks = [asyncio.create_task(worker(i)) for i in range(1, 4)]
    await asyncio.gather(*tasks)


def shutdown():
    total = stats["success"] + stats["failure"]
    success_rate = (stats["success"] / total * 100) if total else 0

    logging.info(Fore.BLUE + "\n-----------📊 FINAL STATS📊-----------")
    logging.info(Fore.CYAN + f"✅ Success: {stats['success']}")
    logging.info(Fore.RED + f"❌ Failure: {stats['failure']}")
    logging.info(Fore.YELLOW + f"🎯 Success Rate: {success_rate:.2f}%")
    logging.info(Fore.BLUE + "-------------------------------------")
    logging.info(Fore.CYAN + "🛑 System Shutdown\n")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        shutdown()
