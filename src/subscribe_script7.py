# Helper script to subscribe.

import os
import sys

import requests

from broker import BROKER_URL, create_id

# If you really want to run the script, set the YES_REALLY env var.
if __name__ == "__main__":
    if not os.environ.get("YES_REALLY") == "Reinout":
        sys.exit("Run-it-twice prevention kicking in")
    url = f"{BROKER_URL}/ngsi-ld/v1/subscriptions"
    callback_url = "https://tema-demo.dashboard.lizard.net/historical-flood-risk-event-notification/"
    AUTH = os.getenv("CALLBACK_AUTH")
    payload = {
        "id": create_id(type_name="HistoricalFloodRiskEvent"),
        "type": "Subscription",
        "name": "Subscription for tema-demo.dashboard.lizard.net, HistoricalFloodRiskEvent",
        "entities": [
            {
                "type": "https://uri.etsi.org/ngsi-ld/default-context/HistoricalFloodRiskEvent"
            }
        ],
        "notification": {
            "endpoint": {
                "uri": callback_url,
                "accept": "application/json",
                "receiverInfo": [
                    {"key": "Authorization", "value": f"Basic {AUTH}"}
                ],
            }
        },
    }
    response = requests.post(url, json=payload)
    print(response.content)
    print(response.status_code)
    response.raise_for_status()
