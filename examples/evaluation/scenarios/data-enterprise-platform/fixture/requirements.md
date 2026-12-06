# Requirements — national retail and payments group

- Data: about 400 TB of history, growing about 2 TB per day, from 30 source systems (ERP, POS, e-commerce, payments, CRM, logistics, IoT from stores).
- Fraud detection needs card transactions available for analysis within 5 minutes. Everything else is fine with hourly or daily updates.
- Consumers: 1,200 analysts on BI, 40 data scientists training models on the same data, and a new AI assistant that answers questions over product and policy documents.
- Organization: 12 business domains with their own data teams; a small central platform team.
- Identity: the company already uses Microsoft Entra ID; two business units run workloads on AWS. There is no strategic commitment to a single cloud yet.
- Compliance: LGPD; personal and payment data must be classified, masked for most users and auditable. Some analysts may only see their own region's rows.
- Recovery: losing more than 1 hour of data (RPO) or being down more than 4 hours (RTO) is unacceptable for the fraud and finance data.
- Leadership asks for a recommendation with alternatives and the full cost of ownership, not only license prices.
