# Celesta Glow CRM - PRD

## Architecture
React 18 + FastAPI + MongoDB + Emergent Object Storage + Gemini AI + SMTP

## 12 Roles
Admin, Sales Manager, District Manager, Telecaller, Agent, Finance Manager, HR Manager, Social Media Manager, In-House Telecaller, Content Strategist, Videographer, Editor

## Commission (verified correct)
- TC: 8%, Agent: 10%, Manager: 5%, SM: 5% (admin-editable via form)
- Tested: TC Rs.5000 order → Rs.400 commission (8%), Agent Rs.3000 → Rs.300 (10%)
- Credited on delivery only. Settlement charge configurable.

## Finance (fully interconnected, verified)
- Cash: Rs.3000 (from COD), Bank: Rs.5000 (from UPI) = Total Rs.8000
- All transactions auto-logged. Delete with password + 2 wrong attempts → email alert
- Fund request → auto-expense on approval. Cash/Bank source selectable.
- Finance Manager: full access (expenses, transactions, fund approval, payroll process, cash holders). NO delete.
- Monthly Financial Overview chart (Recharts) on Finance Manager + Admin panels showing Credits/Debits/Expenses per month.

## State → District → Locality → Agent Flow
- Admin creates state → AI generates districts → Assign DM per district
- DM sees only assigned districts → AI generates localities → Assign agents per locality
- Agent creation: phone mandatory, district auto-linked

## Agent Table (DM/SM view)
- Total Sales, Today Sales, 7-Day Sales, Commission (total + pending)
- Call button (tel: link). Call log per agent. DM logs calls after communication.

## All Completed Features
- 12 dashboards, JWT auth, proxy login, universal tasks (4 phases + proof)
- Commission rates editor, settlement charge config, per-day breakdown
- Finance ledger, cash holders, transaction delete with password protection
- Content auto-forward to videographer+editor with selection
- Telecaller: follow-up date+time, email notification, motivation for not-interested
- HR: employee directory, payroll (monthly filter, working days), activity monitor
- Instructions system for admin broadcasts
- Kerala with 14 districts, DM assigned to Ernakulam
- Sample data: 2 orders tested (commission + finance verified correct)
- **[2026-04-15] HR Dashboard crash fixed** — SelectItem empty value bug resolved, field name mismatches fixed (type/start_date/end_date/subject)
- **[2026-04-15] Monthly Financial Charts** — Recharts bar charts (Credits/Debits/Expenses) on Finance Manager and Admin dashboards
- **[2026-04-15] Repeat Customer Indicators** — REPEAT CUSTOMER badge on telecaller leads with past orders, upcoming repeat/relationship date labels, REPEAT x{count} on agent orders
- **[2026-04-15] Click-to-Call Dialer** — Telecaller "Log Call" button triggers phone dialer via `tel:` link (iOS/Android compatible). Sales Manager dashboard shows Telecallers + Agents with call buttons. Sample phone numbers added to seed agents/telecallers.
- **[2026-04-15] Hard Reset & Delete User** — Admin "Hard Reset" button clears all operational data (leads, orders, commissions, expenses, finance, etc.) with master password. Individual delete button on each user card (except admin) with master password protection.

## Credentials
- Admin: admin@celestaglow.com / admin123
- SM: salesmanager@celestaglow.com / sm123 (Hubby Brahman)
- DM: manager1@celestaglow.com / mgr123 (Karim PK)
- TC: telecaller1-3@celestaglow.com / tc123
- Agent: agent1-3@celestaglow.com / agent123
- Finance: finance@celestaglow.com / fin123
- HR: hrmanager@celestaglow.com / hr123
- Videographer: videographer@celestaglow.com / vid123
- Editor: editor@celestaglow.com / ed123

## Backlog
- P2: WhatsApp OpenClaw Integration (Future Phase)
- P3: Backend refactoring (server.py ~1860 lines → sub-modules)
