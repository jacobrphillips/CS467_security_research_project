-- ================================================
-- CS 467 Website Security Research Project
-- schema.sql – PostgreSQL Schema Definition
-- Team: Paul Adams, Justin Rufty, Jacob Phillips, Richard Le
-- Last Updated: July 12, 2025
--
-- Description:
-- This schema defines the database structure for a
-- deliberately vulnerable banking-style web application.
-- Note: Some fields (e.g., PasswordHash) are intentionally
-- insecure at this stage for demo purposes. These will be
-- hardened in later stages of the project.
-- ================================================

CREATE SCHEMA IF NOT EXISTS cs467;
CREATE EXTENSION IF NOT EXISTS pgcrypto;
SET search_path TO cs467;

-- USERS
CREATE TABLE users (
    UserID       SERIAL PRIMARY KEY,
    FirstName    VARCHAR(50)  NOT NULL,
    LastName     VARCHAR(50)  NOT NULL,
    Email        VARCHAR(100) UNIQUE NOT NULL,
    PasswordHash VARCHAR(255) NOT NULL,   -- initially plain-text to demo A02; later replace with bcrypt
    CreatedAt    TIMESTAMP    DEFAULT NOW(),
    UpdatedAt    TIMESTAMP    DEFAULT NOW()
);

-- ACCOUNTS
CREATE TABLE accounts (
    AccountID      SERIAL PRIMARY KEY,
    UserID         INT NOT NULL REFERENCES users(UserID) ON DELETE CASCADE,
    -- AccountNumber VARCHAR(20) UNIQUE NOT NULL,
    AccountNumber  BYTEA UNIQUE NOT NULL,
    AccountType    VARCHAR(10) CHECK (AccountType IN ('checking', 'savings')),
    Balance        DECIMAL(12,2) DEFAULT 0,
    CreatedAt      TIMESTAMP DEFAULT NOW(),
    UpdatedAt      TIMESTAMP DEFAULT NOW()
);

-- TRANSACTIONS
CREATE TABLE transactions (
    TransactionID SERIAL PRIMARY KEY,
    AccountID     INT NOT NULL REFERENCES accounts(AccountID) ON DELETE CASCADE,
    -- deposit | withdrawal | transfer_in | transfer_out
    Type          VARCHAR(15) NOT NULL,
    Amount        DECIMAL(12,2) NOT NULL CHECK (Amount >= 0),
    Description   VARCHAR(255),
    CreatedAt     TIMESTAMP DEFAULT NOW()
);

-- TRANSFERS  (internal → internal OR internal → external)
CREATE TABLE transfers (
    TransferID        SERIAL PRIMARY KEY,
    PayeeName         VARCHAR(100) NOT NULL,
    AccountNumber     VARCHAR(20)  NOT NULL,   -- destination account
    RoutingNumber     VARCHAR(20)  NOT NULL,
    Address           VARCHAR(255),
    Amount            DECIMAL(12,2) NOT NULL CHECK (Amount >= 0),
    PayFromAccountID  INT NOT NULL REFERENCES accounts(AccountID) ON DELETE CASCADE,
    PaymentDate       DATE DEFAULT CURRENT_DATE,
    Memo              TEXT,
    CreatedAt         TIMESTAMP DEFAULT NOW()
);

-- PAYEES
CREATE TABLE payees (
    PayeeID       SERIAL PRIMARY KEY,
    UserID        INT NOT NULL REFERENCES users(UserID) ON DELETE CASCADE,
    PayeeName     VARCHAR(100) NOT NULL,
    AccountNumber VARCHAR(20)  NOT NULL,
    RoutingNumber VARCHAR(20)  NOT NULL,
    Address       VARCHAR(255),
    CreatedAt     TIMESTAMP DEFAULT NOW()
);

-- LOGS

CREATE TABLE logs (
    LogID      SERIAL PRIMARY KEY,
    UserID     INT REFERENCES users(UserID) ON DELETE SET NULL,
    Action     VARCHAR(50) NOT NULL,
    IPAddress  INET,
    Meta       TEXT,
    CreatedAt  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE system_logs (

    LogID      SERIAL PRIMARY KEY,
    Action     VARCHAR(50) NOT NULL,
    IPAddress  INET,
    Meta       TEXT,
    CreatedAt  TIMESTAMP DEFAULT NOW()

);

-- ADMIN USER ROLE ALTERATION
ALTER TABLE cs467.users
ADD COLUMN is_admin BOOLEAN DEFAULT FALSE;