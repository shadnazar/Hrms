# Celesta Glow CRM - Product Requirements Document

## Original Problem Statement
Build Celesta Glow - AI-Powered Phone Lead CRM & Agent-Based Selling Platform for Kerala-based beauty & skincare direct sales company. Multi-role CRM with Admin, Telecaller, Manager, Agent dashboards featuring lead management, order creation/approval, commission tracking, Gemini AI parsing, and email notifications.

## Architecture
- **Frontend**: React 18 + Tailwind CSS + shadcn/ui + recharts
- **Backend**: FastAPI + Motor (MongoDB async) + JWT auth + bcrypt
- **Database**: MongoDB (celesta_glow_db)
- **AI**: Gemini 2.5 Flash via emergentintegrations library
- **Storage**: Emergent Object Storage for payment proofs
- **Email**: Gmail SMTP for notifications

## User Personas
1. **Admin** - Full system visibility, analytics, user management
2. **Telecaller** - Lead management, call logging, order creation (mobile-first UI)
3. **Manager** - Order approval, product/region management, commission payouts
4. **Agent** - Home visit orders, inventory tracking, commission dashboard

## Core Requirements (Static)
- Multi-role authentication with JWT (7-day expiry)
- Lead CRUD with status tracking (new, interested, not_interested, follow_up, converted)
- Order workflow (create → pending → approve/reject → confirmed)
- Auto commission calculation (telecaller 2%, agent 5%, manager 1%)
- Product catalog management (6 seeded products)
- Region management (2 seeded: Ernakulam, Thiruvananthapuram)
- AI-powered lead parsing via Gemini
- Payment proof image upload
- Email notifications (lead assigned, order pending, order confirmed)
- Password reset functionality

## What's Been Implemented (Feb 2026)
- [x] Universal login with glassmorphism Kerala background
- [x] All 4 role dashboards (Admin, Telecaller, Manager, Agent)
- [x] Complete lead CRUD with call logging
- [x] Order creation and approval flow
- [x] Commission auto-calculation on order approval
- [x] Commission payout management
- [x] Product CRUD (6 seeded products)
- [x] Region management (2 seeded regions)
- [x] AI lead parsing with Gemini AI
- [x] Payment proof upload via Emergent Object Storage
- [x] Email notifications via Gmail SMTP
- [x] Password reset functionality
- [x] Role-based access control
- [x] Analytics dashboard with charts (recharts)
- [x] Test credentials seeded for all roles

## Test Results
- Backend: 100% (18/18 endpoints tested)
- Frontend: 95% (all core flows working)

## Prioritized Backlog
### P0 (Critical) - DONE
- All core CRM features implemented

### P1 (Important) - Next
- Backend refactoring into modular structure (server.py → routes/, services/, models/)
- WhatsApp integration (OpenClaw API) for auto lead creation
- Advanced analytics with time-series charts
- Lead scoring (hot/warm/cold)

### P2 (Nice to Have)
- Inventory management for agents
- Lead import from CSV
- Mobile app (React Native)
- Call recording integration
- Payment gateway (Stripe/Razorpay)

## Next Tasks
1. Backend refactoring (split server.py into modules)
2. WhatsApp auto-lead fetching
3. Advanced analytics with date range filters
4. Lead deduplication detection
