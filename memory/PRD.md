# Celesta Glow CRM - Product Requirements Document

## Original Problem Statement
Build "Celesta Glow CRM", an AI-powered Phone Lead CRM & Agent-Based Selling Platform for a Kerala beauty company.

## Core Architecture
- **Frontend**: React 18, Tailwind CSS, Shadcn/UI
- **Backend**: FastAPI + Motor (async MongoDB)
- **Auth**: Custom JWT-based multi-role routing
- **Storage**: Emergent Object Storage (payment proofs)
- **AI**: Gemini 2.0 Flash (lead parsing, locality generation)

## 10 Role-Based Dashboards
1. **Admin** (`/dashboard`) - Full platform control, all CRUD, products, states, users, analytics
2. **Sales Manager** (`/sales-manager`) - Telecaller management, orders, commissions, tasks, instructions
3. **District Manager** (`/manager`) - Orders, agents, regions, localities (AI gen + edit), tasks, funds, commissions
4. **Telecaller** (`/telecaller`) - Leads, call logging, order creation, AI parsing, fund requests, profile
5. **Agent** (`/agent`) - Home visit orders, products, commissions, fund requests, tasks
6. **Finance Manager** (`/finance`) - Expenses (with proof viewing), payroll, investments, budget tracking
7. **HR Manager** (`/hr-manager`) - Payroll, leaves, complaints, employee directory
8. **Social Media Manager** (`/social-media`) - Content pillars, influencer management, briefs, dispatching
9. **In-House Telecaller** (`/influencer-outreach`) - Influencer outreach, contact logging, product requests
10. **Content Strategist** (`/content-strategist`) - Script writing, videographer/editor handoff, delivery tracking

## What's Been Implemented (as of April 14, 2026)

### Phase 1 - Core Platform (Completed)
- Universal login with JWT auth (10 role collections)
- Database seeding with test users, products, regions
- All 10 dashboard routes with protected routing
- Lead CRUD with round-robin assignment
- Order creation with approval workflow
- Automated commission calculation (telecaller 2%, agent 5%, manager 1%)
- Fund request system with approval flow
- Expense tracking with approval
- Payroll management with processing
- Task assignment system
- Instruction system (manager → telecaller/agent)
- Contact book
- Audit logging

### Phase 2 - AI & Storage (Completed)
- Gemini AI lead parsing from WhatsApp messages
- Gemini AI locality generation for districts
- Emergent Object Storage for payment proof uploads
- Gmail SMTP email notifications

### Phase 3 - Advanced Features (Completed)
- Content pillars & briefs workflow
- Influencer management with product dispatching
- Leave management
- Complaint system
- Investment tracking

### Phase 4 - Recent Enhancements (April 14, 2026)
- **Shield Icon → Proxy Login**: Opens user's dashboard in NEW TAB (admin-only)
- **Forgot Password Removed**: Security enhancement per user request
- **Products Tab in Admin**: Full CRUD (Add/Edit/Delete) - admin panel only
- **States Enhancement**: Districts show agent/manager counts
- **Admin Fund Request**: Admin can now request funds via + button
- **Payroll Labels**: Clear labels (Basic Salary, Bonus, Deductions, Commission, Net Salary breakdown)
- **Better Placeholders**: All dialogs have descriptive labels and placeholders
- **Badge Hidden**: Emergent badge removed via JS MutationObserver
- **Mobile Optimization**: Agent Portal responsive for field use
- **Language Tracking**: Telecaller language displayed in Sales Manager view
- **Videographer/Editor Handoff**: Content Strategist assigns production team with notes
- **Payment Proof Viewing**: Finance Manager can view expense proofs
- **Locality Editing**: Manager can inline-edit/delete locality names in regions
- **Product Management**: Admin-only (removed from Manager Dashboard)
- **Lead Status Fix**: Badge overflow fixed with whitespace-nowrap

## Key API Endpoints
- `POST /api/auth/login` - Multi-collection auth
- `POST /api/admin/proxy-login/{user_id}` - Admin proxy login (new tab)
- `GET /api/dashboard/stats` - Role-based statistics
- `POST /api/upload/payment-proof` - File upload to object storage
- `POST /api/products` / `PUT /api/products/{id}` / `DELETE /api/products/{id}` - Product CRUD
- `POST /api/states` - State creation with districts
- `POST /api/fund-requests` - Fund request (all roles including admin)
- `POST /api/ai/parse-lead` - Gemini AI lead parsing
- `POST /api/ai/generate-localities` - AI locality generation

## Database Collections
- User collections: admins, telecallers, agents, managers, sales_managers, finance_managers, hr_managers, social_media_managers, inhouse_telecallers, content_strategists
- Data: leads, orders, commissions, fund_requests, expenses, payroll, tasks, instructions, contacts, investments, hr_team, content_tracker, states, regions, audit_logs, leaves, complaints, influencers, content_pillars, content_briefs, files, products

## Upcoming Tasks
- WhatsApp OpenClaw Integration (deferred)
- Advanced Analytics with recharts (revenue trends, regional breakdown)
- Backend refactoring (split monolithic server.py into modular routes)

## 3rd Party Integrations
- Gemini 2.0 Flash (AI Parsing) via emergentintegrations
- Emergent Object Storage (Payment Proofs)
- Gmail SMTP (Email Notifications)
