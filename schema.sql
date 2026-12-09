CREATE TABLE customers (
    id         BIGSERIAL PRIMARY KEY,
    full_name  TEXT NOT NULL,
    email      TEXT NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE recipients (
    id          BIGSERIAL PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id),
    full_name   TEXT NOT NULL,
    phone       TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    -- lets transfers prove "this recipient belongs to this customer"
    UNIQUE (id, customer_id)
);

CREATE TABLE transfers (
    id           BIGSERIAL PRIMARY KEY,
    customer_id  BIGINT NOT NULL REFERENCES customers(id),
    recipient_id BIGINT NOT NULL,
    amount       NUMERIC(10,2) NOT NULL CHECK (amount BETWEEN 10 AND 1000),
    fee          NUMERIC(10,2) NOT NULL CHECK (fee >= 0),
    total        NUMERIC(10,2) NOT NULL,
    status       TEXT NOT NULL DEFAULT 'PENDING'
                 CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (total = amount + fee),
    -- composite FK: the recipient must belong to the SAME customer
    FOREIGN KEY (recipient_id, customer_id)
        REFERENCES recipients (id, customer_id)
);

CREATE INDEX idx_transfers_customer_created ON transfers (customer_id, created_at DESC);
CREATE INDEX idx_transfers_status ON transfers (status);
