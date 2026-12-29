import argparse
import asyncio
import logging

from support_rag.core.config import get_settings
from support_rag.core.exceptions import EmbeddingError
from support_rag.db.session import SessionLocal, engine
from support_rag.repositories import SqlAlchemyTicketRepository
from support_rag.services import GeminiEmbedder
from support_rag.services.embedding import apply_embedding, build_ticket_text

logger = logging.getLogger("support_rag.cli")


async def backfill_embeddings(batch_size: int, refresh_all: bool) -> int:
    """Embed tickets with no vector (or, with refresh_all, a vector from another model)."""
    embedder = GeminiEmbedder(get_settings())
    current_model = embedder.model_tag if refresh_all else None
    done = 0
    async with SessionLocal() as session:
        repository = SqlAlchemyTicketRepository(session)
        while True:
            tickets = await repository.list_needing_embedding(batch_size, current_model)
            if not tickets:
                return done
            texts = [build_ticket_text(t.title, t.description) for t in tickets]
            try:
                vectors = await embedder.embed_documents(texts)
            except EmbeddingError:
                # Stop rather than loop forever on the same failing batch.
                logger.exception("Batch failed; stopping. Re-run to continue.")
                return done
            for ticket, text, vector in zip(tickets, texts, vectors, strict=True):
                apply_embedding(ticket, text, vector, embedder.model_tag)
                await repository.update(ticket)
                done += 1
            logger.info("Embedded %d tickets so far", done)


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(prog="support-rag-cli")
    sub = parser.add_subparsers(dest="command", required=True)
    backfill = sub.add_parser("backfill-embeddings", help="Embed tickets missing a vector")
    backfill.add_argument("--batch", type=int, default=50)
    backfill.add_argument(
        "--all", action="store_true", help="Also re-embed vectors made by a different model"
    )
    args = parser.parse_args()

    async def run() -> None:
        try:
            count = await backfill_embeddings(args.batch, args.all)
            print(f"Embedded {count} tickets")
        finally:
            await engine.dispose()

    asyncio.run(run())


if __name__ == "__main__":
    main()
