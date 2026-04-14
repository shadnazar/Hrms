# Celesta Glow CRM - PRD

## Architecture
React 18 + FastAPI + MongoDB + Emergent Object Storage + Gemini AI + SMTP

## 12 Roles
Admin, Sales Manager, District Manager, Telecaller, Agent, Finance Manager, HR Manager, Social Media Manager, In-House Telecaller, Content Strategist, Videographer, Editor

## Completed Features (Final - April 14, 2026)

### Finance (fully interconnected)
- Cash + Bank = Working Capital. All transactions connected.
- Delete any transaction with password XYCDF6F@123 (auto-reverses balance)
- 2 wrong password attempts → email alert to admin
- Finance reset button (admin only, password required)
- Cash holders: track who holds how much cash
- Expense approval: select Cash or Bank to debit. "Debited From" column shown.
- Fund request → auto-adds to expense sheet on approval
- Finance Manager: full access (add expenses, transactions, approve payroll/funds, view cash holders). No delete.

### Commission (configurable)
- TC: 8%, Agent: 10%, Manager: 5%, SM: 5% — editable via proper form dialog
- Settlement charge: % or flat amount per order
- Per-day/week/month breakdown with agent drill-down

### Orders
- Pending → Approved → Delivered (single click for admin)
- Commission credited on delivery. Settlement deducted. Revenue added to finance.

### Agents (enhanced)
- Agent table shows: Total Sales, Today Sales, Last 7 Days, Commission (total/pending)
- Call button linked to phone number
- Phone mandatory on agent creation
- DM can log calls with agents (call log maintained on agent profile)

### Telecaller (enhanced)
- Follow-up date + TIME. Email notification sent on follow-up set.
- Not-interested leads: auto-appear in today's calls with motivation prompts
- Repeat order calls (30 days), relationship calls (15 days)
- Full customer interaction history (call logs)

### Instructions System
- Admin creates instructions for specific roles (telecaller, agent, manager, etc.)
- Priority: normal, high, urgent
- Visible on target role's dashboard

### Tasks (universal)
- 4 phases: Pending → Started → Ongoing → Completed
- Proof upload (URL/image), priority levels
- Visible on admin + assigner's panel

### User Creation
- Salary field included. Welcome email with login details.
- District Manager: only district field (creates regions/localities themselves)

### State/District/Locality
- AI generates districts for any state
- Admin assigns districts to DMs
- DM adds localities with AI, assigns agents per locality

### HR Manager
- Employee directory with payroll info
- Monthly payroll filter with total salary + working days
- In-house telecaller activity monitor
- Leave/Complaint management

### Content Flow
- Strategist creates content + script → auto-forwards to selected Videographer + Editor
- Videographer uploads footage → Editor uploads final → delivered to Social Media Manager

## Key Endpoints
50+ API endpoints for all CRUD, finance, tasks, instructions, agent call logs, lead history, etc.

## Upcoming
- Advanced analytics with recharts
- WhatsApp OpenClaw integration
- Backend refactoring
