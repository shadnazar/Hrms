# Celesta Glow CRM - PRD

## Architecture
React 18 + FastAPI + MongoDB + Emergent Object Storage + Gemini AI

## 12 Roles
Admin, Sales Manager, District Manager, Telecaller, Agent, Finance Manager, HR Manager, Social Media Manager, In-House Telecaller, Content Strategist, Videographer, Editor

## Commission Rates (configurable from admin)
- Agent: 10%, Telecaller: 8%, Manager: 5%, Sales Manager: 5%
- Credited ONLY on order delivery (admin approval)
- Settlement charge: configurable (percentage or flat amount)

## Order Workflow
Pending → Approved (Manager) → Shipped (Manager) → Delivered (Admin) → Commission credited
Also: "Ship + Auto Deliver" one-click for Admin

## Finance System
- Cash + Bank = Working Capital
- All auto-connected: Investment→bank, Order COD→cash, Order Online→bank, Expense→debit, Payroll→debit, Commission→debit
- Settlement charges deducted per order on delivery
- Final approval from Admin only

## Completed (April 14, 2026)
- All 12 dashboards with JWT auth
- Universal task system (3 phases: Added→In Progress→Completed with proof upload)
- Commission: configurable rates, per-day/week/month breakdown, per-agent drill-down
- Settlement charge: percentage or flat amount (admin-configurable)
- Ship + Auto Deliver combined action
- Content Strategist: create content + script, auto-forward to videographer+editor
- In-House Telecaller: 8 call types, daily goals, not-interested motivation prompts
- HR Manager: employee directory with payroll, monthly filter, total salary, working days, activity monitor
- Videographer/Editor portals with footage/edited video upload
- Payroll: working days column, total salary calculation
- Finance ledger fully connected, data cleared for fresh start

## Upcoming
- Advanced analytics, WhatsApp integration, backend refactoring
