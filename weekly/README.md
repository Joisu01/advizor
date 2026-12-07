# weekly/

`data.json` is the **public** part of the TradingView weekly that the Week page of the app reads
(format `advizor-weekly`, schema 1): other people's views on TradingView, their track records, closing prices,
themes and house views. It contains no personal data: positions, plan and the advisor's weekly read stay on
the owner's device.

The scheduled task "TradingView weekly summary" rebuilds it every Wednesday afternoon with `make-public.py`,
which refuses to write when it finds personal wording. Do not edit by hand.
