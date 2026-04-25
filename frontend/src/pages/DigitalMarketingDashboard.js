import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { LogOut, Loader2, Megaphone, Users, TrendingUp, Target, Plus } from "lucide-react";
import RoleGuidelines from "../components/RoleGuidelines";
import MonthFilter, { filterByMonth } from "../components/MonthFilter";
import AttendanceCheckIn from "../components/AttendanceCheckIn";
import NotificationBell from "../components/NotificationBell";

const API = "/api";
const MONTHS = [{v:"1",l:"Jan"},{v:"2",l:"Feb"},{v:"3",l:"Mar"},{v:"4",l:"Apr"},{v:"5",l:"May"},{v:"6",l:"Jun"},{v:"7",l:"Jul"},{v:"8",l:"Aug"},{v:"9",l:"Sep"},{v:"10",l:"Oct"},{v:"11",l:"Nov"},{v:"12",l:"Dec"}];

export default function DigitalMarketingDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [campaigns, setCampaigns] = useState([]);
  const [leads, setLeads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCampaign, setShowCampaign] = useState(false);
  const [showLead, setShowLead] = useState(false);
  const [campForm, setCampForm] = useState({name:"",manager:"",objective:"",budget:0,status:"running",platform:"facebook"});
  const [analytics, setAnalytics] = useState({platforms:[],summary:{}});
  const [platformGroups, setPlatformGroups] = useState([]);
  const [metricsCampaign, setMetricsCampaign] = useState(null);
  const [metricsList, setMetricsList] = useState([]);
  const [metricsTotals, setMetricsTotals] = useState({});
  const [showMetric, setShowMetric] = useState(false);
  const [metricForm, setMetricForm] = useState({date:new Date().toISOString().slice(0,10),leads:0,impressions:0,messages:0,clicks:0,spend:0,conversions:0,reach:0,engagement:0,notes:""});
  const [leadForm, setLeadForm] = useState({campaign_id:"",name:"",phone:"",email:"",type:"customer",department:"sales_manager",notes:""});
  const [month, setMonth] = useState((new Date().getMonth()+1).toString());
  const [year, setYear] = useState(new Date().getFullYear().toString());

  const updateLeadStatus = async (lid, status) => { try { await axios.put(`${API}/campaign-leads/${lid}`,{status}); toast.success("Updated"); fetchData(); } catch { toast.error("Failed"); } };
  const updateCampaignStatus = async (cid, status) => { try { await axios.put(`${API}/campaigns/${cid}`,{status}); toast.success("Updated"); fetchData(); } catch { toast.error("Failed"); } };
  const deleteCampaign = async (cid) => { if(!window.confirm("Delete?"))return; try { await axios.delete(`${API}/campaigns/${cid}`); toast.success("Deleted"); fetchData(); } catch { toast.error("Failed"); } };

  const fetchData = useCallback(async () => {
    try {
      const [c, l, a, p] = await Promise.all([
        axios.get(`${API}/campaigns`).catch(()=>({data:{campaigns:[]}})),
        axios.get(`${API}/campaign-leads`).catch(()=>({data:{leads:[]}})),
        axios.get(`${API}/campaigns/analytics`).catch(()=>({data:{platforms:[],summary:{}}})),
        axios.get(`${API}/campaigns/by-platform`).catch(()=>({data:{groups:[]}}))
      ]);
      setCampaigns(c.data.campaigns||[]); setLeads(l.data.leads||[]); setAnalytics(a.data);
      setPlatformGroups(p.data.groups||[]);
    } catch {}

    const loadMetricsForCampaign = async (camp) => {
      setMetricsCampaign(camp);
      try {
        const r = await axios.get(`${API}/campaigns/${camp.id}/daily-metrics`);
        setMetricsList(r.data.metrics||[]); setMetricsTotals(r.data.totals||{});
      } catch {}
    };
    window.__dmLoadMetrics = loadMetricsForCampaign;
    setLoading(false);
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const createCampaign = async () => {
    if (!campForm.name) return toast.error("Name required");
    try { await axios.post(`${API}/campaigns`, campForm); toast.success("Campaign created!"); setShowCampaign(false); setCampForm({name:"",manager:"",objective:"",budget:0,status:"running"}); fetchData(); } catch (e) { toast.error(e.response?.data?.detail||"Failed"); }
  };
  const createLead = async () => {
    if (!leadForm.name) return toast.error("Name required");
    try { await axios.post(`${API}/campaign-leads`, leadForm); toast.success("Lead added!"); setShowLead(false); setLeadForm({campaign_id:"",name:"",phone:"",email:"",type:"customer",department:"sales_manager",notes:""}); fetchData(); } catch (e) { toast.error(e.response?.data?.detail||"Failed"); }
  };

  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const totalLeads = leads.length;
  const converted = leads.filter(l=>l.status==='converted').length;
  const pending = leads.filter(l=>l.status==='new'||l.status==='pending').length;
  const totalBudget = campaigns.reduce((s,c)=>s+(c.budget||0),0);

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="digital-marketing-dashboard">
      <div className="sticky top-0 z-40 backdrop-blur-xl bg-[#F9F8F6]/80 border-b border-[#E5E3DB]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div><h1 className="font-heading text-xl font-medium text-[#2C3531]">Celesta <span className="text-[#3B5249] font-semibold">Glow</span></h1><p className="text-xs text-[#59615D] uppercase tracking-[0.15em]">Digital Marketing - {user.name}</p></div>
          <div className="flex items-center gap-2"><NotificationBell /><AttendanceCheckIn /><Button variant="outline" onClick={logout} className="rounded-full border-[#E5E3DB] text-sm"><LogOut className="w-4 h-4 mr-1"/>Logout</Button></div>
        </div>
      </div>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6">
        <RoleGuidelines role="digital_marketing_manager" />
        <MonthFilter month={month} year={year} onMonthChange={setMonth} onYearChange={setYear} />
        <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-6">
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4"><Megaphone className="w-4 h-4 text-[#3B5249] mb-1"/><p className="font-heading text-xl font-bold">{campaigns.length}</p><p className="text-[10px] text-[#59615D] uppercase">Campaigns</p></div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4"><Users className="w-4 h-4 text-[#D4A373] mb-1"/><p className="font-heading text-xl font-bold">{totalLeads}</p><p className="text-[10px] text-[#59615D] uppercase">Total Leads</p></div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4"><TrendingUp className="w-4 h-4 text-[#6B8E6B] mb-1"/><p className="font-heading text-xl font-bold">{converted}</p><p className="text-[10px] text-[#59615D] uppercase">Converted</p></div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4"><Target className="w-4 h-4 text-[#A66E4E] mb-1"/><p className="font-heading text-xl font-bold">{pending}</p><p className="text-[10px] text-[#59615D] uppercase">Pending</p></div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4"><p className="font-heading text-xl font-bold">Rs.{totalBudget}</p><p className="text-[10px] text-[#59615D] uppercase">Budget</p></div>
        </div>

        <Tabs defaultValue="campaigns" className="space-y-4">
          <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1 h-auto flex-wrap">
            <TabsTrigger value="campaigns" className="rounded-full text-[11px] data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-3">Campaigns</TabsTrigger>
            <TabsTrigger value="leads" className="rounded-full text-[11px] data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-3">Leads ({totalLeads})</TabsTrigger>
            <TabsTrigger value="reports" className="rounded-full text-[11px] data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-3">Reports</TabsTrigger>
            <TabsTrigger value="analytics" className="rounded-full text-[11px] data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-3" data-testid="dm-tab-analytics">Analytics</TabsTrigger>
            <TabsTrigger value="metrics" className="rounded-full text-[11px] data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-3" data-testid="dm-tab-metrics">Daily Metrics</TabsTrigger>
            <TabsTrigger value="platforms" className="rounded-full text-[11px] data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-3" data-testid="dm-tab-platforms">Meta vs Google</TabsTrigger>
          </TabsList>

          {/* CAMPAIGNS */}
          <TabsContent value="campaigns"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
            <div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Campaigns</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowCampaign(true)} data-testid="add-campaign-btn"><Plus className="w-3 h-3 mr-1"/>New Campaign</Button></div>
            {campaigns.length===0?<p className="text-center py-8 text-[#59615D] text-sm">No campaigns yet</p>:
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">{campaigns.map(c=>(
              <div key={c.id} className="border border-[#E5E3DB] rounded-xl p-4">
                <div className="flex justify-between items-start mb-2"><p className="font-heading font-medium">{c.name}</p>
                  <div className="flex gap-1 items-center">
                    <Select value={c.status} onValueChange={v=>updateCampaignStatus(c.id,v)}><SelectTrigger className="h-6 w-20 text-[9px] rounded-full"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="running">Running</SelectItem><SelectItem value="paused">Paused</SelectItem><SelectItem value="completed">Completed</SelectItem></SelectContent></Select>
                    <Button size="sm" variant="ghost" className="h-5 w-5 p-0 text-red-400" onClick={()=>deleteCampaign(c.id)}><span className="text-xs">×</span></Button>
                  </div>
                </div>
                <p className="text-xs text-[#59615D] mb-2">{c.objective}</p>
                <div className="grid grid-cols-3 gap-2 text-center">
                  <div className="bg-[#F9F8F6] rounded-lg p-1.5"><p className="text-[9px] text-[#59615D]">Budget</p><p className="font-semibold text-xs">Rs.{c.budget}</p></div>
                  <div className="bg-[#F9F8F6] rounded-lg p-1.5"><p className="text-[9px] text-[#59615D]">Leads</p><p className="font-semibold text-xs">{c.leads_generated}</p></div>
                  <div className="bg-[#F9F8F6] rounded-lg p-1.5"><p className="text-[9px] text-[#59615D]">Conv.</p><p className="font-semibold text-xs">{c.conversions}</p></div>
                </div>
              </div>
            ))}</div>}
          </div></TabsContent>

          {/* LEADS */}
          <TabsContent value="leads"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
            <div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Campaign Leads ({totalLeads})</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowLead(true)}><Plus className="w-3 h-3 mr-1"/>Add Lead</Button></div>
            <div className="grid grid-cols-4 gap-3 mb-4">
              {[{l:"SM Leads",v:leads.filter(l=>l.department==='sales_manager').length},{l:"DM Leads",v:leads.filter(l=>l.department==='district_manager').length},{l:"HR Leads",v:leads.filter(l=>l.department==='hr_manager'||l.department==='hiring').length},{l:"Converted",v:converted}].map((s,i)=>(
                <div key={i} className="bg-[#F9F8F6] rounded-lg p-2 text-center"><p className="text-[9px] text-[#59615D] uppercase">{s.l}</p><p className="font-heading text-lg font-bold">{s.v}</p></div>
              ))}
            </div>
            {leads.length===0?<p className="text-center py-6 text-[#59615D] text-sm">No leads</p>:
            <div className="space-y-2">{leads.map(l=>(
              <div key={l.id} className="border border-[#E5E3DB] rounded-lg p-3 flex justify-between items-center">
                <div><p className="font-medium text-xs">{l.name} <Badge variant="outline" className="text-[8px] capitalize">{l.type}</Badge></p><p className="text-[10px] text-[#59615D]">{l.phone} | Dept: {l.department?.replace(/_/g," ")}</p></div>
                <Select value={l.status||'new'} onValueChange={v=>updateLeadStatus(l.id,v)}><SelectTrigger className="h-7 w-24 text-[9px] rounded-full"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="new">New</SelectItem><SelectItem value="contacted">Contacted</SelectItem><SelectItem value="converted">Converted</SelectItem><SelectItem value="rejected">Rejected</SelectItem></SelectContent></Select>
              </div>
            ))}</div>}
          </div></TabsContent>

          {/* REPORTS */}
          <TabsContent value="reports"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
            <h3 className="font-heading text-lg font-medium mb-4">Performance Report</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
              <div className="bg-[#F9F8F6] rounded-xl p-4 text-center"><p className="text-[10px] text-[#59615D] uppercase">Total Campaigns</p><p className="font-heading text-2xl font-bold">{campaigns.length}</p></div>
              <div className="bg-[#F9F8F6] rounded-xl p-4 text-center"><p className="text-[10px] text-[#59615D] uppercase">Total Budget</p><p className="font-heading text-2xl font-bold">Rs.{totalBudget}</p></div>
              <div className="bg-[#F9F8F6] rounded-xl p-4 text-center"><p className="text-[10px] text-[#59615D] uppercase">Total Leads</p><p className="font-heading text-2xl font-bold">{totalLeads}</p></div>
              <div className="bg-[#F9F8F6] rounded-xl p-4 text-center"><p className="text-[10px] text-[#59615D] uppercase">Conversion Rate</p><p className="font-heading text-2xl font-bold">{totalLeads?Math.round(converted/totalLeads*100):0}%</p></div>
            </div>
            <h4 className="font-heading text-sm font-medium mb-2">Department Distribution</h4>
            <div className="space-y-1">{["sales_manager","district_manager","hr_manager","hiring"].map(dept=>{const count=leads.filter(l=>l.department===dept).length;return count>0?(<div key={dept} className="flex justify-between items-center bg-[#F9F8F6] rounded-lg p-2"><span className="text-xs capitalize">{dept.replace(/_/g," ")}</span><span className="font-semibold text-xs">{count} leads</span></div>):null;})}</div>
          </div></TabsContent>

          {/* ANALYTICS */}
          <TabsContent value="analytics"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
            <h3 className="font-heading text-lg font-medium mb-4">Platform Analytics — CPL / Conversion Rate / Spend</h3>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-4">
              <div className="bg-[#F9F8F6] rounded-xl p-3 text-center"><p className="text-[9px] uppercase">Total Spend</p><p className="font-heading text-xl font-bold text-[#3B5249]">Rs.{analytics.summary?.total_spend||0}</p></div>
              <div className="bg-[#F9F8F6] rounded-xl p-3 text-center"><p className="text-[9px] uppercase">Total Leads</p><p className="font-heading text-xl font-bold">{analytics.summary?.total_leads||0}</p></div>
              <div className="bg-[#F9F8F6] rounded-xl p-3 text-center"><p className="text-[9px] uppercase">Conversions</p><p className="font-heading text-xl font-bold text-[#6B8E6B]">{analytics.summary?.total_conversions||0}</p></div>
              <div className="bg-[#F9F8F6] rounded-xl p-3 text-center"><p className="text-[9px] uppercase">Overall CPL</p><p className="font-heading text-xl font-bold text-[#A66E4E]">Rs.{analytics.summary?.overall_cpl||0}</p></div>
              <div className="bg-[#F9F8F6] rounded-xl p-3 text-center"><p className="text-[9px] uppercase">Overall CVR</p><p className="font-heading text-xl font-bold text-[#D4A373]">{analytics.summary?.overall_cvr||0}%</p></div>
            </div>
            {(analytics.platforms||[]).length === 0 ? <p className="text-center py-4 text-[#59615D] text-sm">No platform data yet — add platform when creating campaigns</p> :
              <div className="overflow-x-auto"><table className="w-full text-xs"><thead><tr className="bg-[#F9F8F6]">{["Platform","Spend","Leads","Conversions","CPL","Conv. Rate"].map(h=><th key={h} className="p-2 text-left text-[9px] uppercase">{h}</th>)}</tr></thead>
                <tbody>{(analytics.platforms||[]).map(p=>(
                  <tr key={p.platform} className="border-b" data-testid={`platform-${p.platform}`}><td className="p-2 font-medium capitalize">{p.platform}</td><td className="p-2">Rs.{p.spend}</td><td className="p-2">{p.leads}</td><td className="p-2">{p.conversions}</td><td className="p-2">Rs.{p.cpl}</td><td className="p-2">{p.conversion_rate}%</td></tr>
                ))}</tbody></table></div>}
          </div></TabsContent>

          {/* DAILY METRICS — per campaign per day */}
          <TabsContent value="metrics"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
            <h3 className="font-heading text-lg font-medium mb-3">Daily Metrics Tracker</h3>
            <p className="text-[10px] text-[#59615D] mb-3">Pick a campaign, then log metrics per day (leads/impressions/messages/clicks/spend/conversions).</p>
            <Select value={metricsCampaign?.id||""} onValueChange={async(v)=>{const c=campaigns.find(x=>x.id===v); if(c){setMetricsCampaign(c); try{const r=await axios.get(`${API}/campaigns/${v}/daily-metrics`); setMetricsList(r.data.metrics||[]); setMetricsTotals(r.data.totals||{});}catch{}}}}><SelectTrigger className="rounded-xl mb-3" data-testid="metrics-camp-select"><SelectValue placeholder="Select campaign"/></SelectTrigger><SelectContent>{campaigns.map(c=><SelectItem key={c.id} value={c.id}>{c.name} ({c.platform||'—'})</SelectItem>)}</SelectContent></Select>
            {metricsCampaign && <>
              <div className="flex justify-between items-center mb-3"><h4 className="font-medium text-sm">{metricsCampaign.name}</h4><Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowMetric(true)} data-testid="add-metric-btn"><Plus className="w-3 h-3 mr-1"/>Log Today's Metrics</Button></div>
              <div className="grid grid-cols-3 md:grid-cols-6 gap-2 mb-3">
                {[{l:"Leads",v:metricsTotals.leads||0},{l:"Impressions",v:metricsTotals.impressions||0},{l:"Messages",v:metricsTotals.messages||0},{l:"Clicks",v:metricsTotals.clicks||0},{l:"Spend",v:`Rs.${metricsTotals.spend||0}`},{l:"Conversions",v:metricsTotals.conversions||0}].map(s=>(
                  <div key={s.l} className="bg-[#F9F8F6] rounded-lg p-2 text-center"><p className="text-[9px] uppercase">{s.l}</p><p className="font-heading text-sm font-bold">{s.v}</p></div>
                ))}
              </div>
              <p className="text-[10px] text-[#A66E4E] mb-2">CTR: {metricsTotals.ctr||0}% | CPL: Rs.{metricsTotals.cpl||0}</p>
              {metricsList.length===0?<p className="text-center py-4 text-[#59615D] text-sm">No daily metrics yet</p>:
                <div className="overflow-x-auto"><table className="w-full text-xs"><thead><tr className="bg-[#F9F8F6]">{["Date","Leads","Impr","Msgs","Clicks","Spend","Conv"].map(h=><th key={h} className="p-2 text-left text-[9px] uppercase">{h}</th>)}</tr></thead>
                  <tbody>{metricsList.map(m=>(
                    <tr key={m.id} className="border-b" data-testid={`metric-${m.date}`}><td className="p-2 font-medium">{m.date}</td><td className="p-2">{m.leads}</td><td className="p-2">{m.impressions}</td><td className="p-2">{m.messages}</td><td className="p-2">{m.clicks}</td><td className="p-2">Rs.{m.spend}</td><td className="p-2">{m.conversions}</td></tr>
                  ))}</tbody></table></div>}
            </>}
          </div></TabsContent>

          {/* META vs GOOGLE GROUPED */}
          <TabsContent value="platforms"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
            <h3 className="font-heading text-lg font-medium mb-4">Campaigns by Platform Family (Meta / Google / Other)</h3>
            {platformGroups.length===0?<p className="text-center py-6 text-[#59615D] text-sm">No campaigns. Create campaign with platform set to FB/IG/Google/YouTube.</p>:
              <div className="space-y-3">{platformGroups.map(g=>(
                <div key={g.platform} className={`border-2 rounded-xl p-4 ${g.platform==='meta'?'border-blue-300 bg-blue-50':g.platform==='google'?'border-green-300 bg-green-50':'border-[#E5E3DB]'}`} data-testid={`platform-group-${g.platform}`}>
                  <div className="flex justify-between items-center mb-3"><h4 className="font-heading text-base font-bold uppercase">{g.platform==='meta'?'📘 META (Facebook + Instagram + WhatsApp)':g.platform==='google'?'🔴 GOOGLE (Google Ads + YouTube)':g.platform.toUpperCase()}</h4><Badge className="text-[10px]">{g.campaigns.length} campaigns</Badge></div>
                  <div className="grid grid-cols-2 md:grid-cols-5 gap-2 mb-3">
                    <div className="bg-white rounded-lg p-2"><p className="text-[9px] uppercase">Spend</p><p className="font-heading text-base font-bold">Rs.{g.total_spend}</p></div>
                    <div className="bg-white rounded-lg p-2"><p className="text-[9px] uppercase">Leads</p><p className="font-heading text-base font-bold">{g.total_leads}</p></div>
                    <div className="bg-white rounded-lg p-2"><p className="text-[9px] uppercase">Impressions</p><p className="font-heading text-base font-bold">{g.total_impressions}</p></div>
                    <div className="bg-white rounded-lg p-2"><p className="text-[9px] uppercase">Messages</p><p className="font-heading text-base font-bold">{g.total_messages}</p></div>
                    <div className="bg-white rounded-lg p-2"><p className="text-[9px] uppercase">Conversions</p><p className="font-heading text-base font-bold">{g.total_conversions}</p></div>
                  </div>
                  <div className="space-y-1">{g.campaigns.map(c=>(
                    <div key={c.id} className="flex justify-between items-center bg-white rounded-lg p-2 text-xs">
                      <span><span className="font-medium">{c.name}</span> <Badge variant="outline" className="text-[8px] ml-1 capitalize">{c.platform}</Badge></span>
                      <span className="text-[10px] text-[#59615D]">Budget: Rs.{c.budget||0} | Spend: Rs.{c.spend||0} | Leads: {c.leads_count||0}</span>
                    </div>
                  ))}</div>
                </div>
              ))}</div>}
          </div></TabsContent>
        </Tabs>
      </div>

      {/* Metric Log Dialog */}
      <Dialog open={showMetric} onOpenChange={setShowMetric}><DialogContent className="rounded-2xl max-h-[85vh] overflow-y-auto" data-testid="metric-dialog"><DialogHeader><DialogTitle className="font-heading">Log Daily Metrics — {metricsCampaign?.name}</DialogTitle></DialogHeader>
        <div className="space-y-2">
          <div><Label className="text-xs">Date</Label><Input type="date" value={metricForm.date} onChange={e=>setMetricForm(f=>({...f,date:e.target.value}))} className="rounded-xl" data-testid="metric-date-input"/></div>
          <div className="grid grid-cols-2 gap-2">
            <div><Label className="text-xs">Leads</Label><Input type="number" value={metricForm.leads} onChange={e=>setMetricForm(f=>({...f,leads:e.target.value}))} className="rounded-xl" data-testid="metric-leads-input"/></div>
            <div><Label className="text-xs">Impressions</Label><Input type="number" value={metricForm.impressions} onChange={e=>setMetricForm(f=>({...f,impressions:e.target.value}))} className="rounded-xl"/></div>
            <div><Label className="text-xs">Messages</Label><Input type="number" value={metricForm.messages} onChange={e=>setMetricForm(f=>({...f,messages:e.target.value}))} className="rounded-xl"/></div>
            <div><Label className="text-xs">Clicks</Label><Input type="number" value={metricForm.clicks} onChange={e=>setMetricForm(f=>({...f,clicks:e.target.value}))} className="rounded-xl"/></div>
            <div><Label className="text-xs">Spend (Rs.)</Label><Input type="number" value={metricForm.spend} onChange={e=>setMetricForm(f=>({...f,spend:e.target.value}))} className="rounded-xl"/></div>
            <div><Label className="text-xs">Conversions</Label><Input type="number" value={metricForm.conversions} onChange={e=>setMetricForm(f=>({...f,conversions:e.target.value}))} className="rounded-xl"/></div>
            <div><Label className="text-xs">Reach</Label><Input type="number" value={metricForm.reach} onChange={e=>setMetricForm(f=>({...f,reach:e.target.value}))} className="rounded-xl"/></div>
            <div><Label className="text-xs">Engagement</Label><Input type="number" value={metricForm.engagement} onChange={e=>setMetricForm(f=>({...f,engagement:e.target.value}))} className="rounded-xl"/></div>
          </div>
          <Input placeholder="Notes" value={metricForm.notes} onChange={e=>setMetricForm(f=>({...f,notes:e.target.value}))} className="rounded-xl"/>
          <Button onClick={async()=>{if(!metricsCampaign)return toast.error("Select campaign");try{await axios.post(`${API}/campaigns/${metricsCampaign.id}/daily-metrics`,metricForm); toast.success("Metrics logged"); setShowMetric(false); const r=await axios.get(`${API}/campaigns/${metricsCampaign.id}/daily-metrics`); setMetricsList(r.data.metrics||[]); setMetricsTotals(r.data.totals||{}); fetchData();}catch{toast.error("Failed");}}} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="metric-submit">Save Metrics</Button>
        </div>
      </DialogContent></Dialog>

      {/* CREATE CAMPAIGN */}
      <Dialog open={showCampaign} onOpenChange={setShowCampaign}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">New Campaign</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div><Label className="text-xs">Campaign Name</Label><Input value={campForm.name} onChange={e=>setCampForm(f=>({...f,name:e.target.value}))} className="rounded-xl" data-testid="campaign-name-input"/></div>
          <div><Label className="text-xs">Manager</Label><Input value={campForm.manager} onChange={e=>setCampForm(f=>({...f,manager:e.target.value}))} className="rounded-xl"/></div>
          <div><Label className="text-xs">Objective</Label><Textarea value={campForm.objective} onChange={e=>setCampForm(f=>({...f,objective:e.target.value}))} className="rounded-xl"/></div>
          <div><Label className="text-xs">Platform</Label><Select value={campForm.platform} onValueChange={v=>setCampForm(f=>({...f,platform:v}))}><SelectTrigger className="rounded-xl" data-testid="campaign-platform-select"><SelectValue/></SelectTrigger><SelectContent>{["facebook","instagram","google","youtube","linkedin","whatsapp","other"].map(p=><SelectItem key={p} value={p} className="capitalize">{p}</SelectItem>)}</SelectContent></Select></div>
          <div><Label className="text-xs">Budget (Rs.)</Label><Input type="number" value={campForm.budget} onChange={e=>setCampForm(f=>({...f,budget:Number(e.target.value)}))} className="rounded-xl"/></div>
          <Button onClick={createCampaign} className="w-full rounded-full bg-[#3B5249] text-white">Create Campaign</Button>
        </div>
      </DialogContent></Dialog>

      {/* ADD LEAD */}
      <Dialog open={showLead} onOpenChange={setShowLead}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Add Campaign Lead</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div><Label className="text-xs">Campaign</Label><Select value={leadForm.campaign_id} onValueChange={v=>setLeadForm(f=>({...f,campaign_id:v}))}><SelectTrigger className="rounded-xl"><SelectValue placeholder="Select campaign"/></SelectTrigger><SelectContent>{campaigns.map(c=><SelectItem key={c.id} value={c.id}>{c.name}</SelectItem>)}</SelectContent></Select></div>
          <div><Label className="text-xs">Name</Label><Input value={leadForm.name} onChange={e=>setLeadForm(f=>({...f,name:e.target.value}))} className="rounded-xl"/></div>
          <div><Label className="text-xs">Phone</Label><Input value={leadForm.phone} onChange={e=>setLeadForm(f=>({...f,phone:e.target.value}))} className="rounded-xl"/></div>
          <div><Label className="text-xs">Type</Label><Select value={leadForm.type} onValueChange={v=>setLeadForm(f=>({...f,type:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="customer">Customer Lead</SelectItem><SelectItem value="hiring">Hiring Lead</SelectItem></SelectContent></Select></div>
          <div><Label className="text-xs">Send to Department</Label><Select value={leadForm.department} onValueChange={v=>setLeadForm(f=>({...f,department:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="sales_manager">Sales Manager</SelectItem><SelectItem value="district_manager">District Manager</SelectItem><SelectItem value="hr_manager">HR Manager</SelectItem><SelectItem value="hiring">Hiring</SelectItem></SelectContent></Select></div>
          <Button onClick={createLead} className="w-full rounded-full bg-[#3B5249] text-white">Add Lead</Button>
        </div>
      </DialogContent></Dialog>
    </div>
  );
}
