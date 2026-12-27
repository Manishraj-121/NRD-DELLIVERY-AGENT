# Dellivery NDR AI Agent — Reference Implementation

## What it does
Catch an NDR (Non-Delivery Report) event from the TMS → reach the customer on a
WhatsApp-style chat in their language → fix the problem (redeliver / address fix /
cancel) → write the resolution back to the TMS → show it in an ops console.

## Run
```bash
cp .env.example .env
docker compose up --build