import asyncio, sys
from pathlib import Path
from apscheduler.schedulers.asyncio import AsyncIOScheduler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'backend'))

from app.core.database import AsyncSessionLocal
from app.services.strategy_runner import StrategyRunnerService

async def tick():
    async with AsyncSessionLocal() as db:
        outcomes = await StrategyRunnerService(db).run_active_strategies()
        print('Scheduler tick outcomes:', outcomes)

async def main():
    scheduler = AsyncIOScheduler()
    scheduler.add_job(tick, 'interval', minutes=5, id='strategy_tick')
    scheduler.start()
    print('Auto Paper Trader scheduler running (5m interval). Press Ctrl+C to stop.')
    while True:
        await asyncio.sleep(3600)

if __name__ == '__main__':
    asyncio.run(main())
