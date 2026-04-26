# Celesta Glow CRM — Complete PRD

## Architecture
React 18 + FastAPI + MongoDB + Emergent Object Storage + Gemini AI + SMTP

## Role Hierarchy (15 Roles)
**Sales Chain:** Sales Manager → Asst SM → Telecaller
**Field Chain:** District Manager → Asst DM → Agent
**Media Chain:** Social Media Manager → Content Developer → In-House Telecaller
**Operations:** Inventory Manager, Finance Manager, HR Manager
**Marketing:** Digital Marketing Manager
**Content:** Content Strategist
**Admin:** Full access

## Commission Structure
- Agent: 10%, Telecaller: 8%, In-House TC: 10%
- DM: 5% + 1% from Asst DM, SM: 5% + 1% from Asst SM
- Asst DM: 3%, Asst SM: 3%

## Iteration 11 (Feb 2026) — Latest
- **JSX Compile Fix**: ContentDeveloperDashboard.js parse error at line 199 (mismatched `</Tabs></div>`) resolved by moving SMM Assignments TabsContent inside the parent `<Tabs>`.
- **HR Employee Library**: Full Add/Edit/Delete on Employees tab with role-based create endpoint mapping, search/filter, and master-password (`XYCDF6F@123`) gated deletion via `axios.delete(url, {data:{password}})`.
- **Performance**: Added MongoDB unique indexes on `id` + `email` for all 15 role collections + extra indexes on orders/leads/payroll/advances/attendance. Login latency now ~0.5s.
- **Test Results**: Backend 100% (9/9 pytest in /app/backend/tests/test_iteration11_hr_smm_cd.py); Frontend 100% (Playwright end-to-end SMM→CD→submit→approve and HR Add/Edit/Delete flows).

## All Implemented Features (Phases 1-20)

### Phase 1-7: Foundation
- 15 role dashboards with JWT auth + proxy login
- Commission engine (auto on delivery) with multi-level chain
- Finance ledger (cash/bank), P&L system, monthly charts
- Payroll with salary/incentive/advance/bonus/deductions
- Content pillar → script → assign → production pipeline
- Influencer outreach + hiring tracker + role guidelines
- Click-to-call, repeat orders, relationship calls
- One-click promotions: Agent→Asst DM, TC→Asst SM

### Phase 8-9: Telecaller Redesign
- AI parser removed, product multi-select from master list
- Status: Interested/Not Interested/Follow-up/No Response/Busy/Ordered
- Instant "Create Order" on Interested status
- Today's Calls table, Tasks tab, Training Instructions tab
- Warning cards: Pending Calls, Called Today, Repeat Due, Commission

### Phase 10: Order Pipeline
- Inventory Manager Kanban: Pending→Confirmed→Shipped→Delivered
- Ship/Deliver buttons, Not-Shipped alerts, search + filters
- Commission chain triggers on delivery

### Phase 11: Instructions
- Built-in training: First call handling, conversion script, objection handling
- Admin can create role-specific instructions

### Phase 12: Hiring Flow
- Candidate routing: Selected → DM/SM/HR based on position
- Auto employee creation on hire approval (default passwords)
- DM "New Hiring" tab, SM "Today Hire" tab

### Phase 13: HR Attendance
- Mark attendance with login/logout time
- Hourly salary calculation, Present/Half Day/Absent/Leave
- Backfill option for missed days

### Phase 14: HR Document Templates
- 8 templates: Welcome, Offer, Employment, Agreement, Termination, Warning, Relieving, Experience Certificate
- Employment terms auto-included (9:30-6:00, 30-day notice)

### Phase 15: Employee Task Sheets
- Daily tasks per employee with completion tracking
- HR/Admin view: day/week/month with progress bars

### Phase 16-17: Influencer + Contacts
- Barter/Paid collaboration types
- Company contact book with categories

### Phase 18: Digital Marketing
- Campaign management with budget tracking
- Lead distribution to SM/DM/HR departments
- Performance reports with conversion rates

