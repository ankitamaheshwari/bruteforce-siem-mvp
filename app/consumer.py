import json, logging, threading, uuid
from confluent_kafka import Consumer
from app.config import settings
from app.db import save_event, save_investigation, create_approval, audit
from app.classifier.service import classify
from app.investigation.graph import run_investigation

log = logging.getLogger(__name__)

def process_event(event):
    event_id = str(event.get("event_id") or event.get("id") or uuid.uuid4())
    incident_id = str(event.get("incident_id") or event.get("alert_id") or event_id)
    if not save_event(event_id, incident_id, event):
        log.info("Duplicate event ignored: %s", event_id); return
    classification = classify(event)
    audit(incident_id, "classified", classification)
    if not classification["accepted"]:
        audit(incident_id, "not_routed_to_bruteforce_workflow", classification); return
    result = run_investigation(event, classification)
    record = {"event_id":event_id,"incident_id":incident_id,"classification":classification,
              "analysis":result.get("analysis",{}),"playbooks":result.get("playbooks",[]),
              "proposal":result.get("proposal",{})}
    save_investigation(incident_id, event_id, record)
    approval_id = str(uuid.uuid4())
    create_approval(approval_id, incident_id, record["proposal"])
    audit(incident_id, "approval_requested", {"approval_id":approval_id,"proposal":record["proposal"]})
    log.info("Investigation completed for %s; approval %s", incident_id, approval_id)

class KafkaWorker:
    def __init__(self): self.stop_event = threading.Event(); self.thread = None
    def start(self):
        self.thread = threading.Thread(target=self.run, daemon=True); self.thread.start()
    def stop(self):
        self.stop_event.set()
        if self.thread: self.thread.join(timeout=10)
    def run(self):
        consumer = Consumer({"bootstrap.servers":settings.kafka_bootstrap_servers,
            "group.id":settings.kafka_group_id,"auto.offset.reset":settings.kafka_auto_offset_reset,
            "enable.auto.commit":False})
        consumer.subscribe([settings.kafka_topic])
        log.info("Consuming Kafka topic %s", settings.kafka_topic)
        try:
            while not self.stop_event.is_set():
                msg = consumer.poll(1.0)
                if msg is None: continue
                if msg.error(): log.error("Kafka error: %s", msg.error()); continue
                try:
                    event = json.loads(msg.value().decode("utf-8"))
                    if not isinstance(event, dict): raise ValueError("Expected JSON object")
                    process_event(event)
                    consumer.commit(message=msg, asynchronous=False)
                except Exception:
                    log.exception("Processing failed; offset not committed for retry")
        finally:
            consumer.close()
