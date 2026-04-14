# Celesta Glow CRM - Product Requirements Document

## Original Problem Statement
Build "Celesta Glow CRM", an AI-powered Phone Lead CRM & Agent-Based Selling Platform for a Kerala beauty company.

## Core Architecture
- **Frontend**: React 18, Tailwind CSS, Shadcn/UI
- **Backend**: FastAPI + Motor (async MongoDB)
- **Auth**: Custom JWT-based multi-role routing
- **Storage**: Emergent Object Storage (payment proofs)
- **AI**: Gemini 2.0 Flash (lead parsing, locality generation, district generation)

## 10 Role-Based Dashboards
1. **Admin** (`/dashboard`) - Full platform control, all CRUD, products, states, finance, analytics
2. **Sales Manager** (`/sales-manager`) - Telecaller management, orders with ship action, commissions
3. **District Manager** (`/manager`) - Orders with approve/ship, agents, regions, localities, tasks
4. **Telecaller** (`/telecaller`) - Leads, call logging, order creation, AI parsing
5. **Agent** (`/agent`) - Home visit orders, products, commissions, fund requests (mobile-optimized)
6. **Finance Manager** (`/finance`) - Cash/Bank balance, expenses with proof, payroll, investments
7. **HR Manager** (`/hr-manager`) - Payroll, leaves, complaints, employee directory
8. **Social Media Manager** (`/social-media`) - Content pillars, influencer management
9. **In-House Telecaller** (`/influencer-outreach`) - Influencer outreach, product requests
10. **Content Strategist** (`/content-strategist`) - Script writing, videographer/editor handoff

## Commission Rates (credited on delivery only)
- Telecaller: 8% per order
- Agent: 10% per order
- District Manager: 1%
- Sales Manager: 1%

## Order Workflow
Pending → Approved (Manager/Sales Manager/Admin) → Shipped (Manager/Admin) → Delivered (Admin only) → Commission credited

## Finance System (Interconnected)
- **Cash Balance** + **Bank Balance** = **Working Capital**
- Auto-transactions: Investment → credit bank, Order delivered (COD→cash, Online→bank), Expense approved → debit bank, Payroll processed → debit bank, Commission paid → debit bank/cash
- Manual entries: Admin/Finance Manager can add credit/debit entries
- Transfers: Cash ↔ Bank transfers

## Key API Endpoints
- `POST /api/auth/login` - Multi-collection auth
- `POST /api/admin/proxy-login/{user_id}` - Admin proxy login (new tab)
- `POST /api/orders/{id}/approve`, `/ship`, `/deliver` - Order workflow
- `GET /api/finance/balance` - Cash + Bank + Total
- `GET /api/finance/ledger` - Transaction history
- `POST /api/finance/transaction` - Manual entries
- `POST /api/finance/transfer` - Cash ↔ Bank
- `GET /api/commissions/summary` - Weekly/monthly per agent
- `GET /api/ai/generate-districts/{state}` - AI district generation
- `POST /api/admin/clear-data` - Bulk data cleanup

## Seed Users
- Admin: admin@celestaglow.com / admin123
- Sales Manager: Hubby Brahman (salesmanager@celestaglow.com / sm123)
- District Manager: Karim PK (manager1@celestaglow.com / mgr123)
- Telecallers: Priya Nair, Anjali Menon, Sneha Thomas (tc123)
- Agents: Suresh Pillai, Deepa Krishnan, Rahul Vijay (agent123)
- Finance: Lakshmi Devi (fin123), HR: Meera Nair (hr123)
- Social Media: Vikram Menon (social123), In-House: Divya Kumar, Sneha Raj (ih123)
- Content: Arjun Pillai (cs123)

## Completed Features
- All 10 role dashboards with JWT auth
- Product CRUD (admin-only)
- Full order workflow (pending→approved→shipped→delivered)
- Finance ledger with auto-connected transactions
- Commission on delivery (8% telecaller, 10% agent)
- AI district generation, AI lead parsing, AI locality generation
- Payment proof upload + viewing
- Videographer/editor handoff in Content Strategist
- Mobile-optimized Agent Portal
- Badge hidden, forgot password removed, white login background
- State creation with AI auto-generate districts

## Upcoming Tasks
- Videographer/Editor portal (separate login)
- HR Manager: payroll monthly filter, employee monitoring
- In-House Telecaller: broader task types, daily goal tracking
- Advanced analytics with recharts
- Backend refactoring (split server.py)
