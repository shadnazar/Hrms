# Celesta Glow CRM - PRD v3

## Original Problem Statement
Complete enterprise CRM for Kerala-based beauty/skincare company with 6 roles: Admin, Sales Manager, District Manager, Telecaller, Agent, Finance Manager. Features include lead management with auto-repeat orders (35/15 days), fund requests, expense management, payroll with deductions/bonuses, task sheets, instructions, AI locality generation, content tracking, contact book, investment tracking, and HR team management.

## Architecture
- Frontend: React 18 + Tailwind CSS + shadcn/ui + recharts
- Backend: FastAPI + Motor MongoDB + JWT + bcrypt
- Database: MongoDB (celesta_glow_db)
- AI: Gemini 2.5 Flash via emergentintegrations
- Storage: Emergent Object Storage
- Email: Gmail SMTP

## User Personas & Roles
1. Admin - Full system control (expenses, payroll, HR, investments, all data)
2. Sales Manager - Telecaller management, tasks, instructions, contacts, orders
3. District Manager - Agent management, regions, AI localities, fund requests
4. Telecaller - Lead management, auto-repeat orders, customer log, profile
5. Agent - Home visit orders, fund requests, profile, tasks
6. Finance Manager - Expenses, payroll, investments, budget tracking

## What's Been Implemented (Feb 2026)
- [x] 6-role auth system with JWT (7-day expiry)
- [x] Admin panel with Users, Orders, Leads, Fund Req, Expenses, Payroll, HR Team, Investments, Content tabs
- [x] Sales Manager dashboard with telecaller mgmt, tasks, instructions, contacts
- [x] District Manager with agent mgmt, regions, AI localities, fund requests, order approval
- [x] Telecaller with auto-repeat orders (35d/15d), customer log, profile, fund requests
- [x] Agent portal with orders, fund requests, profile, tasks
- [x] Finance Manager with expense approval, payroll processing, investments, budget
- [x] Commission auto-calculation (TC 2%, Agent 5%, Manager 1%)
- [x] Fund request workflow (Agent/TC → Manager → Admin)
- [x] Expense management with approval flow
- [x] Payroll system with deductions, bonuses, commission, processing
- [x] Task sheet management (managers → agents/telecallers)
- [x] Instructions (how to call, home visit guides)
- [x] AI lead parsing + AI locality generation (Gemini)
- [x] Content tracker + Contact book + Investment tracking
- [x] HR team management (social media, videographers, editors)
- [x] Profile sections with daily/monthly earnings, password change

## Test Results (v3)
- Backend: 100% (34/34 endpoints)
- Frontend: 90% (all 6 dashboards functional)

## Next Tasks
1. Token refresh mechanism for extended sessions
2. Payment proof upload integration in order flow
3. Backend refactoring into modular structure
4. Advanced analytics with date range filters
5. WhatsApp integration for auto lead creation
