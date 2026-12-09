INSERT INTO customers (full_name, email) VALUES
 ('Tendai Moyo',     'tendai@example.com'),
 ('Rudo Chikwanha',  'rudo@example.com'),
 ('Farai Ncube',     'farai@example.com'),
 ('Nyasha Dube',     'nyasha@example.com');   -- never sends a transfer

INSERT INTO recipients (customer_id, full_name, phone) VALUES
 (1, 'Grace Moyo',       '+263771000001'),
 (1, 'Tafara Moyo',      '+263771000002'),
 (2, 'Blessing Sibanda', '+263771000003'),
 (3, 'Chipo Ncube',      '+263771000004');

INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
 (1, 1,  100.00,  3.00,  103.00, 'PAID',      now() - interval '40 days'),
 (1, 1,   50.00,  2.00,   52.00, 'PAID',      now() - interval '5 days'),
 (1, 2,  250.00,  7.50,  257.50, 'PENDING',   now() - interval '3 hours'),
 (1, 2,   20.00,  2.00,   22.00, 'CANCELLED', now() - interval '2 days'),
 (2, 3,  500.00, 15.00,  515.00, 'PAID',      now() - interval '1 day'),
 (2, 3, 1000.00, 30.00, 1030.00, 'PENDING',   now() - interval '2 days'),
 (2, 3,   75.00,  2.25,   77.25, 'FAILED',    now() - interval '10 days'),
 (3, 4,   10.00,  2.00,   12.00, 'PENDING',   now() - interval '20 minutes'),
 (3, 4,  300.00,  9.00,  309.00, 'PAID',      now() - interval '60 days'),
 (3, 4,   66.67,  2.00,   68.67, 'PAID',      now() - interval '6 hours');
