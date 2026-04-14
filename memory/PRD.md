# Celesta Glow CRM - PRD

## Architecture
React 18 + FastAPI + MongoDB + Emergent Object Storage + Gemini AI

## 12 Roles
Admin, Sales Manager, District Manager, Telecaller, Agent, Finance Manager, HR Manager, Social Media Manager, In-House Telecaller, Content Strategist, Videographer, Editor

## Commission Rates (admin-configurable)
Agent: 10%, Telecaller: 8%, Manager: 5%, Sales Manager: 5%
Settlement charge: configurable (percentage or flat amount)
Credited ONLY on order delivery (admin final approval)

## Order Flow
Pending → Approved → Delivered (single button) → Commission credited + Revenue in finance

## Finance (fully connected)
- Cash + Bank = Working Capital
- Investment → bank (main/sub partner types)
- Order delivered: COD→cash, Online→bank
- Expense approved → debit from cash OR bank (admin selects)
- Fund approved → debit from cash OR bank (admin selects)
- Payroll → debit bank
- Commission paid → debit bank/cash
- Settlement charge deducted per order
- Cash holders: track which employee holds how much cash
- Delete protection: password XYCDF6F@123 for investments/expenses

## All Completed Features (April 14, 2026)
- 12 role dashboards, JWT auth, proxy login
- Product CRUD (admin-only), States with AI districts
- Universal task system (3 phases + proof upload)
- Commission: configurable rates, per-day/week/month, per-agent drill-down
- Finance ledger auto-connected to all operations
- Cash assignment to employees + return tracking
- Expense/Investment delete with password + balance auto-reversal
- Content Strategist: create+script, select videographer/editor, auto-forward
- HR Manager: employee directory+payroll, monthly filter, total salary, activity monitor
- In-House Telecaller: 8 call types, daily goals, not-interested motivation
- Payroll: working days column
- Mobile-optimized Agent Portal

## Upcoming
- Advanced analytics, WhatsApp integration, backend refactoring
