-- Keep a log of any SQL queries you execute as you solve the mystery.

-- 1. Check the crime scene report for July 28, 2025 on Humphrey Street.
SELECT description
FROM crime_scene_reports
WHERE year = 2025 AND month = 7 AND day = 28 AND street = 'Humphrey Street';

-- 2. Read the witness interviews from July 28, 2025 mentioning the bakery.
SELECT name, transcript
FROM interviews
WHERE year = 2025 AND month = 7 AND day = 28 AND transcript LIKE '%bakery%';

-- 3. Check bakery security logs for cars exiting within 10 minutes of the theft (10:15 - 10:25).
SELECT hour, minute, activity, license_plate
FROM bakery_security_logs
WHERE year = 2025 AND month = 7 AND day = 28 AND hour = 10 AND minute BETWEEN 15 AND 25;

-- 4. Check ATM withdrawals on Leggett Street on July 28, 2025.
SELECT account_number, amount
FROM atm_transactions
WHERE year = 2025 AND month = 7 AND day = 28 AND atm_location = 'Leggett Street' AND transaction_type = 'withdraw';

-- 5. Check phone calls on July 28, 2025 lasting less than 60 seconds.
SELECT caller, receiver, duration
FROM phone_calls
WHERE year = 2025 AND month = 7 AND day = 28 AND duration < 60;

-- 6. Find the earliest flight out of Fiftyville on July 29, 2025.
SELECT flights.id, origin.city AS origin_city, dest.city AS destination_city, flights.hour, flights.minute
FROM flights
JOIN airports AS origin ON flights.origin_airport_id = origin.id
JOIN airports AS dest ON flights.destination_airport_id = dest.id
WHERE origin.city = 'Fiftyville' AND flights.year = 2025 AND flights.month = 7 AND flights.day = 29
ORDER BY flights.hour, flights.minute
LIMIT 1;

-- 7. Find the thief: matches bakery exit, Leggett Street ATM withdrawal, short call, and earliest flight.
SELECT people.name, people.phone_number
FROM people
JOIN bank_accounts ON people.id = bank_accounts.person_id
JOIN atm_transactions ON bank_accounts.account_number = atm_transactions.account_number
JOIN bakery_security_logs ON people.license_plate = bakery_security_logs.license_plate
JOIN phone_calls ON people.phone_number = phone_calls.caller
JOIN passengers ON people.passport_number = passengers.passport_number
JOIN flights ON passengers.flight_id = flights.id
WHERE atm_transactions.year = 2025 AND atm_transactions.month = 7 AND atm_transactions.day = 28
  AND atm_transactions.atm_location = 'Leggett Street' AND atm_transactions.transaction_type = 'withdraw'
  AND bakery_security_logs.year = 2025 AND bakery_security_logs.month = 7 AND bakery_security_logs.day = 28
  AND bakery_security_logs.hour = 10 AND bakery_security_logs.minute BETWEEN 15 AND 25
  AND bakery_security_logs.activity = 'exit'
  AND phone_calls.year = 2025 AND phone_calls.month = 7 AND phone_calls.day = 28
  AND phone_calls.duration < 60
  AND flights.id = (
      SELECT id FROM flights
      WHERE origin_airport_id = (SELECT id FROM airports WHERE city = 'Fiftyville')
        AND year = 2025 AND month = 7 AND day = 29
      ORDER BY hour, minute
      LIMIT 1
  );

-- 8. Find the accomplice: the receiver of the thief's short call on July 28, 2025.
SELECT p2.name
FROM phone_calls
JOIN people AS p1 ON phone_calls.caller = p1.phone_number
JOIN people AS p2 ON phone_calls.receiver = p2.phone_number
WHERE phone_calls.year = 2025 AND phone_calls.month = 7 AND phone_calls.day = 28
  AND phone_calls.duration < 60
  AND p1.name = (
      SELECT people.name
      FROM people
      JOIN bank_accounts ON people.id = bank_accounts.person_id
      JOIN atm_transactions ON bank_accounts.account_number = atm_transactions.account_number
      JOIN bakery_security_logs ON people.license_plate = bakery_security_logs.license_plate
      JOIN phone_calls ON people.phone_number = phone_calls.caller
      JOIN passengers ON people.passport_number = passengers.passport_number
      JOIN flights ON passengers.flight_id = flights.id
      WHERE atm_transactions.year = 2025 AND atm_transactions.month = 7 AND atm_transactions.day = 28
        AND atm_transactions.atm_location = 'Leggett Street' AND atm_transactions.transaction_type = 'withdraw'
        AND bakery_security_logs.year = 2025 AND bakery_security_logs.month = 7 AND bakery_security_logs.day = 28
        AND bakery_security_logs.hour = 10 AND bakery_security_logs.minute BETWEEN 15 AND 25
        AND bakery_security_logs.activity = 'exit'
        AND phone_calls.year = 2025 AND phone_calls.month = 7 AND phone_calls.day = 28
        AND phone_calls.duration < 60
        AND flights.id = (
            SELECT id FROM flights
            WHERE origin_airport_id = (SELECT id FROM airports WHERE city = 'Fiftyville')
              AND year = 2025 AND month = 7 AND day = 29
            ORDER BY hour, minute
            LIMIT 1
        )
  );

