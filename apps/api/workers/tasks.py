import structlog

from workers.celery_app import celery_app

logger = structlog.get_logger()


@celery_app.task(name="workers.tasks.run_tender_parser_pipeline", bind=True, max_retries=3)
def run_tender_parser_pipeline(self, tender_id: str):
    """Orchestrates the 8-stage parser pipeline described in architecture
    doc section 14.1. Each stage is idempotent and resumable — this stub
    wires the sequence; individual stage implementations live in
    modules/admin/ingestion/parser_pipeline/ and are filled in next.
    """
    logger.info("parser_pipeline.start", tender_id=tender_id)

    stages = [
        "metadata_extraction",
        "summary",
        "eligibility",
        "required_documents",
        "technical_requirements",
        "boq_parsing",
        "chunking",
        "embedding",
    ]
    for stage in stages:
        logger.info("parser_pipeline.stage", tender_id=tender_id, stage=stage)
        # TODO: call the corresponding stage module, e.g.:
        # from modules.admin.ingestion.parser_pipeline.metadata_stage import run
        # run(tender_id)

    logger.info("parser_pipeline.complete", tender_id=tender_id)
    return {"tender_id": tender_id, "status": "parsed"}


@celery_app.task(name="workers.tasks.generate_embeddings")
def generate_embeddings(owner_type: str, owner_id: str, company_id: str | None = None):
    logger.info("embeddings.generate", owner_type=owner_type, owner_id=owner_id)
    # TODO: chunk text, call embedding model, upsert into `embeddings` table.


@celery_app.task(name="workers.tasks.run_ai_generation")
def run_ai_generation(feature_key: str, context: dict):
    logger.info("ai_generation.run", feature_key=feature_key)
    # TODO: AIGatewayService call — see architecture doc section 4.2 / 8.


@celery_app.task(name="workers.tasks.send_notification")
def send_notification(user_id: str, notification_type: str, payload: dict):
    logger.info("notification.send", user_id=user_id, type=notification_type)
    # TODO: dispatch email/in-app/push.


@celery_app.task(name="workers.tasks.export_proposal")
def export_proposal(proposal_id: str, export_format: str):
    logger.info("proposal.export", proposal_id=proposal_id, format=export_format)
    # TODO: render PDF/DOCX, upload to object storage, write proposal_exports row.
