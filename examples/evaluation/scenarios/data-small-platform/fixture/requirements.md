# Requirements — regional distributor

- Sources: the ERP runs on PostgreSQL (about 3 GB, growing about 300 MB a year); a CRM and an e-commerce tool export CSV files daily; two spreadsheets maintained by finance.
- Users: 15 people read dashboards; finance and sales managers. No data scientists.
- Freshness: dashboards are reviewed each morning; data updated once a day is enough. Nobody has asked for real time.
- Team: one analyst who knows SQL and one developer, part time.
- The CRM export contains customer names, e-mails and phone numbers. The company must comply with the LGPD.
- Budget is tight; the owner wants to know what drives the monthly cost.
- The finance closing report in the ERP is the authoritative source for revenue.
