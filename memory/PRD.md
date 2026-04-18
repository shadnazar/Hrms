# Celesta Glow CRM - PRD

## Architecture
React 18 + FastAPI + MongoDB + Emergent Object Storage + Gemini AI + SMTP

## 12 Roles
Admin, Sales Manager, District Manager, Telecaller, Agent, Finance Manager, HR Manager, Social Media Manager, In-House Telecaller, Content Strategist, Videographer, Editor

## Access Control
- **SM** → Telecallers ONLY (no agents access)
- **DM** → Agents ONLY (no telecallers access)
- **SMM** → Content production team + influencer outreach data
- **HR** → All employees + hiring pipeline from in-house telecallers

## Revenue & P&L
- Revenue counts **delivered** orders only (not confirmed)
- P&L: CRM Revenue + External (Amazon/Flipkart/Website/Offline) - Settlement - Expenses - Salary - Commissions
- Available on Admin + Finance Manager dashboards

## Salary & Payroll
- Every employee has salary + incentive fields (required at creation)
- Payroll: Basic + Incentive + Bonus + Commission - Deductions - Advance Deductions
- Advance system: advance/emergency/custom with auto-debit from finance
- Month-wise filter pills (Jan-Dec)

## Content Workflow (SM)
- Create Content Pillars → Add Scripts per pillar (P1/P2/P3 priority)
- Assign scripts to Videographer + Video Editor + Graphic Designer (names shown in dropdown)
- Production Pipeline: Draft → In Production → Completed → Posted (with link)
- SM can "Mark Posted" with post link
- SM can assign tasks directly to any content team member
- Videographer/Editor/Designer see assigned tasks on their dashboards

## In-House Telecaller (Dual Role)
- **Influencer Outreach**: Find nano/micro/medium influencers, track contacted/responded/converted/product_sent
- **HR Hiring Support**: Track hiring pipeline — contacted/interested/interviewed/hired
- Daily activity visible to Social Media Manager (influencer) and HR Manager (hiring)

## 15-Minute Callback Rule
- When telecaller logs a call, system sets 15-min callback timer
- Lead card shows "CALLBACK IN 15 MIN" alert (or "OVERDUE" if missed)
- Clears when status = ordered/delivered/not_interested

## Role Guidelines
- Every dashboard has collapsible "My Role" section
- Shows: mission, daily tasks (numbered), pro tips, KPIs
- All 11 roles covered with business-expert-level guidance

## Hard Reset
- Password: AMVPA2478F@123 (48-hour delay with cancel/execute-now)
- Delete operations: XYCDF6F@123

## Credentials
- Admin: admin@celestaglow.com / admin123
- SM: salesmanager@celestaglow.com / sm123
- DM: manager1@celestaglow.com / mgr123
- TC: telecaller1-3@celestaglow.com / tc123
- Agent: agent1-3@celestaglow.com / agent123
- Finance: finance@celestaglow.com / fin123
- HR: hrmanager@celestaglow.com / hr123
- Social Media: socialmedia@celestaglow.com / social123
- In-House TC: inhouse1-2@celestaglow.com / ih123
- Content Strategist: contentstrat@celestaglow.com / cs123
- Videographer: videographer@celestaglow.com / vid123
- Editor: editor@celestaglow.com / ed123
- Graphic Designer: designer@celestaglow.com / gd123

## Backlog
- WhatsApp OpenClaw Integration (Future)
- Backend refactoring (server.py ~2400 lines → sub-modules)
