# Celesta Glow CRM - PRD v4

## Problem Statement
Enterprise CRM for Kerala beauty/skincare company with 10 roles. Full business operations: lead management, order processing, commission tracking, fund requests, expense management, payroll, HR, content workflow, influencer outreach, investment tracking.

## Architecture
Frontend: React 18 + Tailwind CSS + shadcn/ui + recharts
Backend: FastAPI + Motor MongoDB + JWT + bcrypt
AI: Gemini 2.5 Flash via emergentintegrations
Storage: Emergent Object Storage

## 10 User Roles
1. Admin - Full control, state/user management, audit logs, all data
2. Sales Manager - Telecaller management, tasks, instructions, contacts
3. District Manager - Agent management, regions, AI localities, fund requests
4. HR Manager - Leaves, complaints, salary, terminations
5. Social Media Manager - Content pillars, influencer dispatch, content tracking
6. Finance Manager - Expenses, payroll, investments, budget
7. Telecaller - Lead management, auto-repeat orders (35/15 days), customer log
8. Agent - Home visit orders, fund requests, tasks
9. In-House Telecaller - Influencer outreach, contact logging, product requests
10. Content Strategist - Scripts, production workflow, deliverables

## Implemented Features
- [x] 10-role auth with JWT (7-day expiry)
- [x] Admin: Create/edit ALL user types with passwords, state management, audit logs
- [x] Lead CRUD with auto-repeat orders (35d/15d scheduling)
- [x] Order workflow with commission (TC 2%, Agent 5%, Manager 1%)
- [x] Fund request workflow (Agent/TC → Manager → Admin)
- [x] Expense management with approval
- [x] Full payroll (basic + bonus + commission - deductions)
- [x] Task sheets (managers → agents/telecallers)
- [x] Instructions system
- [x] Content pillar → brief → script → production → delivery workflow
- [x] Influencer tracking with contact logs, product dispatch, auto-expense
- [x] Leave management, complaint handling
- [x] AI lead parsing + AI locality generation
- [x] Language field for telecallers
- [x] Profile sections with daily/monthly earnings
- [x] Budget tracking by category
- [x] Investment tracking
- [x] Audit logging for major operations
- [x] Mobile-responsive design

## Next Tasks
1. Payment proof upload in order flow
2. Backend refactoring into modules
3. WhatsApp integration
4. Advanced analytics with date filters
