-- report.sql
SELECT 
  c.customer_id,
  c.name AS customer_name,
  c.email,
  o.order_id,
  o.order_date,
  p.product_id,
  p.product_name,
  oi.quantity,
  oi.price AS unit_price,
  (oi.quantity * oi.price) AS line_total,
  o.total_amount,
  pay.payment_method,
  pay.status
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN payments pay ON o.order_id = pay.order_id
ORDER BY o.order_date DESC, o.order_id DESC
LIMIT 200;