### Phase 19: Finance
- Fund requests for all manager roles
- Auto-fetch commissions into payroll
- P&L with external revenue (Amazon/Flipkart/Website/Offline)

### Phase 20: UI/Performance
- Month filter pills on all dashboards
- Role guidelines on every dashboard
- Mobile responsive, clean UI

## Credentials
- Admin: admin@celestaglow.com / admin123
- SM: salesmanager@celestaglow.com / sm123
- DM: manager1@celestaglow.com / mgr123
- Asst SM: asstsa@celestaglow.com / asm123
- Asst DM: asstdm@celestaglow.com / adm123
- TC: telecaller1-3@celestaglow.com / tc123
- Agent: agent1-3@celestaglow.com / agent123
- Finance: finance@celestaglow.com / fin123
- HR: hrmanager@celestaglow.com / hr123
- Social Media: socialmedia@celestaglow.com / social123
- In-House TC: inhouse1-2@celestaglow.com / ih123
- Content Strategist: contentstrat@celestaglow.com / cs123
- Content Developer: contentdev@celestaglow.com / cd123
- Inventory: inventory@celestaglow.com / inv123
- Digital Marketing: digitalmarketing@celestaglow.com / dm123

## Passwords
- Delete operations: XYCDF6F@123
- Hard Reset: AMVPA2478F@123 (48hr delay)


## What's Been Implemented (Iteration 11 — Apr 2026 — HR Calls + Hiring Forwarding + Direct Login Fix)

### HR call logging + hiring forwarding (per user request)
- Enhanced hiring candidate model: `qualification, skills, expected_salary, interview_date, source, forwarded_to, forwarded_to_name, forwarded_role, forwarded_at`
- New endpoint: `POST /api/hiring/forward/{cid}` — HR forwards candidate to SM/DM, triggers notification
- New endpoint: `POST/GET /api/hr/call-logs` — HR logs own calls (interview, candidate_followup, employee_comm, offer); auto-updates linked candidate status (scheduled_interview→interviewed, accepted_offer→selected, rejected_offer→rejected)
- New endpoint: `GET /api/hr/managers-for-forwarding` — lists SMs and DMs for the forward dropdown
- Unified `/api/call-logs/all` now also includes `hr_call` source
- HR Dashboard: full hiring tab (Add/Edit candidate dialog with all fields, Status select, Forward dialog with target manager picker, Log Call button per candidate) + new "My Calls" tab + "Forwarded" stat in summary
- SM/DM dashboards: forwarded candidates auto-appear with "→ {Manager Name}" badge

### Direct Login from Admin Panel — FIXED
- The `/api/admin/proxy-login/{user_id}` route map was missing entries for: `content_developer`, `inventory_manager`, `digital_marketing_manager`, `assistant_sales_manager`, `assistant_district_manager` (and still referenced obsolete `videographer`/`editor`)
- Now correctly routes all 6: `/content-strategist`, `/content-developer`, `/inventory`, `/digital-marketing`, `/assistant-sm`, `/assistant-dm`
- Verified end-to-end with curl for all 6 roles

### Bug Fixes
- Removed duplicate `GET /api/hr/call-logs` definition (FastAPI was using older legacy version, now uses the richer one with linked_candidate_id auto-status-update)
- Legacy `POST /api/hr/call-log` (singular) backfills new schema fields for backward compatibility



### Batch 2 (HR + Finance):
- HR new tabs: **Birthdays/Anniversaries** (auto-detected by DOB/joining_date), **Resignations** (pending/accepted/rejected)
- Finance new tabs: **GST/Tax** tracker (output/input/net payable), **Vendor Ledger** (with transactions + balance), **Recurring Expenses** (monthly/yearly), **CLV** top 50 customers
- Backend: `/leaves/balance`, `/employees/birthdays`, `/resignations`, `/finance/gst`, `/vendors`, `/finance/recurring`, `/analytics/clv`

### Batch 3 (Inventory + Digital Marketing):
- Inventory new tabs: **Stock Management** (with low-stock alerts), **Purchase Orders** (vendor-linked), **Returns/RTO**
- Digital Marketing: **Analytics tab** (platform breakdown, CPL, conversion rate, total spend), platform field on campaign creation
- Backend: `/products/{id}/stock`, `/products/low-stock`, `/purchase-orders`, `/returns`, `/campaigns/analytics`

