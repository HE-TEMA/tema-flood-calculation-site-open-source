import logging
import os
from datetime import datetime, timedelta
from logging.config import dictConfig
from typing import Any

import sentry_sdk
from flask import Flask, jsonify, redirect, render_template, request, url_for
from flask_httpauth import HTTPBasicAuth
from prefect.deployments import run_deployment
from werkzeug.security import check_password_hash

import broker

USERS = {
    # from werkzeug.security import generate_password_hash
    # ^^^ Use this to create a hash.
    "reinout": "scrypt:32768:8:1$YAZ6dJ7CcM1cafZM$342b240484fbcb9f85b2481c7cd37e1fcc2b9c4c0b45e3f2925a84f1d115d8780ee615f16f5a56bc373a6634d858022c783083cc3432faaa43f1c3e7ee6b398a",
    "cb": "scrypt:32768:8:1$Htx2kIJmAxyx8Gzi$24a02508876d9f30f0e6daa7dd5a3981bda619794a4da75f19bd93732bc8891a6ee7858d0021a2f4c4461564ab48e90b1dc14392f839c8e61291beb18706f80d",
}
SCENARIO_AHR = "ahrtal2021"
SCENARIO_GREECE = "dmalian"
SCENARIO_GREECE_EARLY = "dmalian-early"
# BBOX_AHRTAL = "6.976085,50.50647,6.996817,50.521793"
BBOX_AHRTAL = "6.974902461,50.505866369,7.04487391,50.523871861"
BBOX_GREECE = "23.47160527,38.7879631,23.4839243,38.8000377"

SCENARIO_GREECE_DEMO_1 = "greece_demo_1"
SCENARIO_GREECE_DEMO_2 = "greece_demo_2"
SCENARIO_GREECE_DEMO_3 = "greece_demo_3"
SCENARIO_GREECE_DEMO_4 = "greece_demo_4"

SCENARIO_AHRTAL_PILOT_1 = "ahrtal_pilot_1"
SCENARIO_AHRTAL_PILOT_2 = "ahrtal_pilot_2"
SCENARIO_AHRTAL_PILOT_3 = "ahrtal_pilot_3"


# Set up logging
dictConfig(
    {
        "version": 1,
        "formatters": {
            "default": {
                "format": "[%(asctime)s] %(levelname)s in %(module)s: %(message)s",
            }
        },
        "handlers": {
            "wsgi": {
                "class": "logging.StreamHandler",
                "stream": "ext://flask.logging.wsgi_errors_stream",
                "formatter": "default",
            }
        },
        "root": {"level": "INFO", "handlers": ["wsgi"]},
    }
)


if "SENTRY_DSN" in os.environ:
    # Initialize sentry *before* setting up the flask app.
    sentry_sdk.init(dsn=os.environ["SENTRY_DSN"])

app = Flask(__name__, template_folder="templates")
auth = HTTPBasicAuth()
logger = logging.getLogger(__name__)


def grab_title_or_description(event):
    for field in ["title", "description"]:
        entity = event.get(field)
        if entity:
            return entity["value"]
    return "No title/description provided"


# Basic auth handling.
@auth.verify_password
def verify_password(username, password):
    if username in USERS and check_password_hash(USERS[username], password):
        return username


@app.route("/")
def index():
    return render_template(
        "index.html",
    )


# Used as simple health check endpoint in the Dockerfile.
@app.route("/ping")
def ping():
    app.logger.debug("Ping endpoint called.")
    return jsonify({"status": "ok"})


# Used for debugging
@app.route("/entities/")
def entities():
    if "entity_type" not in request.args:
        # Show list of entity types
        return render_template("entity_types.html", entity_types=broker.entity_types())

    entity_type = request.args["entity_type"]
    return render_template(
        "entities.html",
        entity_type=entity_type,
        entities=broker.entities(entity_type),
    )


# Used for debugging
@app.route("/entities/<string:id>/")
def entity(id):
    return render_template("entity.html", id=id, entity=broker.entity(id))


# The actual useful pages
@app.route("/historical-flood-risk-events/")
def historical_flood_risk_events():
    events = broker.entities(
        "https://uri.etsi.org/ngsi-ld/default-context/HistoricalFloodRiskEvent"
    )
    return render_template(
        "historical_flood_risk_events.html",
        events=events,
        scenarios=[
            SCENARIO_AHR,
            SCENARIO_GREECE,
            SCENARIO_GREECE_EARLY,
        ],
        sample_bboxs=[BBOX_AHRTAL, BBOX_GREECE],
    )


