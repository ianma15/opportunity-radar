import time
import argparse
import json
from config import DB_PATH, SMTP_RECIPIENT, MIN_RELEVANCE_SCORE
from db import OpportunitiesDB
from ai.classifier import compute_score
from notifications.smtp import send_email
# Import scraper functions
from scraper.rss import fetch_rss
from scraper.api import fetch_api
from scraper.web_scrape import fetch_web

def process_pending_notifications(db):
    """Process all pending notifications (notified_at IS NULL)."""
    pending = db.get_pending_notifications()
    for opp in pending:
        # Verify relevance score still meets threshold
        if opp['relevance_score'] < MIN_RELEVANCE_SCORE:
            continue
        try:
            send_email(opp)
            # Mark as notified only after successful send
            db.mark_notified(opp['id'])
        except Exception as e:
            # Log error but keep the opportunity pending for next cycle
            print(f"Error sending email for {opp['title']}: {e}")

def run_cycle(db):
    """Perform a single cycle: fetch, process, notify."""
    opportunities = []
    opportunities.extend(fetch_rss())
    opportunities.extend(fetch_api())
    opportunities.extend(fetch_web())
    print(f"Fetched {len(opportunities)} opportunities")

    # Compute relevance score before persisting
    for opp in opportunities:
        opp['relevance_score'] = compute_score(opp)

    # Filter by minimum relevance score
    filtered_opps = [opp for opp in opportunities if opp['relevance_score'] >= MIN_RELEVANCE_SCORE]

    if not filtered_opps:
        print("No new opportunities found, sleeping...")
        time.sleep(3600)
        return

    # Upsert and obtain ids + new flag
    db_results = db.upsert(filtered_opps)

    # Process pending notifications (including those from previous cycles)
    process_pending_notifications(db)

def main():
    parser = argparse.ArgumentParser(description='Opportunity Radar')
    parser.add_argument('--once', action='store_true', help='Run a single cycle and exit')
    args = parser.parse_args()

    db = OpportunitiesDB(DB_PATH)

    if args.once:
        print("Running single cycle...")
        run_cycle(db)
    else:
        print("Starting Opportunity Radar (continuous mode)...")
        while True:
            run_cycle(db)
            # Sleep after each cycle to avoid busy-wait
            time.sleep(3600)

if __name__ == "__main__":
    main()