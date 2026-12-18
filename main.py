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

def run_cycle(db):
    """Perform a single cycle of fetching, processing, and notifying."""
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

    # Notify pending opportunities (those with notified_at NULL) that meet relevance threshold
    pending = db.get_pending_notifications()
    for opp in pending:
        # Verify still meets relevance score (in case it changed after upsert)
        if opp['relevance_score'] < MIN_RELEVANCE_SCORE:
            continue
        # Find the corresponding row in db_results to get is_new flag
        # Since we have id, we can find it
        row = next(r for r in db_results if r[0] == opp['id'])
        is_new = row[1]
        if is_new:
            try:
                send_email(opp)
                # Mark as notified only after successful send
                db.mark_notified(opp['id'], attempt_send=True)
            except Exception as e:
                print(f"Error sending email for {opp['title']}: {e}")

def main():
    parser = argparse.ArgumentParser(description='Opportunity Radar')
    parser.add_argument('--once', action='store_true', help='Run a single cycle and exit')
    args = parser.parse_args()

    db = OpportunitiesDB(DB_PATH)
    if args.once:
        run_cycle(db)
    else:
        print("Starting Opportunity Radar (continuous mode)...")
        while True:
            run_cycle(db)

if __name__ == "__main__":
    main()