WITH oct AS (
  SELECT id, amount_cents FROM invoices
  WHERE issued_on >= '2026-10-01' AND issued_on < '2026-11-01' AND status <> 'cancelled'
),
paid AS (
  SELECT invoice_id, SUM(amount_cents) AS paid_cents FROM payments GROUP BY invoice_id
)
SELECT SUM(o.amount_cents) / 100.0 AS invoiced,
       COALESCE(SUM(p.paid_cents), 0) / 100.0 AS paid
FROM oct o LEFT JOIN paid p ON p.invoice_id = o.id;
