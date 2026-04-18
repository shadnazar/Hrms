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
import { Phone, Plus, LogOut, PhoneCall, Users, TrendingUp, Calendar, Sparkles, IndianRupee, Loader2, X, User, ClipboardList, RefreshCw, Heart, Wallet } from "lucide-react";
import RoleGuidelines from "../components/RoleGuidelines";

const API = "/api";
const STATUS_COLORS = { new: "bg-blue-100 text-blue-800", interested: "bg-green-100 text-green-800", not_interested: "bg-red-100 text-red-800", follow_up: "bg-yellow-100 text-yellow-800", order_created: "bg-purple-100 text-purple-800", converted: "bg-emerald-100 text-emerald-800" };

export default function TelecallerDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [stats, setStats] = useState({});
  const [leads, setLeads] = useState([]);
  const [tab, setTab] = useState("today");
  const [products, setProducts] = useState([]);
  const [commission, setCommission] = useState({ total_earned: 0, total_pending: 0, total_paid: 0 });
  const [profile, setProfile] = useState({ earnings: {} });
  const [tasks, setTasks] = useState([]);
  const [instructions, setInstructions] = useState([]);
  const [showAddLead, setShowAddLead] = useState(false);
  const [showCallLog, setShowCallLog] = useState(false);
  const [showOrder, setShowOrder] = useState(false);
  const [showAI, setShowAI] = useState(false);
  const [showProfile, setShowProfile] = useState(false);
  const [showCustomerLog, setShowCustomerLog] = useState(false);
  const [showFundRequest, setShowFundRequest] = useState(false);
  const [showSalesScript, setShowSalesScript] = useState(false);
  const [selectedLead, setSelectedLead] = useState(null);
  const [customerOrders, setCustomerOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [leadForm, setLeadForm] = useState({ phone_number: "", name: "", source: "manual", product_interest: "general", remarks: "" });
  const [callForm, setCallForm] = useState({ status: "", customer_remarks: "", next_follow_up_date: "", next_follow_up_time: "" });
  const [orderForm, setOrderForm] = useState({ customer_name: "", customer_phone: "", customer_address: "", items: [], payment_type: "cod" });
  const [aiMessage, setAiMessage] = useState("");
  const [aiResult, setAiResult] = useState(null);
  const [aiLoading, setAiLoading] = useState(false);
  const [fundForm, setFundForm] = useState({ amount: 0, reason: "", category: "travel" });
  const [pwForm, setPwForm] = useState({ old_password: "", new_password: "" });

  const fetchData = useCallback(async () => {
    try {
      const [sR, lR, pR, cR, prR, tR, iR] = await Promise.all([
        axios.get(`${API}/dashboard/stats`), axios.get(`${API}/leads`), axios.get(`${API}/products`),
        axios.get(`${API}/commissions/my`), axios.get(`${API}/profile`),
        axios.get(`${API}/tasks`), axios.get(`${API}/instructions`)
      ]);
      setStats(sR.data.stats); setLeads(lR.data.leads); setProducts(pR.data.products);
      setCommission(cR.data.summary); setProfile(prR.data); setTasks(tR.data.tasks); setInstructions(iR.data.instructions);
    } catch (err) { console.error(err); }
    setLoading(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const today = new Date().toISOString().split("T")[0];
  const filteredLeads = leads.filter(l => {
    if (tab === "today") return l.status === "new" || l.next_follow_up_date === today || l.next_relationship_date === today || l.next_repeat_order_date === today || (l.status === "not_interested" && l.next_follow_up_date && l.next_follow_up_date <= today);
    if (tab === "repeat") return l.next_repeat_order_date === today;
    if (tab === "relationship") return l.next_relationship_date === today;
    if (tab === "interested") return l.status === "interested";
    if (tab === "tasks") return false;
    return true;
  });

  const handleAddLead = async () => {
    if (!leadForm.phone_number) return toast.error("Phone required");
    try { await axios.post(`${API}/leads`, leadForm); toast.success("Lead added!"); setShowAddLead(false); setLeadForm({ phone_number: "", name: "", source: "manual", product_interest: "general", remarks: "" }); fetchData(); }
    catch (err) { toast.error(err.response?.data?.detail || "Failed"); }
  };
  const handleCallLog = async () => {
    if (!callForm.status) return toast.error("Select status");
    try { await axios.put(`${API}/leads/${selectedLead.id}`, { status: callForm.status, customer_remarks: callForm.customer_remarks, next_follow_up_date: callForm.next_follow_up_date, next_follow_up_time: callForm.next_follow_up_time, call_log: { status: callForm.status, remarks: callForm.customer_remarks } }); toast.success("Logged!"); setShowCallLog(false); fetchData(); }
    catch (err) { toast.error("Failed"); }
  };
  const handleCreateOrder = async () => {
    if (!orderForm.customer_name || orderForm.items.length === 0) return toast.error("Fill details");
    const total = orderForm.items.reduce((s, i) => s + i.price * i.quantity, 0);
    try { await axios.post(`${API}/orders`, { ...orderForm, total_amount: total, lead_id: selectedLead?.id || "" }); toast.success("Order created!"); setShowOrder(false); setOrderForm({ customer_name: "", customer_phone: "", customer_address: "", items: [], payment_type: "cod" }); fetchData(); }
    catch (err) { toast.error("Failed"); }
  };
  const handleAIParse = async () => {
    if (!aiMessage.trim()) return; setAiLoading(true);
    try { const { data } = await axios.post(`${API}/ai/parse-lead`, { message: aiMessage }); setAiResult(data.parsed); } catch { toast.error("AI failed"); }
    setAiLoading(false);
  };
  const openCustomerLog = async (lead) => {
    setSelectedLead(lead); setShowCustomerLog(true);
    try { const { data } = await axios.get(`${API}/leads/${lead.id}`); setCustomerOrders(data.orders || []); setSelectedLead(data.lead); } catch (err) { console.error("Failed to load customer log:", err); }
  };
  const handleFundRequest = async () => {
    if (!fundForm.amount || !fundForm.reason) return toast.error("Fill details");
    try { await axios.post(`${API}/fund-requests`, fundForm); toast.success("Fund request sent!"); setShowFundRequest(false); setFundForm({ amount: 0, reason: "", category: "travel" }); } catch { toast.error("Failed"); }
  };
  const handlePwChange = async () => {
    if (!pwForm.old_password || !pwForm.new_password) return toast.error("Fill both fields");
    try { await axios.put(`${API}/profile/password`, pwForm); toast.success("Password changed!"); setPwForm({ old_password: "", new_password: "" }); } catch (e) { toast.error(e.response?.data?.detail || "Failed"); }
  };
  const addItemToOrder = (p) => { const ex = orderForm.items.find(i => i.product_id === p.id); if (ex) setOrderForm(f => ({ ...f, items: f.items.map(i => i.product_id === p.id ? { ...i, quantity: i.quantity + 1 } : i) })); else setOrderForm(f => ({ ...f, items: [...f.items, { product_id: p.id, product_name: p.name, price: p.price, quantity: 1 }] })); };
  const logout = () => { localStorage.clear(); navigate("/login"); };

  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="telecaller-dashboard">
      <div className="max-w-md mx-auto">
        {/* Header */}
        <div className="bg-[#3B5249] text-white px-5 py-5 rounded-b-3xl">
          <div className="flex items-center justify-between mb-4">
            <div><p className="text-xs uppercase tracking-[0.2em] text-white/70">Telecaller</p><h2 className="font-heading text-xl font-medium">{user.name}</h2></div>
            <div className="flex gap-2">
              <Button variant="ghost" size="icon" onClick={() => setShowProfile(true)} className="text-white hover:bg-white/20 rounded-full" data-testid="profile-btn"><User className="w-5 h-5" /></Button>
              <Button variant="ghost" size="icon" onClick={logout} className="text-white hover:bg-white/20 rounded-full" data-testid="logout-btn"><LogOut className="w-5 h-5" /></Button>
            </div>
          </div>
          <div className="grid grid-cols-4 gap-2">
            {[{ l: "Today", v: stats.today_calls || 0, i: PhoneCall }, { l: "Repeat", v: stats.repeat_orders || 0, i: RefreshCw }, { l: "Relation", v: stats.relationship_calls || 0, i: Heart }, { l: "Tasks", v: stats.pending_tasks || 0, i: ClipboardList }].map((s, i) => (
              <div key={i} className="bg-white/15 rounded-xl p-3 text-center backdrop-blur-sm">
                <s.i className="w-4 h-4 mx-auto mb-1 text-white/80" /><p className="text-lg font-bold">{s.v}</p><p className="text-[10px] text-white/70 uppercase">{s.l}</p>
              </div>
            ))}
          </div>
        </div>
        {/* Commission + Earnings */}
        <div className="mx-4 -mt-3 bg-white rounded-2xl border border-[#E5E3DB] p-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div><p className="text-xs text-[#59615D] uppercase tracking-wider">Commission</p><p className="font-heading text-2xl font-semibold text-[#3B5249]" data-testid="commission-total"><IndianRupee className="w-5 h-5 inline" />{commission.total_earned}</p></div>
            <div className="text-right text-xs text-[#59615D]">
              <p>Today: <span className="text-[#3B5249] font-medium">Rs.{profile.earnings?.daily_commission || 0}</span></p>
              <p>Month: <span className="text-[#3B5249] font-medium">Rs.{profile.earnings?.monthly_commission || 0}</span></p>
            </div>
          </div>
        </div>
        {/* Tabs */}
        <div className="mx-4 mt-3"><RoleGuidelines role="telecaller" /></div>
        <div className="flex gap-1 mx-4 mt-2 bg-white rounded-full border border-[#E5E3DB] p-1 overflow-x-auto">
          {[{ k: "today", l: "Today" }, { k: "repeat", l: "Repeat" }, { k: "relationship", l: "Relation" }, { k: "interested", l: "Hot" }, { k: "tasks", l: "Tasks" }, { k: "all", l: "All" }].map(t => (
            <button key={t.k} onClick={() => setTab(t.k)} className={`flex-shrink-0 px-3 py-2 text-xs font-medium rounded-full transition-all ${tab === t.k ? "bg-[#3B5249] text-white" : "text-[#59615D]"}`} data-testid={`tab-${t.k}`}>{t.l}</button>
          ))}
        </div>
        {/* Content */}
        <div className="px-4 py-4 space-y-3 pb-24">
          {tab === "tasks" ? (
            <div className="space-y-3">
              <h3 className="font-heading text-base font-medium">My Tasks</h3>
              {tasks.filter(t => t.status === "pending").length === 0 && <p className="text-sm text-[#59615D] text-center py-8">No pending tasks</p>}
              {tasks.filter(t => t.status === "pending").map(t => (
                <div key={t.id} className="bg-white rounded-2xl border border-[#E5E3DB] p-4" data-testid={`task-${t.id}`}>
                  <div className="flex justify-between items-start"><p className="font-medium text-sm">{t.title}</p><Badge variant="outline" className="text-[10px]">{t.priority}</Badge></div>
                  <p className="text-xs text-[#59615D] mt-1">{t.description}</p>
                  {t.due_date && <p className="text-xs text-[#A66E4E] mt-1">Due: {t.due_date}</p>}
                  <Button size="sm" className="mt-2 rounded-full text-xs bg-[#6B8E6B] text-white" onClick={async () => { await axios.put(`${API}/tasks/${t.id}`, { status: "completed" }); toast.success("Done!"); fetchData(); }} data-testid={`complete-task-${t.id}`}>Mark Done</Button>
                </div>
              ))}
              {instructions.length > 0 && (<>
                <h3 className="font-heading text-base font-medium mt-6">Instructions</h3>
                {instructions.map(i => (<div key={i.id} className="bg-white rounded-2xl border border-[#E5E3DB] p-4"><p className="font-medium text-sm">{i.title}</p><p className="text-xs text-[#59615D] mt-1 whitespace-pre-wrap">{i.content}</p></div>))}
              </>)}
            </div>
          ) : (<>
            {filteredLeads.length === 0 && <div className="text-center py-12 text-[#59615D]"><Phone className="w-10 h-10 mx-auto mb-3 opacity-30" /><p className="text-sm">No leads here</p></div>}
            {filteredLeads.map(lead => (
              <div key={lead.id} className="bg-white rounded-2xl border border-[#E5E3DB] p-4 hover:shadow-md transition-all" data-testid={`lead-card-${lead.id}`}>
                <div className="flex items-start justify-between mb-2">
                  <div className="cursor-pointer" onClick={() => openCustomerLog(lead)}><p className="font-heading font-medium text-[#2C3531]">{lead.name}</p><p className="text-sm text-[#59615D]">{lead.phone_number}</p></div>
                  <div className="flex flex-col items-end gap-1">
                    <Badge className={`${STATUS_COLORS[lead.status] || "bg-gray-100"} text-[10px]`}>{lead.status?.replace("_", " ")}</Badge>
                    {lead.last_order_date && <Badge className="bg-emerald-100 text-emerald-800 text-[10px]" data-testid={`repeat-badge-${lead.id}`}>REPEAT CUSTOMER</Badge>}
                    {lead.next_repeat_order_date === today && <Badge className="bg-orange-100 text-orange-800 text-[10px]">REPEAT ORDER DUE</Badge>}
                    {lead.next_repeat_order_date && lead.next_repeat_order_date !== today && lead.next_repeat_order_date > today && <Badge className="bg-orange-50 text-orange-600 text-[9px]">Repeat: {lead.next_repeat_order_date}</Badge>}
                    {lead.next_relationship_date === today && <Badge className="bg-pink-100 text-pink-800 text-[10px]">RELATIONSHIP CALL</Badge>}
                    {lead.next_relationship_date && lead.next_relationship_date !== today && lead.next_relationship_date > today && <Badge className="bg-pink-50 text-pink-600 text-[9px]">Relation: {lead.next_relationship_date}</Badge>}
                  </div>
                </div>
                {lead.remarks && <p className="text-xs text-[#59615D] mb-3 line-clamp-2">{lead.remarks}</p>}
                {lead.callback_by && !lead.callback_done && new Date(lead.callback_by) > new Date() && <div className="bg-red-50 border border-red-200 rounded-lg p-2 mb-2 flex items-center gap-2"><span className="text-[10px] font-bold text-red-700">CALLBACK IN 15 MIN</span><span className="text-[9px] text-red-500">{new Date(lead.callback_by).toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'})}</span></div>}
                {lead.callback_by && !lead.callback_done && new Date(lead.callback_by) <= new Date() && <div className="bg-red-100 border border-red-300 rounded-lg p-2 mb-2 animate-pulse"><span className="text-[10px] font-bold text-red-800">OVERDUE CALLBACK — Call now!</span></div>}
                <div className="flex gap-2">
                  <a href={`tel:${lead.phone_number}`} className="inline-flex"><Button size="sm" variant="outline" className="rounded-full text-xs border-[#E5E3DB]" onClick={() => { setSelectedLead(lead); setCallForm({ status: lead.status, customer_remarks: "", next_follow_up_date: "", next_follow_up_time: "" }); setShowCallLog(true); }} data-testid={`log-call-${lead.id}`}><PhoneCall className="w-3 h-3 mr-1" />Log Call</Button></a>
                  {(lead.status === "interested" || lead.status === "converted") && (
                    <Button size="sm" className="rounded-full text-xs bg-[#3B5249] hover:bg-[#4F6B60] text-white" onClick={() => { setSelectedLead(lead); setOrderForm({ customer_name: lead.name, customer_phone: lead.phone_number, customer_address: "", items: [], payment_type: "cod" }); setShowOrder(true); }} data-testid={`create-order-${lead.id}`}><IndianRupee className="w-3 h-3 mr-1" />Order</Button>
                  )}
                </div>
              </div>
            ))}
          </>)}
        </div>
        {/* FABs */}
        <div className="fixed bottom-6 right-1/2 translate-x-[calc(50%+6rem)] flex flex-col gap-3">
          <button onClick={() => setShowFundRequest(true)} className="w-10 h-10 rounded-full bg-[#D4A373] text-white shadow-lg flex items-center justify-center hover:scale-110 transition-all" data-testid="fund-request-fab"><Wallet className="w-4 h-4" /></button>
          <button onClick={() => setShowAI(true)} className="w-12 h-12 rounded-full bg-[#A66E4E] text-white shadow-lg flex items-center justify-center hover:scale-110 transition-all" data-testid="ai-parse-fab"><Sparkles className="w-5 h-5" /></button>
          <button onClick={() => setShowAddLead(true)} className="w-14 h-14 rounded-full bg-[#3B5249] text-white shadow-xl flex items-center justify-center hover:scale-110 transition-all" data-testid="add-lead-fab"><Plus className="w-6 h-6" /></button>
        </div>
        {/* Add Lead Dialog */}
        <Dialog open={showAddLead} onOpenChange={setShowAddLead}><DialogContent className="max-w-sm rounded-2xl" data-testid="add-lead-dialog"><DialogHeader><DialogTitle className="font-heading">Add New Lead</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <div><Label className="text-xs">Phone Number</Label><Input value={leadForm.phone_number} onChange={e => setLeadForm(f => ({ ...f, phone_number: e.target.value }))} placeholder="+91 9876543210" className="rounded-xl" data-testid="lead-phone-input" /></div>
            <div><Label className="text-xs">Name</Label><Input value={leadForm.name} onChange={e => setLeadForm(f => ({ ...f, name: e.target.value }))} className="rounded-xl" data-testid="lead-name-input" /></div>
            <div><Label className="text-xs">Date</Label><Input type="date" value={today} disabled className="rounded-xl bg-gray-50" /></div>
            <div><Label className="text-xs">Source</Label><Select value={leadForm.source} onValueChange={v => setLeadForm(f => ({ ...f, source: v }))}><SelectTrigger className="rounded-xl" data-testid="lead-source-select"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="manual">Manual</SelectItem><SelectItem value="whatsapp">WhatsApp</SelectItem><SelectItem value="referral">Referral</SelectItem></SelectContent></Select></div>
            <div><Label className="text-xs">Interest</Label><Select value={leadForm.product_interest} onValueChange={v => setLeadForm(f => ({ ...f, product_interest: v }))}><SelectTrigger className="rounded-xl"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="general">General</SelectItem><SelectItem value="sunscreen">Sunscreen</SelectItem><SelectItem value="facewash">Face Wash</SelectItem><SelectItem value="bodylotion">Body Lotion</SelectItem></SelectContent></Select></div>
            <div><Label className="text-xs">Notes</Label><Textarea value={leadForm.remarks} onChange={e => setLeadForm(f => ({ ...f, remarks: e.target.value }))} className="rounded-xl" data-testid="lead-remarks-input" /></div>
            <Button onClick={handleAddLead} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-lead-btn">Add Lead</Button>
          </div>
        </DialogContent></Dialog>
        {/* Call Log Dialog */}
        <Dialog open={showCallLog} onOpenChange={setShowCallLog}><DialogContent className="max-w-sm rounded-2xl" data-testid="call-log-dialog"><DialogHeader><DialogTitle className="font-heading">Log Call - {selectedLead?.name}</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <div><Label className="text-xs">Status</Label><Select value={callForm.status} onValueChange={v => setCallForm(f => ({ ...f, status: v }))}><SelectTrigger className="rounded-xl" data-testid="call-status-select"><SelectValue placeholder="Select" /></SelectTrigger><SelectContent><SelectItem value="interested">Interested</SelectItem><SelectItem value="not_interested">Not Interested</SelectItem><SelectItem value="follow_up">Follow Up</SelectItem><SelectItem value="new">No Answer</SelectItem></SelectContent></Select></div>
            <div><Label className="text-xs">Remarks</Label><Textarea value={callForm.customer_remarks} onChange={e => setCallForm(f => ({ ...f, customer_remarks: e.target.value }))} className="rounded-xl" data-testid="call-remarks-input" /></div>
            <div><Label className="text-xs">Next Follow-up</Label><Input type="date" value={callForm.next_follow_up_date} onChange={e => setCallForm(f => ({ ...f, next_follow_up_date: e.target.value }))} className="rounded-xl" data-testid="call-followup-input" /></div>
            <div><Label className="text-xs">Follow-up Time</Label><Input type="time" value={callForm.next_follow_up_time} onChange={e => setCallForm(f => ({ ...f, next_follow_up_time: e.target.value }))} className="rounded-xl" data-testid="call-followup-time" /></div>
            {callForm.status === "not_interested" && <div className="bg-yellow-50 rounded-xl p-3 text-xs text-yellow-800 border border-yellow-200"><b>Don't give up!</b> Every "no" brings you closer to a "yes". Try a different angle next time — offer a free sample, share a customer success story, or call back in 3-7 days.</div>}
            <Button onClick={handleCallLog} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-call-log-btn">Save</Button>
          </div>
        </DialogContent></Dialog>
        {/* Create Order Dialog */}
        <Dialog open={showOrder} onOpenChange={setShowOrder}><DialogContent className="max-w-sm rounded-2xl max-h-[85vh] overflow-y-auto" data-testid="create-order-dialog"><DialogHeader><DialogTitle className="font-heading">Create Order</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <div><Label className="text-xs">Customer</Label><Input value={orderForm.customer_name} onChange={e => setOrderForm(f => ({ ...f, customer_name: e.target.value }))} className="rounded-xl" data-testid="order-name-input" /></div>
            <div><Label className="text-xs">Phone</Label><Input value={orderForm.customer_phone} onChange={e => setOrderForm(f => ({ ...f, customer_phone: e.target.value }))} className="rounded-xl" data-testid="order-phone-input" /></div>
            <div><Label className="text-xs">Address</Label><Textarea value={orderForm.customer_address} onChange={e => setOrderForm(f => ({ ...f, customer_address: e.target.value }))} className="rounded-xl" data-testid="order-address-input" /></div>
            <Label className="text-xs">Products</Label>
            <div className="space-y-1.5 max-h-32 overflow-y-auto">{products.map(p => (<div key={p.id} className="flex items-center justify-between bg-[#F9F8F6] rounded-xl p-2"><div><p className="text-xs font-medium">{p.name}</p><p className="text-[10px] text-[#59615D]">Rs.{p.price}</p></div><Button size="sm" variant="outline" className="rounded-full h-7 text-xs" onClick={() => addItemToOrder(p)} data-testid={`add-product-${p.id}`}><Plus className="w-3 h-3" /></Button></div>))}</div>
            {orderForm.items.length > 0 && <div className="border border-[#E5E3DB] rounded-xl p-3 space-y-1">{orderForm.items.map(i => (<div key={i.product_id} className="flex justify-between text-xs"><span>{i.product_name} x{i.quantity}</span><div className="flex gap-2"><span>Rs.{i.price*i.quantity}</span><button onClick={() => setOrderForm(f => ({...f,items:f.items.filter(x=>x.product_id!==i.product_id)}))} className="text-red-400"><X className="w-3 h-3"/></button></div></div>))}<div className="border-t pt-1 flex justify-between font-semibold text-sm"><span>Total</span><span data-testid="order-total">Rs.{orderForm.items.reduce((s,i)=>s+i.price*i.quantity,0)}</span></div></div>}
            <div><Label className="text-xs">Payment</Label><Select value={orderForm.payment_type} onValueChange={v => setOrderForm(f => ({...f,payment_type:v}))}><SelectTrigger className="rounded-xl" data-testid="order-payment-select"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="cod">COD</SelectItem><SelectItem value="online">Online (Prepaid)</SelectItem><SelectItem value="upi">UPI</SelectItem></SelectContent></Select></div>
            {(orderForm.payment_type === "online" || orderForm.payment_type === "upi") && (
              <div><Label className="text-xs">Payment Proof Screenshot</Label>
                <input type="file" accept="image/jpeg,image/png,image/webp" className="w-full text-xs border border-[#E5E3DB] rounded-xl p-2 file:mr-2 file:rounded-full file:border-0 file:bg-[#3B5249] file:text-white file:text-xs file:px-3 file:py-1" data-testid="payment-proof-input"
                  onChange={async(e)=>{const f=e.target.files[0];if(!f)return;const fd=new FormData();fd.append("file",f);try{const{data}=await axios.post(`${API}/upload/payment-proof`,fd,{headers:{"Content-Type":"multipart/form-data"}});setOrderForm(prev=>({...prev,payment_proof_path:data.path}));toast.success("Proof uploaded!");}catch{toast.error("Upload failed");}}}/>
                {orderForm.payment_proof_path && <p className="text-xs text-[#6B8E6B] mt-1">Uploaded successfully</p>}
              </div>
            )}
            <Button onClick={handleCreateOrder} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-order-btn">Submit Order</Button>
          </div>
        </DialogContent></Dialog>
        {/* Customer Log Dialog */}
        <Dialog open={showCustomerLog} onOpenChange={setShowCustomerLog}><DialogContent className="max-w-sm rounded-2xl max-h-[85vh] overflow-y-auto" data-testid="customer-log-dialog"><DialogHeader><DialogTitle className="font-heading">Customer Details</DialogTitle></DialogHeader>
          {selectedLead && <div className="space-y-4">
            <div className="bg-[#F9F8F6] rounded-xl p-4"><p className="font-heading font-semibold text-lg">{selectedLead.name}</p><p className="text-sm text-[#59615D]">{selectedLead.phone_number}</p><Badge className={`${STATUS_COLORS[selectedLead.status]} text-[10px] mt-1`}>{selectedLead.status}</Badge></div>
            <div className="space-y-1 text-xs"><p><b>Source:</b> {selectedLead.source}</p><p><b>Interest:</b> {selectedLead.product_interest}</p><p><b>Created:</b> {selectedLead.created_at?.slice(0,10)}</p>{selectedLead.last_order_date && <p><b>Last Order:</b> {selectedLead.last_order_date}</p>}{selectedLead.next_repeat_order_date && <p><b>Next Repeat:</b> {selectedLead.next_repeat_order_date}</p>}{selectedLead.next_relationship_date && <p><b>Next Relationship Call:</b> {selectedLead.next_relationship_date}</p>}</div>
            {selectedLead.call_logs?.length > 0 && <div><p className="font-heading text-sm font-medium mb-2">Call History ({selectedLead.call_logs.length})</p>{selectedLead.call_logs.map((cl,i) => (<div key={i} className="bg-[#F9F8F6] rounded-lg p-2 mb-1 text-xs"><div className="flex justify-between"><Badge variant="outline" className="text-[10px]">{cl.status}</Badge><span className="text-[#59615D]">{cl.logged_at?.slice(0,10)}</span></div>{cl.remarks && <p className="mt-1 text-[#59615D]">{cl.remarks}</p>}</div>))}</div>}
            {customerOrders.length > 0 && <div><p className="font-heading text-sm font-medium mb-2">Orders ({customerOrders.length})</p>{customerOrders.map(o => (<div key={o.id} className="border border-[#E5E3DB] rounded-lg p-2 mb-1 text-xs"><div className="flex justify-between"><span className="font-mono">{o.id}</span><Badge className={`text-[10px] ${o.status==="confirmed"?"bg-green-100 text-green-800":"bg-yellow-100 text-yellow-800"}`}>{o.status}</Badge></div><p>Rs.{o.total_amount} | {o.payment_type}</p></div>))}</div>}
          </div>}
        </DialogContent></Dialog>
        {/* AI Dialog */}
        <Dialog open={showAI} onOpenChange={setShowAI}><DialogContent className="max-w-sm rounded-2xl" data-testid="ai-parse-dialog"><DialogHeader><DialogTitle className="font-heading flex items-center gap-2"><Sparkles className="w-5 h-5 text-[#A66E4E]" />AI Lead Parser</DialogTitle></DialogHeader>
          <div className="space-y-3"><Textarea value={aiMessage} onChange={e => setAiMessage(e.target.value)} placeholder="Paste customer message..." className="rounded-xl min-h-[80px]" data-testid="ai-message-input" /><Button onClick={handleAIParse} disabled={aiLoading} className="w-full rounded-full bg-[#A66E4E] text-white" data-testid="ai-parse-btn">{aiLoading ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : <Sparkles className="w-4 h-4 mr-2" />}Parse</Button>
            {aiResult && <div className="bg-[#F9F8F6] rounded-xl p-3 space-y-1 text-sm animate-fade-in" data-testid="ai-result"><p><b>Name:</b> {aiResult.customer_name}</p><p><b>Interest:</b> {aiResult.product_interest}</p><p><b>Summary:</b> {aiResult.inquiry_summary}</p><p><b>Urgency:</b> {aiResult.urgency}</p><Button onClick={() => { setLeadForm({phone_number:"",name:aiResult.customer_name||"",source:"whatsapp",product_interest:aiResult.product_interest||"general",remarks:aiResult.inquiry_summary||""}); setShowAI(false); setShowAddLead(true); }} className="w-full rounded-full bg-[#3B5249] text-white mt-2 text-xs" data-testid="create-lead-from-ai-btn">Create Lead</Button></div>}
          </div>
        </DialogContent></Dialog>
        {/* Fund Request Dialog */}
        <Dialog open={showFundRequest} onOpenChange={setShowFundRequest}><DialogContent className="max-w-sm rounded-2xl" data-testid="fund-request-dialog"><DialogHeader><DialogTitle className="font-heading">Fund Request</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <div><Label className="text-xs">Amount (Rs.)</Label><Input type="number" value={fundForm.amount} onChange={e => setFundForm(f => ({...f,amount:Number(e.target.value)}))} className="rounded-xl" data-testid="fund-amount-input" /></div>
            <div><Label className="text-xs">Category</Label><Select value={fundForm.category} onValueChange={v => setFundForm(f => ({...f,category:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="travel">Travel</SelectItem><SelectItem value="marketing">Marketing</SelectItem><SelectItem value="supplies">Supplies</SelectItem><SelectItem value="other">Other</SelectItem></SelectContent></Select></div>
            <div><Label className="text-xs">Reason</Label><Textarea value={fundForm.reason} onChange={e => setFundForm(f => ({...f,reason:e.target.value}))} className="rounded-xl" data-testid="fund-reason-input" /></div>
            <Button onClick={handleFundRequest} className="w-full rounded-full bg-[#A66E4E] text-white" data-testid="submit-fund-request-btn">Submit Request</Button>
          </div>
        </DialogContent></Dialog>
        {/* Profile Dialog */}
        <Dialog open={showProfile} onOpenChange={setShowProfile}><DialogContent className="max-w-sm rounded-2xl max-h-[85vh] overflow-y-auto" data-testid="profile-dialog"><DialogHeader><DialogTitle className="font-heading">My Profile</DialogTitle></DialogHeader>
          <div className="space-y-4">
            <div className="bg-[#F9F8F6] rounded-xl p-4 text-center"><p className="font-heading text-lg font-semibold">{user.name}</p><p className="text-xs text-[#59615D]">{user.email}</p><Badge className="mt-1 bg-[#3B5249] text-white text-[10px]">Telecaller</Badge></div>
            <div className="grid grid-cols-2 gap-3">
              <div className="bg-white border border-[#E5E3DB] rounded-xl p-3 text-center"><p className="text-xs text-[#59615D]">Today Sales</p><p className="font-heading font-semibold">Rs.{profile.earnings?.daily_sales || 0}</p></div>
              <div className="bg-white border border-[#E5E3DB] rounded-xl p-3 text-center"><p className="text-xs text-[#59615D]">Month Sales</p><p className="font-heading font-semibold">Rs.{profile.earnings?.monthly_sales || 0}</p></div>
              <div className="bg-white border border-[#E5E3DB] rounded-xl p-3 text-center"><p className="text-xs text-[#59615D]">Today Commission</p><p className="font-heading font-semibold text-[#3B5249]">Rs.{profile.earnings?.daily_commission || 0}</p></div>
              <div className="bg-white border border-[#E5E3DB] rounded-xl p-3 text-center"><p className="text-xs text-[#59615D]">Month Commission</p><p className="font-heading font-semibold text-[#3B5249]">Rs.{profile.earnings?.monthly_commission || 0}</p></div>
            </div>
            <div className="border-t border-[#E5E3DB] pt-4"><p className="font-heading text-sm font-medium mb-3">Change Password</p>
              <div className="space-y-2"><Input type="password" placeholder="Current password" value={pwForm.old_password} onChange={e => setPwForm(f => ({...f,old_password:e.target.value}))} className="rounded-xl" data-testid="pw-old-input" /><Input type="password" placeholder="New password" value={pwForm.new_password} onChange={e => setPwForm(f => ({...f,new_password:e.target.value}))} className="rounded-xl" data-testid="pw-new-input" /><Button onClick={handlePwChange} className="w-full rounded-full bg-[#A66E4E] text-white" data-testid="pw-change-btn">Change Password</Button></div>
            </div>
          </div>
        </DialogContent></Dialog>
      </div>
    </div>
  );
}
