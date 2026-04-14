# Celesta Glow CRM - Product Requirements Document

## Original Problem Statement
Build "Celesta Glow CRM", an AI-powered Phone Lead CRM & Agent-Based Selling Platform.

## Architecture
React 18 + FastAPI + MongoDB + Emergent Object Storage + Gemini AI

## 12 Role-Based Dashboards
1. Admin (/dashboard) — Full control, finance, commissions, products, states, localities
2. Sales Manager (/sales-manager) — Telecaller management, orders, commissions
3. District Manager (/manager) — Orders, agents, regions, localities, tasks
4. Telecaller (/telecaller) — Leads, calls, AI parsing, orders
5. Agent (/agent) — Home visits, products, commissions (mobile-optimized)
6. Finance Manager (/finance) — Cash/Bank balance, expenses, payroll, investments
7. HR Manager (/hr-manager) — Employees, payroll (monthly filter), leaves, complaints, activity monitor
8. Social Media Manager (/social-media) — Content pillars, influencer management
9. In-House Telecaller (/influencer-outreach) — Multi-type calls, daily goals, contacts
10. Content Strategist (/content-strategist) — Scripts, videographer/editor handoff
11. Videographer (/videographer) — View assigned shoots, upload footage links
12. Editor (/editor) — View footage, upload edited video links

## Completed Features (April 14, 2026)
- All 12 role dashboards with JWT auth
- Commission: 8% telecaller, 10% agent (credited on delivery only)
- Order workflow: Pending → Approved → Shipped → Delivered → Commission credited
- Finance ledger: Auto-connected (investments, expenses, payroll, commissions, order revenue)
- Cash/Bank balance with transfers and manual entries
- Commission summary: Weekly/monthly per agent with order-wise drill-down
- Region → Locality hierarchy with agent assignment from admin
- AI district generation (Gemini) when creating states
- In-house telecaller: 8 call types, daily goals with progress tracking
- HR monitoring: Employee directory with payroll, in-house activity monitor
- Videographer/Editor portals: View briefs, upload footage/edited links
- Product CRUD (admin-only), States with auto-generated districts
- Payment proof upload + viewing, mobile-optimized agent portal
- Badge hidden, forgot password removed, white login

## Key Endpoints
- POST /api/auth/login, POST /api/admin/proxy-login/{id}
- PUT /api/orders/{id}/approve, /ship, /deliver
- GET /api/finance/balance, /ledger, POST /finance/transaction, /transfer
- GET /api/commissions/summary
- POST /api/inhouse/call-logs, /daily-goals
- POST /api/regions/{rid}/localities, PUT .../assign-agent, .../remove-agent
- GET /api/hr/employees
- GET /api/production/my-briefs, PUT /production/briefs/{bid}/upload-link
- GET /api/ai/generate-districts/{state}

## Upcoming Tasks
- Advanced analytics with recharts
- Backend refactoring (split server.py into modules)
- WhatsApp OpenClaw integration
