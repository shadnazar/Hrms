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
import { LogOut, Users, ShoppingBag, IndianRupee, Phone, UserCheck, Briefcase, MapPin, Loader2, TrendingUp, Wallet, CreditCard, Plus, Check, X, ClipboardList, Globe, Shield, Edit, Key } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from "recharts";

const API = "/api";
const COLORS = ["#3B5249", "#A66E4E", "#6B8E6B", "#D4A373", "#B75D69"];
const ROLE_OPTIONS = [
  {value:"telecaller",label:"Telecaller",endpoint:"/telecallers",fields:["name","email","password","language"]},
  {value:"agent",label:"Agent",endpoint:"/agents",fields:["name","email","password","district","area","region_id"]},
  {value:"district_manager",label:"District Manager",endpoint:"/managers",fields:["name","email","password","region_id"]},
  {value:"sales_manager",label:"Sales Manager",endpoint:"/sales-managers",fields:["name","email","password"]},
  {value:"finance_manager",label:"Finance Manager",endpoint:"/finance-managers",fields:["name","email","password"]},
  {value:"hr_manager",label:"HR Manager",endpoint:"/hr-managers",fields:["name","email","password"]},
  {value:"social_media_manager",label:"Social Media Manager",endpoint:"/social-media-managers",fields:["name","email","password"]},
  {value:"inhouse_telecaller",label:"In-House Telecaller",endpoint:"/inhouse-telecallers",fields:["name","email","password"]},
  {value:"content_strategist",label:"Content Strategist",endpoint:"/content-strategists",fields:["name","email","password"]},
];
const ROLE_ROUTES = {admin:"/dashboard",sales_manager:"/sales-manager",district_manager:"/manager",telecaller:"/telecaller",agent:"/agent",finance_manager:"/finance",hr_manager:"/hr-manager",social_media_manager:"/social-media",inhouse_telecaller:"/influencer-outreach",content_strategist:"/content-strategist"};

