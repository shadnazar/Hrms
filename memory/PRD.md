# Celesta Glow CRM - PRD

## Architecture
React 18 + FastAPI + MongoDB + Emergent Object Storage + Gemini AI + SMTP

## 12 Roles
Admin, Sales Manager, District Manager, Telecaller, Agent, Finance Manager, HR Manager, Social Media Manager, In-House Telecaller, Content Strategist, Videographer, Editor

## Commission
- TC: 8%, Agent: 10%, Manager: 5%, SM: 5% (admin-editable)
- Credited on delivery only. Settlement charge configurable.

## Finance
- Cash & Bank separation, all transactions auto-logged
- Delete with password XYCDF6F@123 + 2 wrong attempts → email alert
- Fund request → auto-expense on approval
- Monthly Financial Overview chart (Recharts) on Finance + Admin

## P&L System
- Revenue: CRM Orders (auto) + External (Amazon/Flipkart/Website/Offline manual entries)
- Deductions: Settlement charges on prepaid CRM orders
- Expenses: By category (auto from expenses module)
- Salary: Auto from processed payroll
- Commissions: Auto from commissions
- Net Profit = Revenue - Deductions - Expenses - Salary - Commissions
- Available on Admin + Finance Manager dashboards, month/year selectable

## Salary & Incentive
- Every employee has salary + incentive fields
- Visible on HR employee cards + editable via ₹ icon
- Auto-filled in payroll creation
- Salary/incentive required at user creation (Admin + HR)
- Sample salaries: SM Rs.25k, DM Rs.22k, FM Rs.20k, HR Rs.20k, SMM Rs.18k, CS Rs.18k, TC Rs.15k, Vid Rs.16k, Ed Rs.16k, Agent Rs.12k, IHT Rs.14k

## Payroll (Enhanced)
- Fields: Basic Salary, Incentive, Bonus, Deductions, Advance Deductions, Commission
- Net = Basic + Incentive + Bonus + Commission - Deductions - Advance Deductions
- Advance deductions auto-filled from pending advances
- Month-wise tabs (no long scrolling)

## Advance Payment System
- Types: Advance, Emergency Fund, Custom
- Records debit in finance (cash/bank)
- Shows as pending until deducted in payroll
- HR can remove if entry is incorrect (reversed in finance)
- Month-wise filtered view

## HR Communication System
- Email Templates: Welcome Letter, Increment Letter, Warning, Termination Letter, Custom
- Each sends via SMTP with professional HTML formatting
- Bulk Email: Select multiple employees, send same message
- Communication log stored and viewable

## Hard Reset
- Password: AMVPA2478F@123
- 48-hour delay with cancel button
- Execute Now option (re-enter password)
- Clears all operational data, preserves users + products

## All Completed Features
- 12 dashboards, JWT auth, proxy login, universal tasks
- Commission rates editor, settlement charge config, per-day breakdown
- Finance ledger, cash holders, transaction delete with password protection
- Content auto-forward to videographer+editor
- Telecaller: follow-up date+time, email notification, click-to-call (tel: links)
- HR: employee directory with salary/incentive, payroll with monthly filter, activity monitor
- HR: Advances, Communication (5 templates + bulk email), 8 tabs total
- Instructions system for admin broadcasts
- Kerala with 14 districts, DM assigned to Ernakulam
- P&L system with external revenue entries (Amazon/Flipkart/Website/Offline)
- Repeat customer indicators on Telecaller + Agent portals
- Click-to-call on SM dashboard (telecallers + agents)
- Delete user with password protection, Hard Reset with 48hr delay
- Sample phone numbers on agents/telecallers

## Credentials
- Admin: admin@celestaglow.com / admin123
- SM: salesmanager@celestaglow.com / sm123
- DM: manager1@celestaglow.com / mgr123
- TC: telecaller1-3@celestaglow.com / tc123
- Agent: agent1-3@celestaglow.com / agent123
- Finance: finance@celestaglow.com / fin123
- HR: hrmanager@celestaglow.com / hr123
- Videographer: videographer@celestaglow.com / vid123
- Editor: editor@celestaglow.com / ed123

## Passwords
- Delete operations: XYCDF6F@123
- Hard Reset: AMVPA2478F@123

## Backlog
- WhatsApp OpenClaw Integration (Future)
- Backend refactoring (server.py → sub-modules)
- Content Strategist role rename to "Assistant Social Media Manager"
