from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import AlertRecord, PredictionRecord


def create_alert_for_prediction(
    session: Session,
    prediction: PredictionRecord,
) -> AlertRecord | None:
    if prediction.risk_level != "HIGH":
        return None

    existing = session.scalar(
        select(AlertRecord).where(
            AlertRecord.location == prediction.location,
            AlertRecord.risk_type == prediction.risk_type,
            AlertRecord.risk_level == prediction.risk_level,
            AlertRecord.active.is_(True),
        )
    )
    if existing is not None:
        return existing

    risk_label = prediction.risk_type.replace("_", " ")
    alert = AlertRecord(
        location=prediction.location,
        risk_type=prediction.risk_type,
        risk_level=prediction.risk_level,
        message=f"High {risk_label} risk detected in {prediction.location}.",
        severity=prediction.risk_level,
        is_demo=prediction.is_demo,
    )
    session.add(alert)
    session.flush()
    return alert


def get_alerts(session: Session) -> dict:
    alerts = session.scalars(
        select(AlertRecord)
        .where(AlertRecord.active.is_(True))
        .order_by(AlertRecord.created_at.desc(), AlertRecord.id.desc())
    ).all()

    items = [
        {
            "id": f"alert-{alert.id:03d}",
            "location": alert.location,
            "risk_type": alert.risk_type,
            "risk_level": alert.risk_level,
            "message": alert.message,
            "severity": alert.severity,
        }
        for alert in alerts
    ]
    demo = any(alert.is_demo for alert in alerts)
    if not alerts:
        source = "No active alerts."
    elif demo:
        source = "Includes seeded sample alerts; alerts are not real-time monitoring."
    else:
        source = "Alerts from persisted prediction submissions; not live monitoring."

    return {"demo": demo, "source": source, "items": items}


def sync_alerts_for_scores(session: Session, items: list[dict]) -> None:
    """Create an active alert for every HIGH model score that does not have one yet."""
    created = False
    for item in items:
        if item.get("risk_level") != "HIGH":
            continue
        existing = session.scalar(
            select(AlertRecord).where(
                AlertRecord.location == item["location"],
                AlertRecord.risk_type == item["risk_type"],
                AlertRecord.risk_level == item["risk_level"],
                AlertRecord.active.is_(True),
            )
        )
        if existing is not None:
            continue
        risk_label = str(item["risk_type"]).replace("_", " ")
        session.add(
            AlertRecord(
                location=item["location"],
                risk_type=item["risk_type"],
                risk_level=item["risk_level"],
                message=(
                    f"High {risk_label} risk detected in {item['location']} "
                    f"(model score {item['risk_score']:.2f})."
                ),
                severity=item["risk_level"],
                is_demo=False,
            )
        )
        created = True
    if created:
        session.commit()
