import logging, requests
from app.config import settings
log = logging.getLogger(__name__)

def add_incident_comment(incident_id, comment):
    # Optional adapter placeholder. Configure only after validating the exact Sentinel API route,
    # resource identifiers, auth flow and least-privilege permissions in your tenant.
    if not settings.sentinel_update_url or not settings.sentinel_bearer_token:
        log.info("Sentinel adapter not configured; update skipped for %s", incident_id)
        return {"status":"not_configured"}
    url = settings.sentinel_update_url.rstrip("/") + f"/{incident_id}/comments"
    response = requests.post(url, json={"message":comment},
        headers={"Authorization":f"Bearer {settings.sentinel_bearer_token}"}, timeout=15)
    response.raise_for_status()
    return {"status":"submitted"}