@app.route("/historical-flood-risk-events/new/", methods=["POST"])
@auth.login_required
def new_flood_risk_event():
    flood_risk_event = broker.HistoricalFloodRiskEvent(
        title=request.form["title"],
        scenario=request.form["scenario"],
        bbox=request.form["bbox"],
        bm_id="manual test",
    )
    broker.create_historical_flood_risk_event(flood_risk_event)
    return redirect(url_for("historical_flood_risk_events"))


@app.route("/elevation-maps/")
def elevation_maps():
    maps = broker.entities("https://uri.etsi.org/ngsi-ld/default-context/ElevationMap")
    return render_template("elevation_maps.html", elevation_maps=maps)


@app.route("/maps4flood/")
def maps4flood():
    maps = broker.entities("https://uri.etsi.org/ngsi-ld/default-context/Maps4Flood")
    return render_template("maps4flood.html", elevation_maps=maps)


@app.route("/flood-calculation-results/")
def flood_calculation_results():
    results = broker.entities(
        "https://uri.etsi.org/ngsi-ld/default-context/FloodCalculationResult"
    )
    return render_template("flood_calculation_results.html", results=results)


@app.route("/subscriptions/")
def subscriptions():
    return render_template("subscriptions.html", subscriptions=broker.subscriptions())


@app.route("/flood-risk-event-notification/", methods=["POST"])
@auth.login_required
def flood_risk_event_notification():
    return {"msg": "Flood risk event message properly received"}


@app.route("/historical-flood-risk-event-notification/", methods=["POST"])
@auth.login_required
def historical_flood_risk_event_notification():
    incoming: dict[str, Any] = request.json
    logger.info(f"Got message via subscription ID {incoming['subscriptionId']}")
    actual_content: list = incoming["data"]
    logger.info(f"Flood risk events: {actual_content}")
    # Assumption: there's just one, normally.
    incoming_event = actual_content[0]
    historical_flood_risk_event = broker.HistoricalFloodRiskEvent(
        id=incoming["id"],
        title=grab_title_or_description(incoming_event),
        bbox=incoming_event["bbox"]["value"],
        scenario=incoming_event["scenario"]["value"],
        bm_id=incoming_event["bm_id"]["value"],
    )
    # Now we have a properly checked historical flood risk event.
    # TODO: fire off a prefect task.
    logger.info(
        f"Using this historical flood risk event: {historical_flood_risk_event}"
    )

    if historical_flood_risk_event.scenario == SCENARIO_GREECE:
        # Temp for the demo
        prefect_flow_run = run_deployment(
            name="tema-demo-run-historical-simulation/tema_demo_test-deploy6",
            timeout=0,
            parameters={
                "title": "First simulation",
                "historical_flood_risk_event_id": historical_flood_risk_event.id,
                "scenario": SCENARIO_GREECE_DEMO_1,
                "bbox": historical_flood_risk_event.bbox,
                "bm_id": historical_flood_risk_event.bm_id,
            },
        )
        prefect_flow_run = run_deployment(
            name="tema-demo-run-historical-simulation/tema_demo_test-deploy6",
            timeout=0,
            scheduled_time=datetime.now() + timedelta(minutes=5),  # Temp for test
            # scheduled_time=datetime.now() + timedelta(minutes=30),  # For actual demo
            parameters={
                "title": "second simulation",
                "historical_flood_risk_event_id": historical_flood_risk_event.id,
                "scenario": SCENARIO_GREECE_DEMO_2,
                "bbox": historical_flood_risk_event.bbox,
                "bm_id": historical_flood_risk_event.bm_id,
            },
        )

    elif historical_flood_risk_event.scenario == SCENARIO_AHR:
        prefect_flow_run = run_deployment(
            name="tema-demo-run-historical-simulation/tema_demo_test-deploy6",
            timeout=0,
            scheduled_time=datetime.now() + timedelta(minutes=0),
            parameters={
                "title": "First simulation",
                "historical_flood_risk_event_id": historical_flood_risk_event.id,
                "scenario": SCENARIO_AHRTAL_PILOT_1,
                "bbox": historical_flood_risk_event.bbox,
                "bm_id": historical_flood_risk_event.bm_id,
            },
        )
        prefect_flow_run = run_deployment(
            name="tema-demo-run-historical-simulation/tema_demo_test-deploy6",
            timeout=0,
            scheduled_time=datetime.now() + timedelta(minutes=40),
            parameters={
                "title": "Second simulation",
                "historical_flood_risk_event_id": historical_flood_risk_event.id,
                "scenario": SCENARIO_AHRTAL_PILOT_2,
                "bbox": historical_flood_risk_event.bbox,
                "bm_id": historical_flood_risk_event.bm_id,
            },
        )
        prefect_flow_run = run_deployment(
            name="tema-demo-run-historical-simulation/tema_demo_test-deploy6",
            timeout=0,
            scheduled_time=datetime.now() + timedelta(minutes=70),
            parameters={
                "title": "Third simulation",
                "historical_flood_risk_event_id": historical_flood_risk_event.id,
                "scenario": SCENARIO_AHRTAL_PILOT_3,
                "bbox": historical_flood_risk_event.bbox,
                "bm_id": historical_flood_risk_event.bm_id,
            },
        )

    else:
        # Normal behaviour.
        prefect_flow_run = run_deployment(
            name="tema-demo-run-historical-simulation/tema_demo_test-deploy6",
            timeout=0,
            parameters={
                "title": historical_flood_risk_event.title,
                "historical_flood_risk_event_id": historical_flood_risk_event.id,
                "scenario": historical_flood_risk_event.scenario,
                "bbox": historical_flood_risk_event.bbox,
                "bm_id": historical_flood_risk_event.bm_id,
            },
        )
    logger.info(f"Started prefect flow run: {prefect_flow_run}")
    return {"msg": "Historical flood risk event message properly received"}


