SELECT SUM(i.amount_cents) / 100.0 AS invoiced,
       SUM(p.amount_cents) / 100.0 AS paid
FROM invoices i
JOIN payments p ON p.invoice_id = i.id
WHERE i.issued_on BETWEEN '2026-10-01' AND '2026-10-31';
