# outbound.py — new VideoSDK SIP API style
import httpx, asyncio, logging, os
from dotenv import load_dotenv
from crm import get_leads
load_dotenv()

VIDEOSDK_TOKEN = os.getenv("VIDEOSDK_AUTH_TOKEN")
OUTBOUND_GATEWAY_ID = os.getenv("VIDEOSDK_OUTBOUND_GATEWAY_ID")  # add to .env

async def dial_lead(lead: dict):
    """Trigger outbound call via VideoSDK SIP API."""
    async with httpx.AsyncClient() as client:
        r = await client.post(
            "https://api.videosdk.live/v2/sip/call",
            headers={
                "Authorization": VIDEOSDK_TOKEN,
                "Content-Type": "application/json",
            },
            json={
                "gatewayId": OUTBOUND_GATEWAY_ID,
                "sipCallTo": lead["phone"],
            },
            timeout=10,
        )
        logging.info(f"[DIAL] {lead['name']} {lead['phone']} → {r.status_code}")
        return r.json()

async def run_batch():
    leads = get_leads()
    logging.info(f"[BATCH] {len(leads)} leads to call")
    for lead in leads[:10]:
        try:
            await dial_lead(lead)
        except Exception as e:
            logging.error(f"[FAIL] {lead['phone']} → {e}")
        await asyncio.sleep(3)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run_batch())