export default function AdminCRMPanel() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [stats, setStats] = useState({});
  const [allUsers, setAllUsers] = useState([]);
  const [leads, setLeads] = useState([]);
  const [orders, setOrders] = useState([]);
  const [fundRequests, setFundRequests] = useState([]);
  const [expenses, setExpenses] = useState([]);
  const [payroll, setPayroll] = useState([]);
  const [investments, setInvestments] = useState([]);
  const [hrTeam, setHrTeam] = useState([]);
  const [content, setContent] = useState([]);
  const [states, setStates] = useState([]);
  const [regions, setRegions] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [showCreateUser, setShowCreateUser] = useState(false);
  const [showEditUser, setShowEditUser] = useState(false);
  const [showExpense, setShowExpense] = useState(false);
  const [showPayroll, setShowPayroll] = useState(false);
  const [showInvestment, setShowInvestment] = useState(false);
  const [showHrMember, setShowHrMember] = useState(false);
  const [showContent, setShowContent] = useState(false);
  const [showState, setShowState] = useState(false);
  const [showViewUser, setShowViewUser] = useState(false);
  const [selectedUser, setSelectedUser] = useState(null);
  const [viewUserData, setViewUserData] = useState({ orders: [], leads: [], commissions: [] });
  const [createRole, setCreateRole] = useState("telecaller");
  const [userForm, setUserForm] = useState({name:"",email:"",password:"",language:"",district:"",area:"",region_id:""});
  const [editForm, setEditForm] = useState({name:"",email:"",password:"",language:"",district:"",area:""});
  const [expenseForm, setExpenseForm] = useState({title:"",amount:0,category:"general",description:"",proof_path:""});
  const [payrollForm, setPayrollForm] = useState({user_id:"",user_name:"",user_role:"",month:"",year:"",basic_salary:0,bonus:0,deductions:0,commission:0});
  const [investForm, setInvestForm] = useState({title:"",amount:0,source:"",date:"",notes:""});
  const [hrForm, setHrForm] = useState({name:"",role_title:"",email:"",phone:"",department:"",salary:0});
  const [contentForm, setContentForm] = useState({title:"",type:"",platform:"",assigned_to:"",budget:0,status:"draft"});
  const [stateForm, setStateForm] = useState({name:"",districts:""});

  const fetchData = useCallback(async () => {
    try {
      const r = await Promise.all([
        axios.get(`${API}/dashboard/stats`),axios.get(`${API}/all-users`),axios.get(`${API}/leads`),axios.get(`${API}/orders`),
        axios.get(`${API}/fund-requests`),axios.get(`${API}/expenses`),axios.get(`${API}/payroll`),
        axios.get(`${API}/investments`),axios.get(`${API}/hr-team`),axios.get(`${API}/content`),
        axios.get(`${API}/states`),axios.get(`${API}/regions`),axios.get(`${API}/audit-logs`)
      ]);
      setStats(r[0].data.stats);setAllUsers(r[1].data.users);setLeads(r[2].data.leads);setOrders(r[3].data.orders);
      setFundRequests(r[4].data.fund_requests);setExpenses(r[5].data.expenses);setPayroll(r[6].data.payroll);
      setInvestments(r[7].data.investments);setHrTeam(r[8].data.hr_team);setContent(r[9].data.content);
      setStates(r[10].data.states);setRegions(r[11].data.regions);setAuditLogs(r[12].data.audit_logs);
    } catch(e){console.error(e);}
    setLoading(false);
  },[]);
  useEffect(()=>{fetchData();},[fetchData]);

  const handleCreateUser = async () => {
    if(!userForm.name||!userForm.email) return toast.error("Name and email required");
    const roleConfig = ROLE_OPTIONS.find(r=>r.value===createRole);
    try {
      await axios.post(`${API}${roleConfig.endpoint}`, userForm);
      toast.success(`${roleConfig.label} created!`);
      setShowCreateUser(false);setUserForm({name:"",email:"",password:"",language:"",district:"",area:"",region_id:""});fetchData();
    } catch(e){toast.error(e.response?.data?.detail||"Failed");}
  };
  const handleEditUser = async () => {
    if(!selectedUser) return;
    const data = {};
    if(editForm.name) data.name = editForm.name;
    if(editForm.email) data.email = editForm.email;
    if(editForm.password) data.password = editForm.password;
    if(editForm.language) data.language = editForm.language;
    if(editForm.district) data.district = editForm.district;
    if(editForm.area) data.area = editForm.area;
    try { await axios.put(`${API}/users/${selectedUser.id}/update`, data); toast.success("User updated!"); setShowEditUser(false); fetchData(); }
    catch(e){toast.error(e.response?.data?.detail||"Failed");}
  };
  const approveFund = async(id,status)=>{try{await axios.put(`${API}/fund-requests/${id}/approve`,{status});toast.success("Updated");fetchData();}catch{toast.error("Failed");}};
  const approveExpense = async(id,status)=>{try{await axios.put(`${API}/expenses/${id}/approve`,{status});toast.success("Updated");fetchData();}catch{toast.error("Failed");}};
  const handleExpense = async()=>{if(!expenseForm.title)return toast.error("Title required");try{await axios.post(`${API}/expenses`,{...expenseForm,amount:Number(expenseForm.amount)});toast.success("Created");setShowExpense(false);setExpenseForm({title:"",amount:0,category:"general",description:"",proof_path:""});fetchData();}catch{toast.error("Failed");}};
  const handlePayroll = async()=>{if(!payrollForm.user_id)return toast.error("Select employee");try{await axios.post(`${API}/payroll`,{...payrollForm,basic_salary:Number(payrollForm.basic_salary),bonus:Number(payrollForm.bonus),deductions:Number(payrollForm.deductions),commission:Number(payrollForm.commission)});toast.success("Created");setShowPayroll(false);fetchData();}catch{toast.error("Failed");}};
  const handleInvestment = async()=>{try{await axios.post(`${API}/investments`,{...investForm,amount:Number(investForm.amount)});toast.success("Added");setShowInvestment(false);fetchData();}catch{toast.error("Failed");}};
  const handleHrMember = async()=>{if(!hrForm.name)return toast.error("Name required");try{await axios.post(`${API}/hr-team`,{...hrForm,salary:Number(hrForm.salary)});toast.success("Added");setShowHrMember(false);fetchData();}catch{toast.error("Failed");}};
  const handleContent = async()=>{try{await axios.post(`${API}/content`,{...contentForm,budget:Number(contentForm.budget)});toast.success("Added");setShowContent(false);fetchData();}catch{toast.error("Failed");}};
  const handleState = async()=>{if(!stateForm.name)return toast.error("Name required");try{await axios.post(`${API}/states`,{name:stateForm.name,districts:stateForm.districts.split(",").map(d=>d.trim()).filter(Boolean)});toast.success("State created");setShowState(false);setStateForm({name:"",districts:""});fetchData();}catch{toast.error("Failed");}};
  const processPayroll = async(id)=>{try{await axios.put(`${API}/payroll/${id}/process`,{});toast.success("Processed");fetchData();}catch{toast.error("Failed");}};
  const viewDashboard = async (u) => {
    setSelectedUser(u);
    setShowViewUser(true);
    try {
      const [o, c] = await Promise.all([
        axios.get(`${API}/orders`),
        axios.get(`${API}/commissions/all`)
      ]);
      const userOrders = o.data.orders.filter(x => x.created_by === u.id);
      const userComms = c.data.commissions.filter(x => x.user_id === u.id);
      const userLeads = leads.filter(l => l.assigned_to === u.id);
      setViewUserData({ orders: userOrders, leads: userLeads, commissions: userComms });
    } catch { setViewUserData({ orders: [], leads: [], commissions: [] }); }
  };
  const logout = () => {localStorage.clear();navigate("/login");};
  if(loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]"/></div>;

  const leadStatusData = ["new","interested","not_interested","follow_up","converted"].map(s=>({name:s.replace("_"," "),value:leads.filter(l=>l.status===s).length})).filter(d=>d.value>0);
  const orderStatusData = ["pending","confirmed","rejected"].map(s=>({name:s,value:orders.filter(o=>o.status===s).length})).filter(d=>d.value>0);
  const filteredUsers = allUsers.filter(u=>!search||u.name?.toLowerCase().includes(search.toLowerCase())||u.email?.includes(search)||u.role?.includes(search));
  const usersByRole = {};
  filteredUsers.forEach(u=>{if(!usersByRole[u.role])usersByRole[u.role]=[];usersByRole[u.role].push(u);});

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="admin-crm-panel">
      <div className="sticky top-0 z-40 backdrop-blur-xl bg-[#F9F8F6]/80 border-b border-[#E5E3DB]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div><h1 className="font-heading text-xl sm:text-2xl font-medium text-[#2C3531]">Celesta <span className="text-[#3B5249] font-semibold">Glow</span></h1><p className="text-xs text-[#59615D] uppercase tracking-[0.15em]">Admin Control</p></div>
          <Button variant="outline" onClick={logout} className="rounded-full border-[#E5E3DB] text-sm" data-testid="logout-btn"><LogOut className="w-4 h-4 mr-1"/>Logout</Button>
        </div>
      </div>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6">
        <div className="grid grid-cols-3 md:grid-cols-6 gap-3 mb-6">
          {[{l:"Leads",v:stats.total_leads||0},{l:"Orders",v:stats.total_orders||0},{l:"Revenue",v:`Rs.${stats.total_revenue||0}`},{l:"Expenses",v:`Rs.${stats.total_expenses||0}`},{l:"Investment",v:`Rs.${stats.total_investment||0}`},{l:"Pending",v:stats.pending_fund_requests||0}].map((s,i)=>(
            <div key={i} className="bg-white rounded-xl border border-[#E5E3DB] p-3 sm:p-4"><p className="font-heading text-lg sm:text-xl font-semibold">{s.v}</p><p className="text-[10px] text-[#59615D] uppercase">{s.l}</p></div>
          ))}
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4"><h3 className="font-heading text-sm font-medium mb-3">Lead Status</h3>{leadStatusData.length>0?<ResponsiveContainer width="100%" height={180}><PieChart><Pie data={leadStatusData} cx="50%" cy="50%" innerRadius={40} outerRadius={70} dataKey="value" label={({name,value})=>`${name}:${value}`}>{leadStatusData.map((_,i)=><Cell key={i} fill={COLORS[i%COLORS.length]}/>)}</Pie><Tooltip/></PieChart></ResponsiveContainer>:<p className="text-center py-6 text-[#59615D] text-sm">No data</p>}</div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4"><h3 className="font-heading text-sm font-medium mb-3">Orders</h3>{orderStatusData.length>0?<ResponsiveContainer width="100%" height={180}><BarChart data={orderStatusData}><CartesianGrid strokeDasharray="3 3" stroke="#E5E3DB"/><XAxis dataKey="name" tick={{fontSize:11}}/><YAxis tick={{fontSize:11}}/><Tooltip/><Bar dataKey="value" fill="#3B5249" radius={[6,6,0,0]}/></BarChart></ResponsiveContainer>:<p className="text-center py-6 text-[#59615D] text-sm">No data</p>}</div>
        </div>
        <Tabs defaultValue="users" className="space-y-4">
          <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1 h-auto flex-wrap gap-0.5">
            {[{v:"users",l:"Users"},{v:"states",l:"States"},{v:"orders",l:"Orders"},{v:"leads",l:"Leads"},{v:"funds",l:"Funds"},{v:"expenses",l:"Expenses"},{v:"payroll",l:"Payroll"},{v:"hr",l:"HR"},{v:"invest",l:"Invest"},{v:"content",l:"Content"},{v:"audit",l:"Audit Log"}].map(t=>(
              <TabsTrigger key={t.v} value={t.v} className="rounded-full text-[11px] data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-2.5 py-1.5" data-testid={`admin-tab-${t.v}`}>{t.l}</TabsTrigger>
            ))}
          </TabsList>

          {/* USERS TAB */}
          <TabsContent value="users">
            <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 sm:p-5">
              <div className="flex flex-col sm:flex-row gap-3 justify-between mb-4">
                <h3 className="font-heading text-lg font-medium">All Users ({allUsers.length})</h3>
                <div className="flex gap-2">
                  <Input placeholder="Search..." value={search} onChange={e=>setSearch(e.target.value)} className="rounded-xl w-48" data-testid="admin-search"/>
                  <Button className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowCreateUser(true)} data-testid="create-user-btn"><Plus className="w-4 h-4 mr-1"/>Create User</Button>
                </div>
              </div>
              {Object.entries(usersByRole).map(([role,users])=>(
                <div key={role} className="mb-6">
                  <h4 className="font-heading text-sm font-medium mb-2 uppercase text-[#59615D] tracking-wider">{role.replace("_"," ")} ({users.length})</h4>
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
                    {users.map(u=>(
                      <div key={u.id} className="border border-[#E5E3DB] rounded-xl p-3 hover:shadow-sm transition-all" data-testid={`user-${u.id}`}>
                        <div className="flex justify-between items-start">
                          <div>
                            <p className="font-medium text-sm">{u.name}</p>
                            <p className="text-xs text-[#59615D]">{u.email}</p>
                            {u.language&&<Badge variant="outline" className="text-[9px] mt-1">{u.language}</Badge>}
                            {u.district&&<p className="text-[10px] text-[#A66E4E] mt-0.5"><MapPin className="w-2.5 h-2.5 inline mr-0.5"/>{u.area||""}{u.area&&","} {u.district}</p>}
                          </div>
                          <div className="flex gap-1">
                            <Button size="sm" variant="ghost" className="h-7 w-7 p-0" onClick={()=>{setSelectedUser(u);setEditForm({name:u.name,email:u.email,password:"",language:u.language||"",district:u.district||"",area:u.area||""});setShowEditUser(true);}} data-testid={`edit-user-${u.id}`}><Edit className="w-3 h-3"/></Button>
                            <Button size="sm" variant="ghost" className="h-7 w-7 p-0" onClick={()=>viewDashboard(u)} data-testid={`view-dashboard-${u.id}`}><Shield className="w-3 h-3"/></Button>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </TabsContent>

          {/* STATES TAB */}
          <TabsContent value="states"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
            <div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">States & Districts</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowState(true)} data-testid="create-state-btn"><Globe className="w-4 h-4 mr-1"/>Add State</Button></div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {states.map(s=>(<div key={s.id} className="border border-[#E5E3DB] rounded-xl p-4" data-testid={`state-${s.id}`}><p className="font-heading font-semibold text-lg">{s.name}</p><div className="flex flex-wrap gap-1.5 mt-2">{s.districts?.map((d,i)=>(<Badge key={i} variant="outline" className="text-xs">{d}</Badge>))}</div></div>))}
              {states.length===0&&<p className="text-[#59615D] text-sm">No states created yet</p>}
            </div>
            <div className="mt-6"><h4 className="font-heading text-base font-medium mb-3">Regions ({regions.length})</h4><div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">{regions.map(r=>(<div key={r.id} className="border border-[#E5E3DB] rounded-xl p-3"><p className="font-medium text-sm">{r.name}</p><p className="text-xs text-[#59615D]">{r.district}, {r.state} - {r.pincode}</p><div className="flex flex-wrap gap-1 mt-1">{r.areas?.map((a,i)=><Badge key={i} variant="outline" className="text-[9px]">{a}</Badge>)}</div></div>))}</div></div>
          </div></TabsContent>

          {/* ORDERS TAB */}
          <TabsContent value="orders"><div className="bg-white rounded-xl border border-[#E5E3DB] overflow-x-auto"><div className="p-4 border-b border-[#E5E3DB]"><h3 className="font-heading text-lg font-medium">Orders ({orders.length})</h3></div>
            <table className="w-full text-sm"><thead><tr className="border-b bg-[#F9F8F6]">{["ID","Customer","Total","Payment","Status","By","Date"].map(h=><th key={h} className="text-left p-3 text-[10px] uppercase text-[#59615D]">{h}</th>)}</tr></thead>
            <tbody className="divide-y divide-[#E5E3DB]">{orders.filter(o=>!search||o.customer_name?.toLowerCase().includes(search.toLowerCase())||o.id?.includes(search)).map(o=>(<tr key={o.id}><td className="p-3 text-xs font-mono">{o.id}</td><td className="p-3">{o.customer_name}</td><td className="p-3 font-semibold text-[#3B5249]">Rs.{o.total_amount}</td><td className="p-3"><Badge variant="outline" className="text-[9px]">{o.payment_type}</Badge></td><td className="p-3"><Badge className={`text-[9px] ${o.status==="confirmed"?"bg-green-100 text-green-800":o.status==="pending"?"bg-yellow-100 text-yellow-800":"bg-red-100 text-red-800"}`}>{o.status}</Badge></td><td className="p-3 text-xs">{o.created_by_name}</td><td className="p-3 text-xs">{o.created_at?.slice(0,10)}</td></tr>))}</tbody></table>
          </div></TabsContent>

          {/* LEADS TAB */}
          <TabsContent value="leads"><div className="bg-white rounded-xl border border-[#E5E3DB] overflow-x-auto"><div className="p-4 border-b border-[#E5E3DB]"><h3 className="font-heading text-lg font-medium">Leads ({leads.length})</h3></div>
            <table className="w-full text-sm"><thead><tr className="border-b bg-[#F9F8F6]">{["Name","Phone","Source","Status","Interest","Repeat","Created"].map(h=><th key={h} className="text-left p-3 text-[10px] uppercase text-[#59615D]">{h}</th>)}</tr></thead>
            <tbody className="divide-y divide-[#E5E3DB]">{leads.filter(l=>!search||l.name?.toLowerCase().includes(search.toLowerCase())||l.phone_number?.includes(search)).map(l=>(<tr key={l.id}><td className="p-3 font-medium">{l.name}</td><td className="p-3">{l.phone_number}</td><td className="p-3"><Badge variant="outline" className="text-[9px]">{l.source}</Badge></td><td className="p-3"><Badge className={`text-[9px] ${l.status==="converted"?"bg-green-100 text-green-800":"bg-gray-100"}`}>{l.status}</Badge></td><td className="p-3">{l.product_interest}</td><td className="p-3 text-xs">{l.next_repeat_order_date||"-"}</td><td className="p-3 text-xs">{l.created_at?.slice(0,10)}</td></tr>))}</tbody></table>
          </div></TabsContent>

          {/* FUNDS TAB */}
          <TabsContent value="funds"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">Fund Requests</h3>
            <div className="space-y-2">{fundRequests.map(f=>(<div key={f.id} className="border border-[#E5E3DB] rounded-xl p-3 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2"><div><p className="font-medium text-sm">Rs.{f.amount} - {f.category}</p><p className="text-xs text-[#59615D]">{f.requested_by_name} ({f.requested_by_role}) | {f.reason}</p></div><div className="flex gap-2 items-center"><Badge className={`text-[9px] ${f.status==="approved"?"bg-green-100 text-green-800":f.status==="rejected"?"bg-red-100 text-red-800":"bg-yellow-100 text-yellow-800"}`}>{f.status}</Badge>{f.status==="pending"&&<><Button size="sm" className="rounded-full text-xs bg-[#6B8E6B] text-white h-7" onClick={()=>approveFund(f.id,"approved")}>Approve</Button><Button size="sm" variant="outline" className="rounded-full text-xs h-7" onClick={()=>approveFund(f.id,"rejected")}>Reject</Button></>}</div></div>))}</div>
          </div></TabsContent>

          {/* EXPENSES TAB */}
          <TabsContent value="expenses"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5"><div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Expenses</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowExpense(true)} data-testid="add-expense-btn"><Plus className="w-3 h-3 mr-1"/>Add</Button></div>
            <div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="border-b bg-[#F9F8F6]">{["Date","Title","Category","Amount","By","Proof","Status","Action"].map(h=><th key={h} className="text-left p-3 text-[10px] uppercase text-[#59615D]">{h}</th>)}</tr></thead>
            <tbody className="divide-y divide-[#E5E3DB]">{expenses.map(e=>(<tr key={e.id}><td className="p-3 text-xs">{e.created_at?.slice(0,10)}</td><td className="p-3">{e.title}</td><td className="p-3"><Badge variant="outline" className="text-[9px]">{e.category}</Badge></td><td className="p-3 font-semibold">Rs.{e.amount}</td><td className="p-3 text-xs">{e.created_by_name}</td><td className="p-3">{e.proof_path?<a href={`${process.env.REACT_APP_BACKEND_URL}/api/files/${e.proof_path}`} target="_blank" rel="noreferrer" className="text-xs text-[#3B5249] underline">View</a>:<span className="text-xs text-[#59615D]">-</span>}</td><td className="p-3"><Badge className={`text-[9px] ${e.status==="approved"?"bg-green-100 text-green-800":"bg-yellow-100 text-yellow-800"}`}>{e.status}</Badge></td><td className="p-3">{e.status==="pending"&&<div className="flex gap-1"><Button size="sm" className="rounded-full text-xs bg-[#6B8E6B] text-white h-6" onClick={()=>approveExpense(e.id,"approved")}><Check className="w-3 h-3"/></Button><Button size="sm" variant="outline" className="rounded-full text-xs h-6" onClick={()=>approveExpense(e.id,"rejected")}><X className="w-3 h-3"/></Button></div>}</td></tr>))}</tbody></table></div>
          </div></TabsContent>

          {/* PAYROLL TAB */}
          <TabsContent value="payroll"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5"><div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Payroll</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowPayroll(true)} data-testid="add-payroll-btn"><Plus className="w-3 h-3 mr-1"/>Create</Button></div>
            {payroll.length===0?<p className="text-center py-6 text-[#59615D] text-sm">No records</p>:
            <div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="border-b bg-[#F9F8F6]">{["Employee","Role","Period","Basic","Bonus","Deduct","Net","Status","Action"].map(h=><th key={h} className="text-left p-2 text-[10px] uppercase text-[#59615D]">{h}</th>)}</tr></thead>
            <tbody className="divide-y divide-[#E5E3DB]">{payroll.map(p=>(<tr key={p.id}><td className="p-2 text-sm">{p.user_name}</td><td className="p-2"><Badge variant="outline" className="text-[9px]">{p.user_role}</Badge></td><td className="p-2 text-xs">{p.month}/{p.year}</td><td className="p-2">Rs.{p.basic_salary}</td><td className="p-2 text-[#6B8E6B]">+{p.bonus}</td><td className="p-2 text-[#B75D69]">-{p.deductions}</td><td className="p-2 font-semibold text-[#3B5249]">Rs.{p.net_salary}</td><td className="p-2"><Badge className={`text-[9px] ${p.status==="processed"?"bg-green-100 text-green-800":"bg-yellow-100 text-yellow-800"}`}>{p.status}</Badge></td><td className="p-2">{p.status==="pending"&&<Button size="sm" className="rounded-full text-xs bg-[#6B8E6B] text-white h-6" onClick={()=>processPayroll(p.id)}>Process</Button>}</td></tr>))}</tbody></table></div>}
          </div></TabsContent>

          {/* HR TAB */}
          <TabsContent value="hr"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5"><div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">HR Team</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowHrMember(true)} data-testid="add-hr-btn"><Plus className="w-3 h-3 mr-1"/>Add</Button></div>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">{hrTeam.map(h=>(<div key={h.id} className="border border-[#E5E3DB] rounded-xl p-3"><p className="font-heading font-medium text-sm">{h.name}</p><Badge variant="outline" className="text-[9px] mt-1">{h.role_title}</Badge><p className="text-xs text-[#59615D] mt-1">{h.department} | {h.email}</p><p className="text-xs font-medium mt-1">Salary: Rs.{h.salary}</p></div>))}</div>
          </div></TabsContent>

          {/* INVEST TAB */}
          <TabsContent value="invest"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5"><div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Investments</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowInvestment(true)} data-testid="add-invest-btn"><Plus className="w-3 h-3 mr-1"/>Add</Button></div>
            <div className="bg-[#F9F8F6] rounded-xl p-4 text-center mb-4"><p className="text-xs text-[#59615D] uppercase">Total Investment</p><p className="font-heading text-2xl sm:text-3xl font-bold text-[#3B5249]">Rs.{investments.reduce((s,i)=>s+i.amount,0)}</p></div>
            <div className="space-y-2">{investments.map(i=>(<div key={i.id} className="border border-[#E5E3DB] rounded-xl p-3 flex justify-between"><div><p className="font-medium text-sm">{i.title}</p><p className="text-xs text-[#59615D]">{i.source} | {i.date}</p></div><p className="font-heading font-semibold text-[#3B5249]">Rs.{i.amount}</p></div>))}</div>
          </div></TabsContent>

          {/* CONTENT TAB */}
          <TabsContent value="content"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5"><div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Content</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowContent(true)} data-testid="add-content-btn"><Plus className="w-3 h-3 mr-1"/>Add</Button></div>
            {content.length===0?<p className="text-center py-6 text-[#59615D] text-sm">No content</p>:
            <div className="space-y-2">{content.map(c=>(<div key={c.id} className="border border-[#E5E3DB] rounded-xl p-3 flex justify-between"><div><p className="font-medium text-sm">{c.title}</p><p className="text-xs text-[#59615D]">{c.type} | {c.platform}</p></div><Badge className={`text-[9px] ${c.status==="published"?"bg-green-100 text-green-800":"bg-yellow-100 text-yellow-800"}`}>{c.status}</Badge></div>))}</div>}
          </div></TabsContent>

          {/* AUDIT LOG TAB */}
          <TabsContent value="audit"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">Audit Log</h3>
            {auditLogs.length===0?<p className="text-center py-6 text-[#59615D] text-sm">No audit entries</p>:
            <div className="space-y-2">{auditLogs.map(a=>(<div key={a.id} className="border border-[#E5E3DB] rounded-xl p-3 flex flex-col sm:flex-row justify-between" data-testid={`audit-${a.id}`}><div><p className="font-medium text-sm">{a.action.replace("_"," ").toUpperCase()}</p><p className="text-xs text-[#59615D]">{a.entity_type} | {a.details}</p></div><div className="text-right"><p className="text-xs text-[#A66E4E]">By: {a.changed_by_name}</p><p className="text-[10px] text-[#59615D]">{a.timestamp?.slice(0,19).replace("T"," ")}</p></div></div>))}</div>}
          </div></TabsContent>
        </Tabs>
      </div>

      {/* CREATE USER DIALOG */}
      <Dialog open={showCreateUser} onOpenChange={setShowCreateUser}><DialogContent className="rounded-2xl max-h-[85vh] overflow-y-auto" data-testid="create-user-dialog"><DialogHeader><DialogTitle className="font-heading">Create User</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div><Label className="text-xs">Role</Label><Select value={createRole} onValueChange={v=>{setCreateRole(v);setUserForm({name:"",email:"",password:"",language:"",district:"",area:"",region_id:""});}}><SelectTrigger className="rounded-xl" data-testid="create-role-select"><SelectValue/></SelectTrigger><SelectContent>{ROLE_OPTIONS.map(r=><SelectItem key={r.value} value={r.value}>{r.label}</SelectItem>)}</SelectContent></Select></div>
          <div><Label className="text-xs">Name</Label><Input value={userForm.name} onChange={e=>setUserForm(f=>({...f,name:e.target.value}))} className="rounded-xl" data-testid="create-name-input"/></div>
          <div><Label className="text-xs">Email</Label><Input value={userForm.email} onChange={e=>setUserForm(f=>({...f,email:e.target.value}))} className="rounded-xl" data-testid="create-email-input"/></div>
          <div><Label className="text-xs">Password</Label><Input type="text" value={userForm.password} onChange={e=>setUserForm(f=>({...f,password:e.target.value}))} placeholder="Leave empty for default" className="rounded-xl" data-testid="create-password-input"/></div>
          {createRole==="telecaller"&&<div><Label className="text-xs">Language</Label><Input value={userForm.language} onChange={e=>setUserForm(f=>({...f,language:e.target.value}))} placeholder="Malayalam, Hindi, English..." className="rounded-xl" data-testid="create-language-input"/></div>}
          {(createRole==="agent"||createRole==="district_manager")&&<><div><Label className="text-xs">District</Label><Input value={userForm.district} onChange={e=>setUserForm(f=>({...f,district:e.target.value}))} className="rounded-xl"/></div>{createRole==="agent"&&<div><Label className="text-xs">Area</Label><Input value={userForm.area} onChange={e=>setUserForm(f=>({...f,area:e.target.value}))} className="rounded-xl"/></div>}<div><Label className="text-xs">Region</Label><Select value={userForm.region_id} onValueChange={v=>setUserForm(f=>({...f,region_id:v}))}><SelectTrigger className="rounded-xl"><SelectValue placeholder="Select"/></SelectTrigger><SelectContent>{regions.map(r=><SelectItem key={r.id} value={r.id}>{r.name}</SelectItem>)}</SelectContent></Select></div></>}
          <Button onClick={handleCreateUser} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-create-user-btn">Create User</Button>
        </div>
      </DialogContent></Dialog>

      {/* EDIT USER DIALOG */}
      <Dialog open={showEditUser} onOpenChange={setShowEditUser}><DialogContent className="rounded-2xl" data-testid="edit-user-dialog"><DialogHeader><DialogTitle className="font-heading">Edit User - {selectedUser?.name}</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div className="bg-[#F9F8F6] rounded-xl p-3 text-xs"><p><b>ID:</b> {selectedUser?.id}</p><p><b>Role:</b> {selectedUser?.role}</p><p><b>Email:</b> {selectedUser?.email}</p></div>
          <div><Label className="text-xs">Name</Label><Input value={editForm.name} onChange={e=>setEditForm(f=>({...f,name:e.target.value}))} className="rounded-xl" data-testid="edit-name-input"/></div>
          <div><Label className="text-xs">Email</Label><Input value={editForm.email} onChange={e=>setEditForm(f=>({...f,email:e.target.value}))} className="rounded-xl"/></div>
          <div><Label className="text-xs flex items-center gap-1"><Key className="w-3 h-3"/>New Password (leave empty to keep current)</Label><Input type="text" value={editForm.password} onChange={e=>setEditForm(f=>({...f,password:e.target.value}))} placeholder="New password" className="rounded-xl" data-testid="edit-password-input"/></div>
          <div><Label className="text-xs">Language</Label><Input value={editForm.language} onChange={e=>setEditForm(f=>({...f,language:e.target.value}))} className="rounded-xl"/></div>
          <div><Label className="text-xs">District</Label><Input value={editForm.district} onChange={e=>setEditForm(f=>({...f,district:e.target.value}))} className="rounded-xl"/></div>
          <div><Label className="text-xs">Area</Label><Input value={editForm.area} onChange={e=>setEditForm(f=>({...f,area:e.target.value}))} className="rounded-xl"/></div>
          <Button onClick={handleEditUser} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-edit-user-btn">Save Changes</Button>
        </div>
      </DialogContent></Dialog>

      {/* OTHER DIALOGS */}
      <Dialog open={showExpense} onOpenChange={setShowExpense}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Add Expense</DialogTitle></DialogHeader><div className="space-y-3"><Input placeholder="Title" value={expenseForm.title} onChange={e=>setExpenseForm(f=>({...f,title:e.target.value}))} className="rounded-xl" data-testid="expense-title-input"/><Input type="number" placeholder="Amount" value={expenseForm.amount} onChange={e=>setExpenseForm(f=>({...f,amount:e.target.value}))} className="rounded-xl"/><Select value={expenseForm.category} onValueChange={v=>setExpenseForm(f=>({...f,category:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent>{["general","marketing","travel","office","salary","inventory","influencer_remuneration"].map(c=><SelectItem key={c} value={c}>{c}</SelectItem>)}</SelectContent></Select><Textarea placeholder="Description" value={expenseForm.description} onChange={e=>setExpenseForm(f=>({...f,description:e.target.value}))} className="rounded-xl"/>
        <div><Label className="text-xs">Payment Proof (optional)</Label>
          <input type="file" accept="image/jpeg,image/png,image/webp" className="w-full text-xs border border-[#E5E3DB] rounded-xl p-2 file:mr-2 file:rounded-full file:border-0 file:bg-[#3B5249] file:text-white file:text-xs file:px-3 file:py-1" data-testid="expense-proof-input"
            onChange={async(e)=>{const f=e.target.files[0];if(!f)return;const fd=new FormData();fd.append("file",f);try{const{data}=await axios.post(`${API}/upload/payment-proof`,fd,{headers:{"Content-Type":"multipart/form-data"}});setExpenseForm(prev=>({...prev,proof_path:data.path}));toast.success("Proof uploaded!");}catch{toast.error("Upload failed");}}}/>
          {expenseForm.proof_path && <p className="text-xs text-[#6B8E6B] mt-1">Proof uploaded</p>}
        </div>
        <Button onClick={handleExpense} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-expense-btn">Add</Button></div></DialogContent></Dialog>
      <Dialog open={showPayroll} onOpenChange={setShowPayroll}><DialogContent className="rounded-2xl max-h-[85vh] overflow-y-auto"><DialogHeader><DialogTitle className="font-heading">Create Payroll</DialogTitle></DialogHeader><div className="space-y-3"><Select value={payrollForm.user_id} onValueChange={v=>{const u=allUsers.find(x=>x.id===v);setPayrollForm(f=>({...f,user_id:v,user_name:u?.name||"",user_role:u?.role||""}));}}><SelectTrigger className="rounded-xl"><SelectValue placeholder="Employee"/></SelectTrigger><SelectContent>{allUsers.filter(u=>u.role!=="admin").map(u=><SelectItem key={u.id} value={u.id}>{u.name} ({u.role})</SelectItem>)}</SelectContent></Select><div className="grid grid-cols-2 gap-2"><Input placeholder="Month (1-12)" value={payrollForm.month} onChange={e=>setPayrollForm(f=>({...f,month:e.target.value}))} className="rounded-xl"/><Input placeholder="Year" value={payrollForm.year} onChange={e=>setPayrollForm(f=>({...f,year:e.target.value}))} className="rounded-xl"/></div><Input type="number" placeholder="Basic Salary" value={payrollForm.basic_salary} onChange={e=>setPayrollForm(f=>({...f,basic_salary:e.target.value}))} className="rounded-xl"/><Input type="number" placeholder="Bonus" value={payrollForm.bonus} onChange={e=>setPayrollForm(f=>({...f,bonus:e.target.value}))} className="rounded-xl"/><Input type="number" placeholder="Deductions" value={payrollForm.deductions} onChange={e=>setPayrollForm(f=>({...f,deductions:e.target.value}))} className="rounded-xl"/><Input type="number" placeholder="Commission" value={payrollForm.commission} onChange={e=>setPayrollForm(f=>({...f,commission:e.target.value}))} className="rounded-xl"/><div className="bg-[#F9F8F6] rounded-xl p-3 text-center"><p className="text-xs text-[#59615D]">Net Salary</p><p className="font-heading text-xl font-bold text-[#3B5249]">Rs.{Number(payrollForm.basic_salary)+Number(payrollForm.bonus)+Number(payrollForm.commission)-Number(payrollForm.deductions)}</p></div><Button onClick={handlePayroll} className="w-full rounded-full bg-[#3B5249] text-white">Create</Button></div></DialogContent></Dialog>
      <Dialog open={showInvestment} onOpenChange={setShowInvestment}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Add Investment</DialogTitle></DialogHeader><div className="space-y-3"><Input placeholder="Title" value={investForm.title} onChange={e=>setInvestForm(f=>({...f,title:e.target.value}))} className="rounded-xl"/><Input type="number" placeholder="Amount" value={investForm.amount} onChange={e=>setInvestForm(f=>({...f,amount:e.target.value}))} className="rounded-xl"/><Input placeholder="Source" value={investForm.source} onChange={e=>setInvestForm(f=>({...f,source:e.target.value}))} className="rounded-xl"/><Input type="date" value={investForm.date} onChange={e=>setInvestForm(f=>({...f,date:e.target.value}))} className="rounded-xl"/><Textarea placeholder="Notes" value={investForm.notes} onChange={e=>setInvestForm(f=>({...f,notes:e.target.value}))} className="rounded-xl"/><Button onClick={handleInvestment} className="w-full rounded-full bg-[#3B5249] text-white">Add</Button></div></DialogContent></Dialog>
      <Dialog open={showHrMember} onOpenChange={setShowHrMember}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Add HR Team</DialogTitle></DialogHeader><div className="space-y-3"><Input placeholder="Name" value={hrForm.name} onChange={e=>setHrForm(f=>({...f,name:e.target.value}))} className="rounded-xl"/><Select value={hrForm.role_title} onValueChange={v=>setHrForm(f=>({...f,role_title:v}))}><SelectTrigger className="rounded-xl"><SelectValue placeholder="Role"/></SelectTrigger><SelectContent>{["Social Media Manager","Videographer","Editor","Content Strategist","In-house Telecaller"].map(r=><SelectItem key={r} value={r}>{r}</SelectItem>)}</SelectContent></Select><Input placeholder="Email" value={hrForm.email} onChange={e=>setHrForm(f=>({...f,email:e.target.value}))} className="rounded-xl"/><Input placeholder="Phone" value={hrForm.phone} onChange={e=>setHrForm(f=>({...f,phone:e.target.value}))} className="rounded-xl"/><Input placeholder="Department" value={hrForm.department} onChange={e=>setHrForm(f=>({...f,department:e.target.value}))} className="rounded-xl"/><Input type="number" placeholder="Salary" value={hrForm.salary} onChange={e=>setHrForm(f=>({...f,salary:e.target.value}))} className="rounded-xl"/><Button onClick={handleHrMember} className="w-full rounded-full bg-[#3B5249] text-white">Add</Button></div></DialogContent></Dialog>
      <Dialog open={showContent} onOpenChange={setShowContent}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Track Content</DialogTitle></DialogHeader><div className="space-y-3"><Input placeholder="Title" value={contentForm.title} onChange={e=>setContentForm(f=>({...f,title:e.target.value}))} className="rounded-xl"/><Select value={contentForm.type} onValueChange={v=>setContentForm(f=>({...f,type:v}))}><SelectTrigger className="rounded-xl"><SelectValue placeholder="Type"/></SelectTrigger><SelectContent>{["video","reel","post","story","blog","flyer","carousel"].map(t=><SelectItem key={t} value={t}>{t}</SelectItem>)}</SelectContent></Select><Select value={contentForm.platform} onValueChange={v=>setContentForm(f=>({...f,platform:v}))}><SelectTrigger className="rounded-xl"><SelectValue placeholder="Platform"/></SelectTrigger><SelectContent>{["instagram","youtube","facebook","tiktok"].map(p=><SelectItem key={p} value={p}>{p}</SelectItem>)}</SelectContent></Select><Input type="number" placeholder="Budget" value={contentForm.budget} onChange={e=>setContentForm(f=>({...f,budget:e.target.value}))} className="rounded-xl"/><Select value={contentForm.status} onValueChange={v=>setContentForm(f=>({...f,status:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent>{["draft","in_progress","published"].map(s=><SelectItem key={s} value={s}>{s}</SelectItem>)}</SelectContent></Select><Button onClick={handleContent} className="w-full rounded-full bg-[#3B5249] text-white">Add</Button></div></DialogContent></Dialog>
      <Dialog open={showState} onOpenChange={setShowState}><DialogContent className="rounded-2xl" data-testid="create-state-dialog"><DialogHeader><DialogTitle className="font-heading">Create State</DialogTitle></DialogHeader><div className="space-y-3"><div><Label className="text-xs">State Name</Label><Input value={stateForm.name} onChange={e=>setStateForm(f=>({...f,name:e.target.value}))} placeholder="e.g. Kerala" className="rounded-xl" data-testid="state-name-input"/></div><div><Label className="text-xs">Districts (comma separated)</Label><Input value={stateForm.districts} onChange={e=>setStateForm(f=>({...f,districts:e.target.value}))} placeholder="Ernakulam, Thrissur, Kottayam..." className="rounded-xl" data-testid="state-districts-input"/></div><Button onClick={handleState} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-state-btn">Create State</Button></div></DialogContent></Dialog>

      {/* VIEW USER DASHBOARD */}
      <Dialog open={showViewUser} onOpenChange={setShowViewUser}><DialogContent className="rounded-2xl max-w-lg max-h-[85vh] overflow-y-auto" data-testid="view-user-dialog"><DialogHeader><DialogTitle className="font-heading">User Dashboard - {selectedUser?.name}</DialogTitle></DialogHeader>
        {selectedUser && <div className="space-y-4">
          <div className="bg-[#F9F8F6] rounded-xl p-4">
            <div className="grid grid-cols-2 gap-2 text-sm">
              <p><b>Name:</b> {selectedUser.name}</p>
              <p><b>Role:</b> <Badge variant="outline" className="text-[10px]">{selectedUser.role?.replace("_"," ")}</Badge></p>
              <p><b>Email:</b> {selectedUser.email}</p>
              <p><b>ID:</b> {selectedUser.id}</p>
              {selectedUser.language && <p><b>Language:</b> {selectedUser.language}</p>}
              {selectedUser.district && <p><b>Location:</b> {selectedUser.area}, {selectedUser.district}</p>}
              {selectedUser.commission_earned !== undefined && <p><b>Commission:</b> Rs.{selectedUser.commission_earned}</p>}
              {selectedUser.total_calls !== undefined && <p><b>Calls:</b> {selectedUser.total_calls}</p>}
              {selectedUser.total_sales !== undefined && <p><b>Sales:</b> Rs.{selectedUser.total_sales}</p>}
            </div>
          </div>
          {viewUserData.orders.length > 0 && <div>
            <h4 className="font-heading text-sm font-medium mb-2">Orders ({viewUserData.orders.length})</h4>
            <div className="space-y-1.5 max-h-40 overflow-y-auto">{viewUserData.orders.map(o => (
              <div key={o.id} className="border border-[#E5E3DB] rounded-lg p-2 flex justify-between text-xs">
                <div><p className="font-mono">{o.id}</p><p className="text-[#59615D]">{o.customer_name}</p></div>
                <div className="text-right"><p className="font-semibold">Rs.{o.total_amount}</p><Badge className={`text-[9px] ${o.status==="confirmed"?"bg-green-100 text-green-800":"bg-yellow-100 text-yellow-800"}`}>{o.status}</Badge></div>
              </div>
            ))}</div>
          </div>}
          {viewUserData.leads.length > 0 && <div>
            <h4 className="font-heading text-sm font-medium mb-2">Leads ({viewUserData.leads.length})</h4>
            <div className="space-y-1.5 max-h-40 overflow-y-auto">{viewUserData.leads.map(l => (
              <div key={l.id} className="border border-[#E5E3DB] rounded-lg p-2 flex justify-between text-xs">
                <div><p className="font-medium">{l.name}</p><p className="text-[#59615D]">{l.phone_number}</p></div>
                <Badge className={`text-[9px] ${l.status==="interested"?"bg-green-100 text-green-800":"bg-gray-100"}`}>{l.status}</Badge>
              </div>
            ))}</div>
          </div>}
          {viewUserData.commissions.length > 0 && <div>
            <h4 className="font-heading text-sm font-medium mb-2">Commissions ({viewUserData.commissions.length})</h4>
            <div className="space-y-1.5 max-h-40 overflow-y-auto">{viewUserData.commissions.map(c => (
              <div key={c.id} className="border border-[#E5E3DB] rounded-lg p-2 flex justify-between text-xs">
                <div><p className="font-mono">{c.order_id}</p><p className="text-[#59615D]">Rs.{c.order_amount}</p></div>
                <div className="text-right"><p className="font-semibold text-[#3B5249]">Rs.{c.commission_amount}</p><Badge className={`text-[9px] ${c.status==="paid"?"bg-green-100 text-green-800":"bg-yellow-100 text-yellow-800"}`}>{c.status}</Badge></div>
              </div>
            ))}</div>
          </div>}
          {viewUserData.orders.length === 0 && viewUserData.leads.length === 0 && viewUserData.commissions.length === 0 && (
            <p className="text-center py-4 text-[#59615D] text-sm">No activity data for this user yet</p>
          )}
        </div>}
      </DialogContent></Dialog>
    </div>
  );
}
