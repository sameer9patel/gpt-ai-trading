import asyncio
import httpx
import sys
sys.path.insert(0, 'AI_Trading_Agent_Localhost_v1')
from app import get_dhan_credentials, fetch_dhan_batch_ltp, TICK_SYMBOLS, fetch_tick_quote_item

async def test_fetch():
    async with httpx.AsyncClient(timeout=8.0) as client:
        cid, tok = get_dhan_credentials()
        print(f"Dhan Client ID: {cid}, Token len: {len(tok) if tok else 0}")
        if cid and tok:
            try:
                res = await fetch_dhan_batch_ltp(client, cid, tok)
                print(f"Dhan batch LTP result count: {len(res)}")
                print(f"Sample Dhan LTPs: {list(res.items())[:5]}")
            except Exception as e:
                print(f"Dhan batch LTP error: {e}")
        
        headers = {"User-Agent": "Mozilla/5.0"}
        for item in TICK_SYMBOLS[:4]:
            try:
                q = await fetch_tick_quote_item(client, item["symbol"], item["ticker"], headers)
                print(f"Quote for {item['symbol']}: {q}")
            except Exception as e:
                print(f"Error fetching {item['symbol']}: {e}")

if __name__ == "__main__":
    asyncio.run(test_fetch())
