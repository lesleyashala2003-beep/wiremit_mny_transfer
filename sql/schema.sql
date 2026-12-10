CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(160) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS recipients (
    id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    full_name VARCHAR(120) NOT NULL,
    account_ref VARCHAR(100) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS transfers (
    id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    recipient_id INT NOT NULL REFERENCES recipients(id) ON DELETE RESTRICT,
    amount NUMERIC(12, 2) NOT NULL CHECK (amount >= 10.00 AND amount <= 1000.00),
    fee NUMERIC(12, 2) NOT NULL CHECK (fee >= 2.00),
    total NUMERIC(12, 2) NOT NULL CHECK (total > 0),
    status VARCHAR(20) NOT NULL CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO customers (full_name, email, created_at) VALUES
    ('Tinashe Moyo', 'tinashe@example.com', NOW() - INTERVAL '20 days'),
    ('Rudo Chikwanda', 'rudo@example.com', NOW() - INTERVAL '15 days'),
    ('Farai Ncube', 'farai@example.com', NOW() - INTERVAL '5 days')
ON CONFLICT (email) DO NOTHING;

INSERT INTO recipients (customer_id, full_name, account_ref, created_at) VALUES
    (1, 'Nyasha Moyo', 'ACC-1001', NOW() - INTERVAL '18 days'),
    (1, 'Tatenda Moyo', 'ACC-1002', NOW() - INTERVAL '12 days'),
    (2, 'Chipo Chikwanda', 'ACC-2001', NOW() - INTERVAL '10 days'),
    (3, 'Simba Ncube', 'ACC-3001', NOW() - INTERVAL '4 days');

INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
    (1, 1, 100.00, 3.00, 103.00, 'PENDING', NOW() - INTERVAL '3 hours'),
    (2, 3, 50.00, 2.00, 52.00, 'PENDING', NOW() - INTERVAL '90 minutes'),
    (1, 2, 200.00, 6.00, 206.00, 'PENDING', NOW() - INTERVAL '20 minutes'),
    (1, 1, 500.00, 15.00, 515.00, 'PAID', NOW() - INTERVAL '3 days'),
    (1, 2, 1000.00, 30.00, 1030.00, 'PAID', NOW() - INTERVAL '1 day'),
    (2, 3, 250.00, 7.50, 257.50, 'PAID', NOW() - INTERVAL '2 days'),
    (1, 1, 66.67, 2.00, 68.67, 'FAILED', NOW() - INTERVAL '4 days'),
    (2, 3, 120.00, 3.60, 123.60, 'CANCELLED', NOW() - INTERVAL '6 hours'),
    (1, 2, 25.00, 2.00, 27.00, 'CANCELLED', NOW() - INTERVAL '2 hours'),
    (2, 3, 300.00, 9.00, 309.00, 'PAID', DATE_TRUNC('month', NOW()) - INTERVAL '5 days');