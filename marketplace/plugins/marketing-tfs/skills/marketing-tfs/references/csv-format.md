# Canonical CSV
Required columns: campaign,currency,spend. Optional: date,impressions,clicks,leads,purchases,revenue. Encoding UTF-8 (BOM accepted), comma separated. Decimal point is a dot and thousands separators are not accepted. Counts must be nonnegative integers; money is nonnegative finite decimals. Blank optional measures mean unknown, not zero. currency is an uppercase 3-letter code matching the profile when one exists, otherwise matching the explicitly provided --currency. A blank campaign or mixed currency fails. Unexpected columns fail so exports must be explicitly mapped first.

Before mapping a raw Meta or Google export, establish date range, currency, timezone, attribution and measure definitions with the user or export metadata. Preserve the raw file and document any transformed file. Link clicks versus all clicks, purchases versus all conversions, and purchase revenue versus total value must not be silently interchanged.

Input grain: one non-overlapping campaign or campaign/date row. Duplicate campaign/date rows fail. campaign and campaign_id are different; if two campaigns share a name, the user must provide stable distinct labels before import. The analyzer cannot detect overlap between different export dates or verify attribution.

CTR = clicks/impressions*100; CPC = spend/clicks; CPM = spend/impressions*1000; CPL = spend/leads; purchase CPA = spend/purchases; ROAS = revenue/spend. Zero denominator or unknown measure gives null. Totals and each campaign are calculated independently; optional measures with any blank row remain null for that aggregation. Do not average row ratios.

--save creates a new JSON report under the selected project's .marketing-studio/reports with a random filename, written exclusively. It does not rewrite the CSV or earlier reports. No external calls are made.

For a fresh project, pass --currency and optionally --brand. Default analysis creates no profile or folders. --save explicitly authorizes a fresh report file without creating a brand profile.
