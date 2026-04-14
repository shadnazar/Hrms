import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Textarea } from "@/components/ui/textarea";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { LogOut, Users, ShoppingBag, IndianRupee, Phone, UserCheck, Briefcase, MapPin, Loader2, TrendingUp, BarChart3, Wallet, CreditCard, Plus, Check, X, ClipboardList, BookOpen } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from "recharts";

const API = "/api";
const COLORS = ["#3B5249", "#A66E4E", "#6B8E6B", "#D4A373", "#B75D69"];

export default function AdminCRMPanel() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [stats, setStats] = useState({});
  const [leads, setLeads] = useState([]);
  const [orders, setOrders] = useState([]);
  const [telecallers, setTelecallers] = useState([]);
  const [managers, setManagers] = useState([]);
  const [salesManagers, setSalesManagers] = useState([]);
  const [agents, setAgents] = useState([]);
  const [financeManagers, setFinanceManagers] = useState([]);
  const [hrTeam, setHrTeam] = useState([]);
  const [fundRequests, setFundRequests] = useState([]);
  const [expenses, setExpenses] = useState([]);
  const [payroll, setPayroll] = useState([]);
  const [investments, setInvestments] = useState([]);
  const [content, setContent] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [showExpense, setShowExpense] = useState(false);
  const [showPayroll, setShowPayroll] = useState(false);
  const [showInvestment, setShowInvestment] = useState(false);
  const [showHrMember, setShowHrMember] = useState(false);
  const [showContent, setShowContent] = useState(false);
  const [expenseForm, setExpenseForm] = useState({ title: "", amount: 0, category: "general", description: "" });
  const [payrollForm, setPayrollForm] = useState({ user_id: "", user_name: "", user_role: "", month: "", year: "", basic_salary: 0, bonus: 0, deductions: 0, commission: 0 });
  const [investForm, setInvestForm] = useState({ title: "", amount: 0, source: "", date: "", notes: "" });
  const [hrForm, setHrForm] = useState({ name: "", role_title: "", email: "", phone: "", department: "", salary: 0 });
  const [contentForm, setContentForm] = useState({ title: "", type: "", platform: "", assigned_to: "", budget: 0, status: "draft" });

  const fetchData = useCallback(async () => {
    try {
      const results = await Promise.all([
        axios.get(`${API}/dashboard/stats`), axios.get(`${API}/leads`), axios.get(`${API}/orders`),
        axios.get(`${API}/telecallers`), axios.get(`${API}/managers`), axios.get(`${API}/agents`),
        axios.get(`${API}/fund-requests`), axios.get(`${API}/expenses`), axios.get(`${API}/payroll`),
        axios.get(`${API}/investments`), axios.get(`${API}/hr-team`), axios.get(`${API}/content`),
        axios.get(`${API}/sales-managers`), axios.get(`${API}/finance-managers`)
      ]);
      setStats(results[0].data.stats); setLeads(results[1].data.leads); setOrders(results[2].data.orders);
      setTelecallers(results[3].data.telecallers); setManagers(results[4].data.managers); setAgents(results[5].data.agents);
      setFundRequests(results[6].data.fund_requests); setExpenses(results[7].data.expenses); setPayroll(results[8].data.payroll);
      setInvestments(results[9].data.investments); setHrTeam(results[10].data.hr_team); setContent(results[11].data.content);
      setSalesManagers(results[12].data.sales_managers); setFinanceManagers(results[13].data.finance_managers);
    } catch (err) { console.error(err); }
    setLoading(false);
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const approveFund = async (id, status) => { try { await axios.put(`${API}/fund-requests/${id}/approve`, {status}); toast.success("Updated"); fetchData(); } catch { toast.error("Failed"); } };
  const approveExpense = async (id, status) => { try { await axios.put(`${API}/expenses/${id}/approve`, {status}); toast.success("Updated"); fetchData(); } catch { toast.error("Failed"); } };
  const handleExpense = async () => { if (!expenseForm.title) return toast.error("Title required"); try { await axios.post(`${API}/expenses`, {...expenseForm,amount:Number(expenseForm.amount)}); toast.success("Created"); setShowExpense(false); fetchData(); } catch { toast.error("Failed"); } };
  const handlePayroll = async () => { if (!payrollForm.user_id) return toast.error("Select employee"); try { await axios.post(`${API}/payroll`, {...payrollForm,basic_salary:Number(payrollForm.basic_salary),bonus:Number(payrollForm.bonus),deductions:Number(payrollForm.deductions),commission:Number(payrollForm.commission)}); toast.success("Created"); setShowPayroll(false); fetchData(); } catch { toast.error("Failed"); } };
  const handleInvestment = async () => { try { await axios.post(`${API}/investments`, {...investForm,amount:Number(investForm.amount)}); toast.success("Added"); setShowInvestment(false); fetchData(); } catch { toast.error("Failed"); } };
  const handleHrMember = async () => { if (!hrForm.name) return toast.error("Name required"); try { await axios.post(`${API}/hr-team`, {...hrForm,salary:Number(hrForm.salary)}); toast.success("Added"); setShowHrMember(false); fetchData(); } catch { toast.error("Failed"); } };
  const handleContent = async () => { try { await axios.post(`${API}/content`, {...contentForm,budget:Number(contentForm.budget)}); toast.success("Added"); setShowContent(false); fetchData(); } catch { toast.error("Failed"); } };
  const processPayroll = async (id) => { try { await axios.put(`${API}/payroll/${id}/process`, {}); toast.success("Processed"); fetchData(); } catch { toast.error("Failed"); } };
  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const allUsers = [...telecallers.map(t=>({...t,role:"telecaller"})),...agents.map(a=>({...a,role:"agent"})),...hrTeam.map(h=>({...h,role:h.role_title}))];
  const leadStatusData = ["new","interested","not_interested","follow_up","converted"].map(s=>({name:s.replace("_"," "),value:leads.filter(l=>l.status===s).length})).filter(d=>d.value>0);
  const orderStatusData = ["pending","confirmed","rejected"].map(s=>({name:s,value:orders.filter(o=>o.status===s).length})).filter(d=>d.value>0);

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="admin-crm-panel">
      <div className="sticky top-0 z-40 backdrop-blur-xl bg-[#F9F8F6]/80 border-b border-[#E5E3DB]">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div><h1 className="font-heading text-2xl font-medium text-[#2C3531]">Celesta <span className="text-[#3B5249] font-semibold">Glow</span></h1><p className="text-xs text-[#59615D] uppercase tracking-[0.15em]">Admin Control Panel</p></div>
          <Button variant="outline" onClick={logout} className="rounded-full border-[#E5E3DB]" data-testid="logout-btn"><LogOut className="w-4 h-4 mr-2"/>Logout</Button>
        </div>
      </div>
      <div className="max-w-7xl mx-auto px-6 py-6">
        {/* Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4 mb-8">
          {[{l:"Leads",v:stats.total_leads||0,i:Phone},{l:"Orders",v:stats.total_orders||0,i:ShoppingBag},{l:"Revenue",v:`Rs.${stats.total_revenue||0}`,i:IndianRupee},{l:"Expenses",v:`Rs.${stats.total_expenses||0}`,i:Wallet},{l:"Investment",v:`Rs.${stats.total_investment||0}`,i:TrendingUp},{l:"Pending",v:stats.pending_fund_requests||0,i:ClipboardList}].map((s,i)=>(
            <div key={i} className="bg-white rounded-2xl border border-[#E5E3DB] p-4 hover:shadow-md transition-all hover:-translate-y-1"><s.i className="w-4 h-4 mb-2 text-[#3B5249]"/><p className="font-heading text-xl font-semibold">{s.v}</p><p className="text-[10px] text-[#59615D] uppercase tracking-wider">{s.l}</p></div>
          ))}
        </div>
        {/* Charts */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
          <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-base font-medium mb-4">Lead Status</h3>{leadStatusData.length>0?<ResponsiveContainer width="100%" height={200}><PieChart><Pie data={leadStatusData} cx="50%" cy="50%" innerRadius={45} outerRadius={75} dataKey="value" label={({name,value})=>`${name}: ${value}`}>{leadStatusData.map((_,i)=><Cell key={i} fill={COLORS[i%COLORS.length]}/>)}</Pie><Tooltip/></PieChart></ResponsiveContainer>:<p className="text-center py-8 text-[#59615D] text-sm">No data</p>}</div>
          <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-base font-medium mb-4">Order Status</h3>{orderStatusData.length>0?<ResponsiveContainer width="100%" height={200}><BarChart data={orderStatusData}><CartesianGrid strokeDasharray="3 3" stroke="#E5E3DB"/><XAxis dataKey="name" tick={{fontSize:12}}/><YAxis tick={{fontSize:12}}/><Tooltip/><Bar dataKey="value" fill="#3B5249" radius={[8,8,0,0]}/></BarChart></ResponsiveContainer>:<p className="text-center py-8 text-[#59615D] text-sm">No data</p>}</div>
        </div>
        <Tabs defaultValue="overview" className="space-y-6">
          <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1 h-auto flex-wrap">
            {[{v:"overview",l:"Users"},{v:"orders",l:"Orders"},{v:"leads",l:"Leads"},{v:"funds",l:"Fund Req"},{v:"expenses",l:"Expenses"},{v:"payroll",l:"Payroll"},{v:"hr",l:"HR Team"},{v:"investments",l:"Invest"},{v:"content",l:"Content"}].map(t=>(
              <TabsTrigger key={t.v} value={t.v} className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-3" data-testid={`admin-tab-${t.v}`}>{t.l}</TabsTrigger>
            ))}
          </TabsList>
          <Input placeholder="Search..." value={search} onChange={e=>setSearch(e.target.value)} className="max-w-xs rounded-xl border-[#E5E3DB]" data-testid="admin-search"/>
          {/* Users */}
          <TabsContent value="overview" className="animate-fade-in space-y-6">
            {[{title:"Sales Managers",data:salesManagers,role:"SM"},{title:"District Managers",data:managers,role:"DM"},{title:"Telecallers",data:telecallers,role:"TC"},{title:"Agents",data:agents,role:"Agent"},{title:"Finance Managers",data:financeManagers,role:"Fin"}].map(section=>(
              <div key={section.title} className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">{section.title} ({section.data.length})</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">{section.data.filter(u=>!search||u.name?.toLowerCase().includes(search.toLowerCase())||u.email?.includes(search)).map(u=>(<div key={u.id} className="border border-[#E5E3DB] rounded-xl p-4"><p className="font-heading font-medium">{u.name}</p><p className="text-xs text-[#59615D]">{u.email}</p>{u.district&&<p className="text-xs text-[#A66E4E] mt-1"><MapPin className="w-3 h-3 inline mr-1"/>{u.area||""}, {u.district}</p>}{(u.commission_earned!==undefined)&&<p className="text-xs mt-1">Commission: Rs.{u.commission_earned||0}</p>}</div>))}</div>
              </div>
            ))}
          </TabsContent>
          {/* Orders */}
          <TabsContent value="orders" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] overflow-x-auto"><div className="p-5 border-b border-[#E5E3DB]"><h3 className="font-heading text-lg font-medium">All Orders ({orders.length})</h3></div>
            <table className="w-full"><thead><tr className="border-b bg-[#F9F8F6]">{["ID","Customer","Phone","Total","Payment","Status","By","Date"].map(h=><th key={h} className="text-left p-4 text-xs uppercase text-[#59615D]">{h}</th>)}</tr></thead>
            <tbody className="divide-y divide-[#E5E3DB]">{orders.filter(o=>!search||o.customer_name?.toLowerCase().includes(search.toLowerCase())||o.id?.includes(search)).map(o=>(<tr key={o.id}><td className="p-4 text-xs font-mono">{o.id}</td><td className="p-4 text-sm">{o.customer_name}</td><td className="p-4 text-sm">{o.customer_phone}</td><td className="p-4 text-sm font-semibold text-[#3B5249]">Rs.{o.total_amount}</td><td className="p-4"><Badge variant="outline" className="text-[10px]">{o.payment_type}</Badge></td><td className="p-4"><Badge className={`text-[10px] ${o.status==="confirmed"?"bg-green-100 text-green-800":o.status==="pending"?"bg-yellow-100 text-yellow-800":"bg-red-100 text-red-800"}`}>{o.status}</Badge></td><td className="p-4 text-xs">{o.created_by_name}</td><td className="p-4 text-xs">{o.created_at?.slice(0,10)}</td></tr>))}</tbody></table>
          </div></TabsContent>
          {/* Leads */}
          <TabsContent value="leads" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] overflow-x-auto"><div className="p-5 border-b border-[#E5E3DB]"><h3 className="font-heading text-lg font-medium">All Leads ({leads.length})</h3></div>
            <table className="w-full"><thead><tr className="border-b bg-[#F9F8F6]">{["Name","Phone","Source","Status","Interest","Repeat Date","Created"].map(h=><th key={h} className="text-left p-4 text-xs uppercase text-[#59615D]">{h}</th>)}</tr></thead>
            <tbody className="divide-y divide-[#E5E3DB]">{leads.filter(l=>!search||l.name?.toLowerCase().includes(search.toLowerCase())||l.phone_number?.includes(search)).map(l=>(<tr key={l.id}><td className="p-4 text-sm font-medium">{l.name}</td><td className="p-4 text-sm">{l.phone_number}</td><td className="p-4"><Badge variant="outline" className="text-[10px]">{l.source}</Badge></td><td className="p-4"><Badge className={`text-[10px] ${l.status==="converted"?"bg-green-100 text-green-800":l.status==="interested"?"bg-blue-100 text-blue-800":"bg-gray-100"}`}>{l.status}</Badge></td><td className="p-4 text-sm">{l.product_interest}</td><td className="p-4 text-xs">{l.next_repeat_order_date||"-"}</td><td className="p-4 text-xs">{l.created_at?.slice(0,10)}</td></tr>))}</tbody></table>
          </div></TabsContent>
          {/* Fund Requests */}
          <TabsContent value="funds" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">Fund Requests</h3>
            <div className="space-y-3">{fundRequests.map(f=>(<div key={f.id} className="border border-[#E5E3DB] rounded-xl p-4 flex justify-between items-center"><div><p className="font-medium">Rs.{f.amount} - {f.category}</p><p className="text-xs text-[#59615D]">{f.requested_by_name} ({f.requested_by_role})</p><p className="text-xs text-[#59615D]">{f.reason}</p></div><div className="flex gap-2 items-center"><Badge className={`text-[10px] ${f.status==="approved"?"bg-green-100 text-green-800":f.status==="rejected"?"bg-red-100 text-red-800":"bg-yellow-100 text-yellow-800"}`}>{f.status}</Badge>{f.status==="pending"&&<><Button size="sm" className="rounded-full text-xs bg-[#6B8E6B] text-white" onClick={()=>approveFund(f.id,"approved")}>Approve</Button><Button size="sm" variant="outline" className="rounded-full text-xs" onClick={()=>approveFund(f.id,"rejected")}>Reject</Button></>}</div></div>))}</div>
          </div></TabsContent>
          {/* Expenses */}
          <TabsContent value="expenses" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Expenses</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white" onClick={()=>setShowExpense(true)} data-testid="add-expense-btn"><Plus className="w-4 h-4 mr-1"/>Add</Button></div>
            <div className="overflow-x-auto"><table className="w-full"><thead><tr className="border-b bg-[#F9F8F6]">{["Date","Title","Category","Amount","By","Proof","Status","Action"].map(h=><th key={h} className="text-left p-3 text-xs uppercase text-[#59615D]">{h}</th>)}</tr></thead>
            <tbody className="divide-y divide-[#E5E3DB]">{expenses.map(e=>(<tr key={e.id}><td className="p-3 text-sm">{e.created_at?.slice(0,10)}</td><td className="p-3 text-sm font-medium">{e.title}</td><td className="p-3"><Badge variant="outline" className="text-[10px]">{e.category}</Badge></td><td className="p-3 text-sm font-semibold">Rs.{e.amount}</td><td className="p-3 text-sm">{e.created_by_name}</td><td className="p-3 text-xs">{e.proof_path?"Yes":"-"}</td><td className="p-3"><Badge className={`text-[10px] ${e.status==="approved"?"bg-green-100 text-green-800":e.status==="rejected"?"bg-red-100 text-red-800":"bg-yellow-100 text-yellow-800"}`}>{e.status}</Badge></td><td className="p-3">{e.status==="pending"&&<div className="flex gap-1"><Button size="sm" className="rounded-full text-xs bg-[#6B8E6B] text-white" onClick={()=>approveExpense(e.id,"approved")}><Check className="w-3 h-3"/></Button><Button size="sm" variant="outline" className="rounded-full text-xs" onClick={()=>approveExpense(e.id,"rejected")}><X className="w-3 h-3"/></Button></div>}</td></tr>))}</tbody></table></div>
          </div></TabsContent>
          {/* Payroll */}
          <TabsContent value="payroll" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Payroll</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white" onClick={()=>setShowPayroll(true)} data-testid="add-payroll-btn"><Plus className="w-4 h-4 mr-1"/>Create</Button></div>
            {payroll.length===0?<p className="text-center py-8 text-[#59615D]">No records</p>:
            <div className="overflow-x-auto"><table className="w-full"><thead><tr className="border-b bg-[#F9F8F6]">{["Employee","Role","Period","Basic","Bonus","Deduct","Comm","Net","Status","Action"].map(h=><th key={h} className="text-left p-3 text-xs uppercase text-[#59615D]">{h}</th>)}</tr></thead>
            <tbody className="divide-y divide-[#E5E3DB]">{payroll.map(p=>(<tr key={p.id}><td className="p-3 text-sm">{p.user_name}</td><td className="p-3"><Badge variant="outline" className="text-[10px]">{p.user_role}</Badge></td><td className="p-3 text-sm">{p.month}/{p.year}</td><td className="p-3 text-sm">Rs.{p.basic_salary}</td><td className="p-3 text-sm text-[#6B8E6B]">+{p.bonus}</td><td className="p-3 text-sm text-[#B75D69]">-{p.deductions}</td><td className="p-3 text-sm">{p.commission}</td><td className="p-3 font-semibold text-[#3B5249]">Rs.{p.net_salary}</td><td className="p-3"><Badge className={`text-[10px] ${p.status==="processed"?"bg-green-100 text-green-800":"bg-yellow-100 text-yellow-800"}`}>{p.status}</Badge></td><td className="p-3">{p.status==="pending"&&<Button size="sm" className="rounded-full text-xs bg-[#6B8E6B] text-white" onClick={()=>processPayroll(p.id)}>Process</Button>}</td></tr>))}</tbody></table></div>}
          </div></TabsContent>
          {/* HR */}
          <TabsContent value="hr" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">HR Team</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white" onClick={()=>setShowHrMember(true)} data-testid="add-hr-btn"><Plus className="w-4 h-4 mr-1"/>Add</Button></div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">{hrTeam.map(h=>(<div key={h.id} className="border border-[#E5E3DB] rounded-xl p-4"><p className="font-heading font-medium">{h.name}</p><Badge variant="outline" className="text-[10px] mt-1">{h.role_title}</Badge><p className="text-xs text-[#59615D] mt-1">{h.department}</p><p className="text-xs text-[#59615D]">{h.email} | {h.phone}</p><p className="text-xs mt-1 font-medium">Salary: Rs.{h.salary}</p></div>))}</div>
          </div></TabsContent>
          {/* Investments */}
          <TabsContent value="investments" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Investments</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white" onClick={()=>setShowInvestment(true)} data-testid="add-invest-btn"><Plus className="w-4 h-4 mr-1"/>Add</Button></div>
            <div className="bg-[#F9F8F6] rounded-xl p-4 text-center mb-4"><p className="text-xs text-[#59615D] uppercase">Total Investment</p><p className="font-heading text-3xl font-bold text-[#3B5249]">Rs.{investments.reduce((s,i)=>s+i.amount,0)}</p></div>
            <div className="space-y-3">{investments.map(i=>(<div key={i.id} className="border border-[#E5E3DB] rounded-xl p-4 flex justify-between"><div><p className="font-medium">{i.title}</p><p className="text-xs text-[#59615D]">{i.source} | {i.date}</p></div><p className="font-heading font-semibold text-[#3B5249]">Rs.{i.amount}</p></div>))}</div>
          </div></TabsContent>
          {/* Content */}
          <TabsContent value="content" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Content Tracker</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white" onClick={()=>setShowContent(true)} data-testid="add-content-btn"><Plus className="w-4 h-4 mr-1"/>Add</Button></div>
            {content.length===0?<p className="text-center py-8 text-[#59615D]">No content tracked</p>:
            <div className="space-y-3">{content.map(c=>(<div key={c.id} className="border border-[#E5E3DB] rounded-xl p-4"><div className="flex justify-between"><p className="font-medium">{c.title}</p><Badge className={`text-[10px] ${c.status==="published"?"bg-green-100 text-green-800":"bg-yellow-100 text-yellow-800"}`}>{c.status}</Badge></div><p className="text-xs text-[#59615D] mt-1">{c.type} | {c.platform} | Budget: Rs.{c.budget}</p></div>))}</div>}
          </div></TabsContent>
        </Tabs>
      </div>
      {/* Dialogs */}
      <Dialog open={showExpense} onOpenChange={setShowExpense}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Add Expense</DialogTitle></DialogHeader><div className="space-y-3"><Input placeholder="Title" value={expenseForm.title} onChange={e=>setExpenseForm(f=>({...f,title:e.target.value}))} className="rounded-xl"/><Input type="number" placeholder="Amount" value={expenseForm.amount} onChange={e=>setExpenseForm(f=>({...f,amount:e.target.value}))} className="rounded-xl"/><Select value={expenseForm.category} onValueChange={v=>setExpenseForm(f=>({...f,category:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="general">General</SelectItem><SelectItem value="marketing">Marketing</SelectItem><SelectItem value="travel">Travel</SelectItem><SelectItem value="office">Office</SelectItem><SelectItem value="salary">Salary</SelectItem><SelectItem value="inventory">Inventory</SelectItem></SelectContent></Select><Textarea placeholder="Description" value={expenseForm.description} onChange={e=>setExpenseForm(f=>({...f,description:e.target.value}))} className="rounded-xl"/><Button onClick={handleExpense} className="w-full rounded-full bg-[#3B5249] text-white">Add</Button></div></DialogContent></Dialog>
      <Dialog open={showPayroll} onOpenChange={setShowPayroll}><DialogContent className="rounded-2xl max-h-[85vh] overflow-y-auto"><DialogHeader><DialogTitle className="font-heading">Create Payroll</DialogTitle></DialogHeader><div className="space-y-3"><Select value={payrollForm.user_id} onValueChange={v=>{const u=allUsers.find(x=>x.id===v);setPayrollForm(f=>({...f,user_id:v,user_name:u?.name||"",user_role:u?.role||""}));}}><SelectTrigger className="rounded-xl"><SelectValue placeholder="Employee"/></SelectTrigger><SelectContent>{allUsers.map(u=><SelectItem key={u.id} value={u.id}>{u.name} ({u.role})</SelectItem>)}</SelectContent></Select><div className="grid grid-cols-2 gap-3"><Input placeholder="Month (1-12)" value={payrollForm.month} onChange={e=>setPayrollForm(f=>({...f,month:e.target.value}))} className="rounded-xl"/><Input placeholder="Year" value={payrollForm.year} onChange={e=>setPayrollForm(f=>({...f,year:e.target.value}))} className="rounded-xl"/></div><Input type="number" placeholder="Basic Salary" value={payrollForm.basic_salary} onChange={e=>setPayrollForm(f=>({...f,basic_salary:e.target.value}))} className="rounded-xl"/><Input type="number" placeholder="Bonus" value={payrollForm.bonus} onChange={e=>setPayrollForm(f=>({...f,bonus:e.target.value}))} className="rounded-xl"/><Input type="number" placeholder="Deductions" value={payrollForm.deductions} onChange={e=>setPayrollForm(f=>({...f,deductions:e.target.value}))} className="rounded-xl"/><Input type="number" placeholder="Commission" value={payrollForm.commission} onChange={e=>setPayrollForm(f=>({...f,commission:e.target.value}))} className="rounded-xl"/><div className="bg-[#F9F8F6] rounded-xl p-3 text-center"><p className="text-xs text-[#59615D]">Net Salary</p><p className="font-heading text-xl font-bold text-[#3B5249]">Rs.{Number(payrollForm.basic_salary)+Number(payrollForm.bonus)+Number(payrollForm.commission)-Number(payrollForm.deductions)}</p></div><Button onClick={handlePayroll} className="w-full rounded-full bg-[#3B5249] text-white">Create</Button></div></DialogContent></Dialog>
      <Dialog open={showInvestment} onOpenChange={setShowInvestment}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Add Investment</DialogTitle></DialogHeader><div className="space-y-3"><Input placeholder="Title" value={investForm.title} onChange={e=>setInvestForm(f=>({...f,title:e.target.value}))} className="rounded-xl"/><Input type="number" placeholder="Amount" value={investForm.amount} onChange={e=>setInvestForm(f=>({...f,amount:e.target.value}))} className="rounded-xl"/><Input placeholder="Source" value={investForm.source} onChange={e=>setInvestForm(f=>({...f,source:e.target.value}))} className="rounded-xl"/><Input type="date" value={investForm.date} onChange={e=>setInvestForm(f=>({...f,date:e.target.value}))} className="rounded-xl"/><Textarea placeholder="Notes" value={investForm.notes} onChange={e=>setInvestForm(f=>({...f,notes:e.target.value}))} className="rounded-xl"/><Button onClick={handleInvestment} className="w-full rounded-full bg-[#3B5249] text-white">Add</Button></div></DialogContent></Dialog>
      <Dialog open={showHrMember} onOpenChange={setShowHrMember}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Add HR Team Member</DialogTitle></DialogHeader><div className="space-y-3"><Input placeholder="Name" value={hrForm.name} onChange={e=>setHrForm(f=>({...f,name:e.target.value}))} className="rounded-xl"/><Select value={hrForm.role_title} onValueChange={v=>setHrForm(f=>({...f,role_title:v}))}><SelectTrigger className="rounded-xl"><SelectValue placeholder="Role"/></SelectTrigger><SelectContent><SelectItem value="Social Media Manager">Social Media Manager</SelectItem><SelectItem value="Videographer">Videographer</SelectItem><SelectItem value="Editor">Editor</SelectItem><SelectItem value="Content Strategist">Content Strategist</SelectItem><SelectItem value="In-house Telecaller">In-house Telecaller</SelectItem></SelectContent></Select><Input placeholder="Email" value={hrForm.email} onChange={e=>setHrForm(f=>({...f,email:e.target.value}))} className="rounded-xl"/><Input placeholder="Phone" value={hrForm.phone} onChange={e=>setHrForm(f=>({...f,phone:e.target.value}))} className="rounded-xl"/><Input placeholder="Department" value={hrForm.department} onChange={e=>setHrForm(f=>({...f,department:e.target.value}))} className="rounded-xl"/><Input type="number" placeholder="Salary" value={hrForm.salary} onChange={e=>setHrForm(f=>({...f,salary:e.target.value}))} className="rounded-xl"/><Button onClick={handleHrMember} className="w-full rounded-full bg-[#3B5249] text-white">Add</Button></div></DialogContent></Dialog>
      <Dialog open={showContent} onOpenChange={setShowContent}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Track Content</DialogTitle></DialogHeader><div className="space-y-3"><Input placeholder="Title" value={contentForm.title} onChange={e=>setContentForm(f=>({...f,title:e.target.value}))} className="rounded-xl"/><Select value={contentForm.type} onValueChange={v=>setContentForm(f=>({...f,type:v}))}><SelectTrigger className="rounded-xl"><SelectValue placeholder="Type"/></SelectTrigger><SelectContent><SelectItem value="video">Video</SelectItem><SelectItem value="reel">Reel</SelectItem><SelectItem value="post">Post</SelectItem><SelectItem value="story">Story</SelectItem><SelectItem value="blog">Blog</SelectItem></SelectContent></Select><Select value={contentForm.platform} onValueChange={v=>setContentForm(f=>({...f,platform:v}))}><SelectTrigger className="rounded-xl"><SelectValue placeholder="Platform"/></SelectTrigger><SelectContent><SelectItem value="instagram">Instagram</SelectItem><SelectItem value="youtube">YouTube</SelectItem><SelectItem value="facebook">Facebook</SelectItem><SelectItem value="tiktok">TikTok</SelectItem></SelectContent></Select><Input placeholder="Assigned to" value={contentForm.assigned_to} onChange={e=>setContentForm(f=>({...f,assigned_to:e.target.value}))} className="rounded-xl"/><Input type="number" placeholder="Budget" value={contentForm.budget} onChange={e=>setContentForm(f=>({...f,budget:e.target.value}))} className="rounded-xl"/><Select value={contentForm.status} onValueChange={v=>setContentForm(f=>({...f,status:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="draft">Draft</SelectItem><SelectItem value="in_progress">In Progress</SelectItem><SelectItem value="published">Published</SelectItem></SelectContent></Select><Button onClick={handleContent} className="w-full rounded-full bg-[#3B5249] text-white">Add</Button></div></DialogContent></Dialog>
    </div>
  );
}
