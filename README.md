# Restore company, job title and email in a LinkedIn connections export

Starting December 20, 2026, the Connections.csv file in LinkedIn's "Get a copy of your data" export comes without the Email Address, Company and Position columns. LinkedIn says it keeps the name, the profile URL and the date you connected ([LinkedIn Help, answer 50191](https://www.linkedin.com/help/linkedin/answer/50191)).

The URL column is enough to get the missing fields back. This repository shows two ways to do it with the [LinkedIn Profile Scraper](https://apify.com/actorforgehq/linkedin-profile-scraper) actor on Apify: in the browser without code, or with a short Python script for a whole file.

## What you get back

For every row with a profile URL: the current company and job title from the profile, the headline, and a work email when the company mail server confirms it (status `verified`). Rows that could not be looked up keep their original values and get a status that says why.

## Option 1: in the browser, no code

1. Download your connections: LinkedIn, Me, Settings & Privacy, Data privacy, Get a copy of your data, Connections.
2. Open the [example setup for connections exports](https://apify.com/actorforgehq/linkedin-profile-scraper/examples/linkedin-connections-export-enrichment) and run it in Apify Console. A free Apify account works.
3. Open Connections.csv in a text editor, copy the rows and paste them into **Profiles**, one row per line. The notes and the header line are skipped automatically.
4. Switch on **Find verified work email** if you need emails, start the run and export the results as CSV or Excel.

## Option 2: a whole file with the script

Python 3.8 or newer, no extra packages.

```
export APIFY_TOKEN=your_token
python3 enrich.py Connections.csv Connections-enriched.csv
```

Your token is in Apify Console, Settings, API & Integrations. The script sends the profile URLs in batches of 25, waits for each run and writes a copy of your file with Company, Position, Email Address, Email Status, Headline and Lookup Status. Add `--no-email` to skip the email lookup, and `--batch=3` on the free Apify plan.

## Cost and speed

The actor charges per result, and the current prices are on its page (at the time of writing $4 per 1,000 profiles and $6 per 1,000 verified emails, rows that are not found are free). On the free Apify plan a run takes up to 3 profiles and up to 30 a day. Profiles are looked up at a steady pace, so a file of a few hundred connections takes hours rather than minutes. Let it run in the background.

## Good to know

- Use it for your own network and follow the privacy rules that apply to you.
- An export downloaded before December 20 still has the old columns. Keep that file.

Disclosure: this repository is maintained by Sluicebox, the publisher of the LinkedIn Profile Scraper actor on Apify.

## License

MIT
