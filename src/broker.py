"""Helper functions for interaction with the orion context broker

See https://github.com/telefonicaid/fiware-orion/blob/master/doc/manuals/orion-api.md
"""

import datetime
import logging
import uuid
from typing import TypedDict

import requests
from pydantic import BaseModel
from pytz import timezone

BROKER_URL = "https://orion.tema.digital-enabler.eng.it"
PARTNER_NAME = "NS"
TECH = "PDM-02"
TYPE_NAME = "FloodRiskEvent"
DEFAULT_CONTEXT = "https://uri.etsi.org/ngsi-ld/default-context/"
CEST = timezone("Europe/Amsterdam")

logger = logging.getLogger(__name__)


def create_id(partner=PARTNER_NAME, tech=TECH, type_name=TYPE_NAME) -> str:
    unique = str(uuid.uuid4())
    return f"urn:ngsi-ld:{partner}:{tech}:{type_name}:{unique}"


# The following "responses" list just the keys we care about and ignore the rest...
# dateCreated is an extra one we often request. If we do that (with ?attrs=...), we need
# to specify all the other fields apart from id.


class EntityResponse(TypedDict):
    id: str
    # dateCreated: str


class FloodRiskEventResponse(TypedDict):
    id: str
    # dateCreated: str
    # TODO add creation date


# Our base entity types that we want to have some validation for as flask doesn't do it
# out of the box.
class FloodRiskEvent(BaseModel):
    id: str | None = None
    title: str
    elevation_map_id: str
    rainfall: int
    rainfall_duration: int
    bbox: str | None = None
    # bbox is a string "x1,y1,x2,y2"


class HistoricalFloodRiskEvent(BaseModel):
    id: str | None = None
    title: str
    scenario: str  # Hardcoded, "ahrtal2021" for now
    bbox: str
    # bbox is a string "x1,y1,x2,y2"
    bm_id: str


class Maps4Flood(BaseModel):
    id: str
    title: str
    bucket: str
    filename: str


class Maps4Object(BaseModel):
    id: str
    title: str
    bucket: str
    filename: str


class ElevationMap(BaseModel):
    id: str
    title: str
    bucket: str
    filename: str


class FloodSegmentation(BaseModel):
    id: str
    title: str
    bucket: str
    filename: str


class Alert(BaseModel):
    id: str
    event: str  # We're only interested in "Flood" events
    bm_id: str
    area_description: str | None
    coordinates: list[list[list[float]]]
    sender: str
    sent: str  # or perhaps a datetime?


class Subscription(BaseModel):
    source_type: str
    source_type_url: str
    target_url: str
    last_success: datetime.datetime | None
    success_today: bool


def entity_types() -> list[str]:
    """Return list of entity types

    https://github.com/telefonicaid/fiware-orion/blob/master/doc/manuals/orion-api.md#list-entity-types-get-v2types

    """
    # url = f"{BROKER_URL}/v2/types?limit=1000"
    # ^^^ this is the v2 url as it contains counts... Which leads to a 504, so I removed counts.
    url = f"{BROKER_URL}/v2/types?limit=1000&options=values"
    response = requests.get(url)
    response.raise_for_status()
    types: list[str] = response.json()
    types.sort()
    return types


def entities(entity_type: str) -> list[EntityResponse]:
    """Return list of entities

    https://github.com/telefonicaid/fiware-orion/blob/master/doc/manuals/orion-api.md#list-entities-get-v2entities

    """
    url = f"{BROKER_URL}/ngsi-ld/v1/entities?type={entity_type}&options=keyValues&limit=1000"
    # TODO: add sorting by creation date
    response = requests.get(url)
    response.raise_for_status()
    # We'll just pass on the original list of dicts, but reversed as it *appears* to be
    # in chronological order.
    entity_list: list[EntityResponse] = response.json()
    entity_list.reverse()
    return entity_list


def entity(id: str) -> dict:
    """Return info on one entity"""
    url = f"{BROKER_URL}/ngsi-ld/v1/entities/{id}?options=keyValues"
    response = requests.get(url)
    response.raise_for_status()
    # We'll just pass on the full dict
    return response.json()


def create_flood_risk_event(flood_risk_event: FloodRiskEvent):
    payload = {
        "id": create_id(),
        "type": "FloodRiskEvent",
        "creator": PARTNER_NAME,
        "title": {"type": "Property", "value": flood_risk_event.title},
        "elevation_map_id": flood_risk_event.elevation_map_id,
        "rainfall": flood_risk_event.rainfall,
        "rainfall_duration": flood_risk_event.rainfall_duration,
        "bbox": flood_risk_event.bbox or "",
    }
    url = f"{BROKER_URL}/ngsi-ld/v1/entities"
    response = requests.post(url, json=payload)
    logger.info(response.content)
    response.raise_for_status()
    logger.info("Posted new flood risk event")


def create_historical_flood_risk_event(flood_risk_event: HistoricalFloodRiskEvent):
    payload = {
        "id": create_id(type_name="HistoricalFloodRiskEvent"),
        "type": "HistoricalFloodRiskEvent",
        "creator": PARTNER_NAME,
        "title": {"type": "Property", "value": flood_risk_event.title},
        "scenario": flood_risk_event.scenario,
        "bbox": flood_risk_event.bbox,
        "bm_id": flood_risk_event.bm_id,
    }
    logger.info(payload)
    print(payload)
    url = f"{BROKER_URL}/ngsi-ld/v1/entities"
    response = requests.post(url, json=payload)
    logger.info(f"content: {response.content}")
    response.raise_for_status()
    logger.info("Posted new historical flood risk event")


def subscriptions() -> list[Subscription]:
    """Return list of entities

    https://github.com/telefonicaid/fiware-orion/blob/master/doc/manuals/orion-api.md#list-entities-get-v2entities

    """
    url = "https://orion.tema.digital-enabler.eng.it/v2/subscriptions"
    # TODO: add sorting by creation date
    response = requests.get(url)
    response.raise_for_status()
    result = []
    for full_subscription in response.json():
        source_type: str = full_subscription["subject"]["entities"][0]["type"]
        source_type_url = f"/entities/?entity_type={source_type}"
        if DEFAULT_CONTEXT in source_type:
            source_type = source_type[len(DEFAULT_CONTEXT) :]
        notification = full_subscription["notification"]
        target_url = notification["http"]["url"]
        subscription = Subscription(
            source_type=source_type,
            source_type_url=source_type_url,
            target_url=target_url,
            last_success=notification.get("lastSuccess"),
            success_today=False,  # We'll adjust it later
        )
        if subscription.last_success:
            subscription.last_success = subscription.last_success.astimezone(CEST)
            if subscription.last_success.date() == datetime.date.today():
                subscription.success_today = True
        result.append(subscription)
    result.sort(key=lambda x: x.source_type)
    return result
