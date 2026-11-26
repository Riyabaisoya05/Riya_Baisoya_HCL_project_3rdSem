CREATE TABLE credit_card_transactions (
  transaction_id VARCHAR2(20) PRIMARY KEY,
  card_id VARCHAR2(20) NOT NULL,
  transaction_timestamp TIMESTAMP NOT NULL,
  amount NUMBER(12,2) NOT NULL,
  country VARCHAR2(50),
  channel VARCHAR2(30),
  merchant_id VARCHAR2(20),
  is_fraud NUMBER(1) CHECK (is_fraud IN (0,1))
);
CREATE INDEX idx_cct_card_time ON credit_card_transactions(card_id, transaction_timestamp);
CREATE INDEX idx_cct_fraud ON credit_card_transactions(is_fraud);
