-- ================================================
-- CS 467 Website Security Research Project
-- seed.sql – PostgreSQL Seed Data
-- Team: Paul Adams, Justin Rufty, Jacob Phillips, Richard Le
-- Last Updated: July 12, 2025
--
-- Description:
-- This script populates the database with initial test data
-- for users, accounts, transactions, and transfers.
-- It supports early development and demonstration of OWASP
-- vulnerabilities, including insecure password storage,
-- unvalidated inputs, and logging gaps.
-- ================================================

SET search_path TO cs467;

-- USERS (weak “hash” on purpose)
INSERT INTO users (FirstName, LastName, Email, PasswordHash, is_admin)
VALUES
  ('Richard', 'Le', 'richard@demo.com', 'password123', FALSE),
  ('Jacob', 'Phillips', 'jacob@demo.com', 'password123', FALSE),
  ('Admin', 'Admin', 'admin@demo.com', 'password123', TRUE);

-- -- UNENCRYPTED ACCOUNTS
-- INSERT INTO accounts (UserID, AccountNumber, AccountType, Balance)
-- VALUES
--   (1, 'CHK1001', 'checking', 1500.00),
--   (1, 'SVG1001', 'savings',   500.00),
--   (2, 'CHK2001', 'checking',  750.00);

-- ENCRYPTED ACCOUNTS
INSERT INTO accounts (UserID, AccountNumber, AccountType, Balance)
VALUES
  (1, public.pgp_sym_encrypt('CHK1001', 'q3EplP8kz1M7/XZf83+LFxUqH9JLnzXkeDKl6r+Xy8E=', 'cipher-algo=aes256'), 'checking', 1500.00),
  (1, public.pgp_sym_encrypt('SVG1001', 'q3EplP8kz1M7/XZf83+LFxUqH9JLnzXkeDKl6r+Xy8E=', 'cipher-algo=aes256'), 'savings', 500.00),
  (2, public.pgp_sym_encrypt('CHK2001', 'q3EplP8kz1M7/XZf83+LFxUqH9JLnzXkeDKl6r+Xy8E=', 'cipher-algo=aes256'), 'checking', 750.00);

-- INITIAL TRANSACTIONS
INSERT INTO transactions (AccountID, Type, Amount, Description)
VALUES
  (1, 'deposit',      1500.00, 'Initial funding'),
  (2, 'deposit',       500.00, 'Initial funding'),
  (3, 'deposit',       750.00, 'Initial funding');

-- INTERNAL TRANSFER  Richard → Jacob (shows both outbound/inbound)
INSERT INTO transfers (PayeeName, AccountNumber, RoutingNumber,
                       Amount, PayFromAccountID, Address)
VALUES ('Jacob Phillips', 'CHK2001', '111000025', 50.00, 1, '123 Main St');

-- Logging TRANSACTIONS
INSERT INTO transactions (AccountID, Type, Amount, Description)
VALUES
  (1, 'transfer_out', 50.00, 'To Jacob Phillips'),
  (3, 'transfer_in',  50.00, 'From Richard Le');

-- LOGS
INSERT INTO logs (UserID, Action, IPAddress, Meta)
VALUES
  (1, 'login_success', '192.168.1.10', 'User logged in via Chrome'),
  (1, 'view_dashboard', '192.168.1.10', 'Viewed account overview'),
  (NULL, 'login_failed', '192.168.1.99', 'Attempted login with username: hacker@demo.com');