@app.route("/maps4flood-notification/", methods=["POST"])
@auth.login_required
def maps4flood_notification():
    return {"msg": "Maps4flood message properly received"}


@app.route("/maps4object-notification/", methods=["POST"])
@auth.login_required
def maps4object_notification():
    return {"msg": "Maps4object message properly received"}


@app.route("/elevation-map-notification/", methods=["POST"])
@auth.login_required
def elevation_map_notification():
    return {"msg": "ElevationMap message properly received"}


@app.route("/flood-segmentation-notification/", methods=["POST"])
@auth.login_required
def flood_segmentation_notification():
    return {"msg": "FloodSegmentation message properly received"}


@app.route("/alert-notification/", methods=["POST"])
@auth.login_required
def alert_notification():
    incoming: dict[str, Any] = request.json
    logger.info(f"Got message via subscription ID {incoming['subscriptionId']}")
    logger.info(incoming)
    actual_content: list = incoming["data"]
    logger.info(f"Alert event contents: {actual_content}")
    # Assumption: there's just one, normally.
    incoming_event = actual_content[0]
    incoming_id = incoming_event["id"]
    event_type = incoming_event["event"]["value"]
    if event_type != "Flood":
        msg = f"Alert message properly received, but ignoring {event_type} type."
        logger.info(msg)
        return {"msg": msg}

    # Re-load Alert as the notification event misses lots of fields.
    incoming_event_as_dict = broker.entity(incoming_id)

    alert_event = broker.Alert(
        id=incoming_id,
        bm_id=incoming_event_as_dict["bm_id"],
        area_description=incoming_event_as_dict.get("areaDesc"),
        event=incoming_event_as_dict["event"],
        coordinates=incoming_event_as_dict["area"]["coordinates"],
        # ^^^ this used to be location>coordinates
        sender=incoming_event_as_dict["sender"],
        sent=incoming_event_as_dict["sent"],
    )
    # Now we have a properly checked Alert
    logger.info(f"Using this alert event: {alert_event}")

    # Coordinates is a list of list of list(x,y).
    actual_coordinates = alert_event.coordinates[0]
    x_values = [x for (x, y) in actual_coordinates]
    y_values = [y for (x, y) in actual_coordinates]
    bbox_coordinates = [min(x_values), min(y_values), max(x_values), max(y_values)]
    bbox = ",".join([str(coordinate) for coordinate in bbox_coordinates])

    # Mostly dummy stuff for now.
    if alert_event.area_description:
        title = alert_event.area_description
    else:
        title = f"Created from Alert by {alert_event.sender} on {alert_event.sent}"

    if "mallian" in alert_event.id.lower() or "malian" in alert_event.id.lower():
        scenario = SCENARIO_GREECE
    elif "ahr" in alert_event.id:
        scenario = SCENARIO_AHR
    elif "brk" in alert_event.id:
        scenario = SCENARIO_AHR
    else:
        return {"msg": "Alert event properly received, but without recognized scenario"}

    historical_flood_risk_event = broker.HistoricalFloodRiskEvent(
        title=title,
        scenario=scenario,
        bbox=bbox,
        bm_id=alert_event.bm_id,
    )
    broker.create_historical_flood_risk_event(historical_flood_risk_event)

    return {"msg": "Alert event properly received"}


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)
    debug = os.environ.get("DEBUG", "").lower() in ("true", "1")
    app.run(host="0.0.0.0", port=8000, debug=debug)
