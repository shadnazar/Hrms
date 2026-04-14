# Celesta Glow CRM - PRD

## Architecture
React 18 + FastAPI + MongoDB + Emergent Object Storage + Gemini AI

## 12 Roles  
Admin, Sales Manager, District Manager, Telecaller, Agent, Finance Manager, HR Manager, Social Media Manager, In-House Telecaller, Content Strategist, Videographer, Editor

## Commission (admin-configurable via dialog)
TC: 8%, Agent: 10%, Manager: 5%, SM: 5%. Credited on delivery only.

## Order Flow
Pending → Approved → Delivered (single click) → Commission + Revenue auto-updated

## Finance (fully interconnected)
- Investment → bank (main/sub partner). Expense → debit from cash OR bank (selectable).
- Fund approval → debit from cash or bank. Payroll → debit bank. Commission → debit bank/cash.
- Settlement charge deducted per order. Delete with password XYCDF6F@123.
- Cash holders: track who has how much. Finance reset: admin-only with password.
- Finance Manager: full read + add expenses + add transactions + approve payroll. No delete.

## Telecaller Today's Calls
- New leads, follow-ups (by date), relationship calls (15 days), repeat orders (30 days)
- Not-interested: auto-follow-up with random motivation prompts
- Date+time based scheduling for callbacks

## All Completed Features
- 12 dashboards, JWT auth, proxy login (new tab)
- Commission rates: proper form editor (TC/Agent/Mgr/SM categories)
- Settlement charge: % or flat amount
- Finance: cash/bank with employee cash tracking, reset, auto-reversal on delete
- Expense approval with cash/bank source selection + "Debited From" column
- Investment: main/sub partner + delete with password
- Tasks: 4 phases (pending→started→ongoing→completed) with proof upload
- Content Strategist: create+script, select videographer/editor, auto-forward
- HR Manager: employee directory, payroll with monthly filter + working days, activity monitor
- In-House Telecaller: 8 call types, daily goals, motivation prompts
- User creation: salary field + welcome email with login details
- District assignment: admin assigns to DM, DM adds localities with AI
- Locality → agent assignment (multiple agents per locality)

## Upcoming
- Advanced analytics, WhatsApp integration, backend refactoring