### Batch 4 (Social Media + Content Developer + Content Strategist):
- Social Media new tabs: **Calendar** (post scheduling), **Add/Edit/Delete Influencer** (no longer read-only), Status select on every entry
- Content Developer: **Shoot Plans** tab with deadline tracker
- Backend: `/content-calendar`, `/influencers/{id}` PUT/DELETE, `/posts/{id}/metrics`, `/shoot-plans`

### Batch 5 (Telecaller + Agent):
- Telecaller: **🏆 Leaderboard tab** (live by revenue rankings)
- Agent: **🏆 Leaderboard section** on dashboard
- Backend: `/leaderboard/{role}`, `/targets`, `/customers/search`

### Batch 6 (Global Tracking & Notifications):
- **NotificationBell** component on all 15 dashboards (live unread count + popover)
- **GlobalSearch** on Admin/SM/DM/HR/Finance/Telecaller (search leads + orders)
- **Auto check-in attendance on login** (no manual click needed)
- **Hire approval auto-notifies** HR + new employee
- **Sales Funnel** + **CLV Top 50** analytics
- Backend: `/notifications/*`, `/analytics/funnel`, `/activity-feed`

### Test Results (iteration 10)
- Backend: 25/25 pytest passed (100%)
- Frontend: 8/8 dashboards verified after compile fix in SocialMediaDashboard.js by testing agent
- 30+ new endpoints, 4 new reusable components

### Skipped (per user instruction)
- ~~server.py refactor~~ (now 3438 lines — recommended for future)
- ~~WhatsApp OpenClaw integration~~



### Batch 1 Complete: P0 fixes & broken connections
- Content Developer login fixed (seed drops legacy collections; force-creates contentdev@celestaglow.com)
- Deleted dead dashboards: EditorDashboard.js, VideographerDashboard.js, GraphicDesignerDashboard.js
- HR Complaints tab restored to TabsList (was broken)
- SM "Today Hire" tab wired to real telecaller candidates (backend filtered)
- DM "New Hiring" tab wired to real agent candidates
- Content Strategist hardcoded videographer/editor → uses content_developer dropdown
- New reusable components: MonthFilter.js + AttendanceCheckIn.js
- Backend new endpoints: /attendance/check-in, /check-out, /today; /hiring/candidates role-filtered; /call-logs/all unified; PUT/DELETE /campaigns; PUT /campaign-leads
- HR: Today's attendance summary cards (Present/Half/Absent/Leave) + unified Call Logs tab
- All 15 dashboards: AttendanceCheckIn in header
- SM/DM/Finance dashboards: MonthFilter integrated
- Digital Marketing: campaign edit/delete + lead status updates

### Test Results (iteration 9)
- Backend: 27/27 pytest passed (100%)
- Frontend: 15/15 dashboards load (after testing-agent fixed compile error in SocialMediaDashboard)

## Still Pending — Per-Dashboard Feature Gaps (Backlog)
- HR: Leave Balance, Birthday/Anniversary reminders, Resignation tracking, Document PDF/preview
- Finance: GST/Tax, Bank reconciliation, Vendor ledger, Excel/PDF export
- Inventory: Stock-level mgmt, low-stock alerts, PO/Vendor, Returns/RTO
- Digital Marketing: Platform breakdown, CPL/ROI/CTR, ad-spend tracking
- Social Media: Content calendar, Influencer add/edit, post analytics, competitor tracking
- Content Developer: Today's Shoot Plan, deadline tracker, file upload, feedback loop, portfolio
- Content Strategist: content pillar visibility, history archive
- Telecaller: targets, leaderboard, customer history search, bulk CSV import
- Agent: leaderboard, targets, customer history, GPS check-in
- Global: CLV tracking, leaderboards, notification bell, activity feed, global search, CSV export

## Skipped (per user instruction)
- server.py refactor
- WhatsApp OpenClaw integration
