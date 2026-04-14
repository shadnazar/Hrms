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
import { Phone, Plus, LogOut, PhoneCall, Users, TrendingUp, Calendar, Sparkles, IndianRupee, Loader2, X } from "lucide-react";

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
  const [showAddLead, setShowAddLead] = useState(false);
  const [showCallLog, setShowCallLog] = useState(false);
  const [showOrder, setShowOrder] = useState(false);
  const [showAI, setShowAI] = useState(false);
  const [selectedLead, setSelectedLead] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showSalesScript, setShowSalesScript] = useState(false);

  // Forms
  const [leadForm, setLeadForm] = useState({ phone_number: "", name: "", source: "manual", product_interest: "general", remarks: "" });
  const [callForm, setCallForm] = useState({ status: "", customer_remarks: "", next_follow_up_date: "" });
  const [orderForm, setOrderForm] = useState({ customer_name: "", customer_phone: "", customer_address: "", items: [], payment_type: "cod" });
  const [aiMessage, setAiMessage] = useState("");
  const [aiResult, setAiResult] = useState(null);
  const [aiLoading, setAiLoading] = useState(false);

  const fetchData = useCallback(async () => {
    try {
      const [statsRes, leadsRes, prodsRes, commRes] = await Promise.all([
        axios.get(`${API}/dashboard/stats`), axios.get(`${API}/leads`),
        axios.get(`${API}/products`), axios.get(`${API}/commissions/my`)
      ]);
      setStats(statsRes.data.stats);
      setLeads(leadsRes.data.leads);
      setProducts(prodsRes.data.products);
      setCommission(commRes.data.summary);
    } catch (err) { console.error(err); }
    setLoading(false);
  }, []);

  useEffect(() => { fetchData(); }, [fetchData]);

  const filteredLeads = leads.filter(l => {
    if (tab === "today") return l.status === "new" || l.next_follow_up_date === new Date().toISOString().split("T")[0];
    if (tab === "interested") return l.status === "interested";
    if (tab === "not_interested") return l.status === "not_interested";
    return true;
  });

  const handleAddLead = async () => {
    if (!leadForm.phone_number) return toast.error("Phone number required");
    try {
      await axios.post(`${API}/leads`, leadForm);
      toast.success("Lead added!");
      setShowAddLead(false);
      setLeadForm({ phone_number: "", name: "", source: "manual", product_interest: "general", remarks: "" });
      fetchData();
    } catch (err) { toast.error(err.response?.data?.detail || "Failed"); }
  };

  const handleCallLog = async () => {
    if (!callForm.status) return toast.error("Select a status");
    try {
      await axios.put(`${API}/leads/${selectedLead.id}`, {
        status: callForm.status, customer_remarks: callForm.customer_remarks,
        next_follow_up_date: callForm.next_follow_up_date,
        call_log: { status: callForm.status, remarks: callForm.customer_remarks }
      });
      toast.success("Call logged!");
      setShowCallLog(false);
      setCallForm({ status: "", customer_remarks: "", next_follow_up_date: "" });
      fetchData();
    } catch (err) { toast.error("Failed to log call"); }
  };

  const handleCreateOrder = async () => {
    if (!orderForm.customer_name || orderForm.items.length === 0) return toast.error("Fill customer details and add items");
    const total = orderForm.items.reduce((s, i) => s + i.price * i.quantity, 0);
    try {
      await axios.post(`${API}/orders`, { ...orderForm, total_amount: total, lead_id: selectedLead?.id || "" });
      toast.success("Order created!");
      setShowOrder(false);
      setOrderForm({ customer_name: "", customer_phone: "", customer_address: "", items: [], payment_type: "cod" });
      fetchData();
    } catch (err) { toast.error("Failed to create order"); }
  };

  const handleAIParse = async () => {
    if (!aiMessage.trim()) return;
    setAiLoading(true);
    try {
      const { data } = await axios.post(`${API}/ai/parse-lead`, { message: aiMessage });
      setAiResult(data.parsed);
    } catch (err) { toast.error("AI parsing failed"); }
    setAiLoading(false);
  };

  const createLeadFromAI = () => {
    if (!aiResult) return;
    setLeadForm({ phone_number: "", name: aiResult.customer_name || "", source: "whatsapp", product_interest: aiResult.product_interest || "general", remarks: aiResult.inquiry_summary || "" });
    setShowAI(false);
    setShowAddLead(true);
  };

  const addItemToOrder = (product) => {
    const existing = orderForm.items.find(i => i.product_id === product.id);
    if (existing) {
      setOrderForm(f => ({ ...f, items: f.items.map(i => i.product_id === product.id ? { ...i, quantity: i.quantity + 1 } : i) }));
    } else {
      setOrderForm(f => ({ ...f, items: [...f.items, { product_id: product.id, product_name: product.name, price: product.price, quantity: 1 }] }));
    }
  };

  const removeItem = (pid) => setOrderForm(f => ({ ...f, items: f.items.filter(i => i.product_id !== pid) }));

  const logout = () => { localStorage.clear(); navigate("/login"); };

  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="telecaller-dashboard">
      <div className="max-w-md mx-auto">
        {/* Header */}
        <div className="bg-[#3B5249] text-white px-5 py-5 rounded-b-3xl">
          <div className="flex items-center justify-between mb-4">
            <div>
              <p className="text-xs uppercase tracking-[0.2em] text-white/70">Telecaller</p>
              <h2 className="font-heading text-xl font-medium">{user.name || "Telecaller"}</h2>
            </div>
            <Button variant="ghost" size="icon" onClick={logout} className="text-white hover:bg-white/20 rounded-full" data-testid="logout-btn">
              <LogOut className="w-5 h-5" />
            </Button>
          </div>
          {/* Stats */}
          <div className="grid grid-cols-4 gap-2">
            {[
              { label: "Today", value: stats.today_calls || 0, icon: PhoneCall },
              { label: "Total", value: stats.total_leads || 0, icon: Users },
              { label: "Converted", value: stats.interested || 0, icon: TrendingUp },
              { label: "Follow-ups", value: stats.follow_ups || 0, icon: Calendar }
            ].map((s, i) => (
              <div key={i} className="bg-white/15 rounded-xl p-3 text-center backdrop-blur-sm">
                <s.icon className="w-4 h-4 mx-auto mb-1 text-white/80" />
                <p className="text-lg font-bold">{s.value}</p>
                <p className="text-[10px] text-white/70 uppercase">{s.label}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Commission Card */}
        <div className="mx-4 -mt-3 bg-white rounded-2xl border border-[#E5E3DB] p-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-[#59615D] uppercase tracking-wider">Commission Earned</p>
              <p className="font-heading text-2xl font-semibold text-[#3B5249]" data-testid="commission-total">
                <IndianRupee className="w-5 h-5 inline" />{commission.total_earned}
              </p>
            </div>
            <div className="text-right text-xs text-[#59615D]">
              <p>Pending: <span className="text-[#D4A373] font-medium">{commission.total_pending}</span></p>
              <p>Paid: <span className="text-[#6B8E6B] font-medium">{commission.total_paid}</span></p>
            </div>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex gap-1 mx-4 mt-5 bg-white rounded-full border border-[#E5E3DB] p-1">
          {[
            { key: "today", label: "Today" }, { key: "interested", label: "Interested" },
            { key: "not_interested", label: "Lost" }, { key: "all", label: "All" }
          ].map(t => (
            <button key={t.key} onClick={() => setTab(t.key)}
              className={`flex-1 py-2 text-xs font-medium rounded-full transition-all ${tab === t.key ? "bg-[#3B5249] text-white" : "text-[#59615D] hover:bg-[#F9F8F6]"}`}
              data-testid={`tab-${t.key}`}>
              {t.label}
            </button>
          ))}
        </div>

        {/* Lead List */}
        <div className="px-4 py-4 space-y-3 pb-24">
          {filteredLeads.length === 0 && (
            <div className="text-center py-12 text-[#59615D]">
              <Phone className="w-10 h-10 mx-auto mb-3 opacity-30" />
              <p className="text-sm">No leads in this category</p>
            </div>
          )}
          {filteredLeads.map(lead => (
            <div key={lead.id} className="bg-white rounded-2xl border border-[#E5E3DB] p-4 hover:shadow-md transition-all duration-300 hover:-translate-y-0.5"
              data-testid={`lead-card-${lead.id}`}>
              <div className="flex items-start justify-between mb-2">
                <div>
                  <p className="font-heading font-medium text-[#2C3531]">{lead.name}</p>
                  <p className="text-sm text-[#59615D]">{lead.phone_number}</p>
                </div>
                <Badge className={`${STATUS_COLORS[lead.status] || "bg-gray-100"} text-[10px] uppercase`} data-testid={`lead-status-${lead.id}`}>
                  {lead.status?.replace("_", " ")}
                </Badge>
              </div>
              {lead.remarks && <p className="text-xs text-[#59615D] mb-3 line-clamp-2">{lead.remarks}</p>}
              <div className="flex gap-2">
                <Button size="sm" variant="outline" className="rounded-full text-xs border-[#E5E3DB] hover:bg-[#F9F8F6]"
                  onClick={() => { setSelectedLead(lead); setCallForm({ status: lead.status, customer_remarks: lead.customer_remarks || "", next_follow_up_date: lead.next_follow_up_date || "" }); setShowCallLog(true); }}
                  data-testid={`log-call-${lead.id}`}>
                  <PhoneCall className="w-3 h-3 mr-1" />Log Call
                </Button>
                {lead.status === "interested" && (
                  <Button size="sm" className="rounded-full text-xs bg-[#3B5249] hover:bg-[#4F6B60] text-white"
                    onClick={() => { setSelectedLead(lead); setOrderForm({ customer_name: lead.name, customer_phone: lead.phone_number, customer_address: "", items: [], payment_type: "cod" }); setShowOrder(true); }}
                    data-testid={`create-order-${lead.id}`}>
                    <IndianRupee className="w-3 h-3 mr-1" />Create Order
                  </Button>
                )}
              </div>
            </div>
          ))}
        </div>

        {/* FAB */}
        <div className="fixed bottom-6 right-1/2 translate-x-[calc(50%+6rem)] flex flex-col gap-3">
          <button onClick={() => setShowAI(true)} className="w-12 h-12 rounded-full bg-[#A66E4E] text-white shadow-lg flex items-center justify-center hover:bg-[#B88262] transition-all hover:scale-110" data-testid="ai-parse-fab">
            <Sparkles className="w-5 h-5" />
          </button>
          <button onClick={() => setShowAddLead(true)} className="w-14 h-14 rounded-full bg-[#3B5249] text-white shadow-xl flex items-center justify-center hover:bg-[#4F6B60] transition-all hover:scale-110" data-testid="add-lead-fab">
            <Plus className="w-6 h-6" />
          </button>
        </div>

        {/* Add Lead Dialog */}
        <Dialog open={showAddLead} onOpenChange={setShowAddLead}>
          <DialogContent className="max-w-sm rounded-2xl" data-testid="add-lead-dialog">
            <DialogHeader><DialogTitle className="font-heading">Add New Lead</DialogTitle></DialogHeader>
            <div className="space-y-4">
              <div><Label className="text-xs">Phone Number</Label><Input value={leadForm.phone_number} onChange={e => setLeadForm(f => ({ ...f, phone_number: e.target.value }))} placeholder="+91 9876543210" className="rounded-xl" data-testid="lead-phone-input" /></div>
              <div><Label className="text-xs">Customer Name</Label><Input value={leadForm.name} onChange={e => setLeadForm(f => ({ ...f, name: e.target.value }))} placeholder="Name" className="rounded-xl" data-testid="lead-name-input" /></div>
              <div><Label className="text-xs">Source</Label>
                <Select value={leadForm.source} onValueChange={v => setLeadForm(f => ({ ...f, source: v }))}>
                  <SelectTrigger className="rounded-xl" data-testid="lead-source-select"><SelectValue /></SelectTrigger>
                  <SelectContent><SelectItem value="manual">Manual</SelectItem><SelectItem value="whatsapp">WhatsApp</SelectItem><SelectItem value="referral">Referral</SelectItem><SelectItem value="website">Website</SelectItem></SelectContent>
                </Select>
              </div>
              <div><Label className="text-xs">Product Interest</Label>
                <Select value={leadForm.product_interest} onValueChange={v => setLeadForm(f => ({ ...f, product_interest: v }))}>
                  <SelectTrigger className="rounded-xl" data-testid="lead-interest-select"><SelectValue /></SelectTrigger>
                  <SelectContent><SelectItem value="general">General</SelectItem><SelectItem value="sunscreen">Sunscreen</SelectItem><SelectItem value="facewash">Face Wash</SelectItem><SelectItem value="bodylotion">Body Lotion</SelectItem></SelectContent>
                </Select>
              </div>
              <div><Label className="text-xs">Notes</Label><Textarea value={leadForm.remarks} onChange={e => setLeadForm(f => ({ ...f, remarks: e.target.value }))} placeholder="Notes..." className="rounded-xl" data-testid="lead-remarks-input" /></div>
              <Button onClick={handleAddLead} className="w-full rounded-full bg-[#3B5249] hover:bg-[#4F6B60] text-white" data-testid="submit-lead-btn">Add Lead</Button>
            </div>
          </DialogContent>
        </Dialog>

        {/* Call Log Dialog */}
        <Dialog open={showCallLog} onOpenChange={setShowCallLog}>
          <DialogContent className="max-w-sm rounded-2xl" data-testid="call-log-dialog">
            <DialogHeader><DialogTitle className="font-heading">Log Call - {selectedLead?.name}</DialogTitle></DialogHeader>
            <div className="space-y-4">
              <div><Label className="text-xs">Status</Label>
                <Select value={callForm.status} onValueChange={v => setCallForm(f => ({ ...f, status: v }))}>
                  <SelectTrigger className="rounded-xl" data-testid="call-status-select"><SelectValue placeholder="Select status" /></SelectTrigger>
                  <SelectContent><SelectItem value="interested">Interested</SelectItem><SelectItem value="not_interested">Not Interested</SelectItem><SelectItem value="follow_up">Follow Up</SelectItem><SelectItem value="new">New (No Answer)</SelectItem></SelectContent>
                </Select>
              </div>
              <div><Label className="text-xs">Remarks</Label><Textarea value={callForm.customer_remarks} onChange={e => setCallForm(f => ({ ...f, customer_remarks: e.target.value }))} placeholder="Call notes..." className="rounded-xl" data-testid="call-remarks-input" /></div>
              <div><Label className="text-xs">Next Follow-up Date</Label><Input type="date" value={callForm.next_follow_up_date} onChange={e => setCallForm(f => ({ ...f, next_follow_up_date: e.target.value }))} className="rounded-xl" data-testid="call-followup-input" /></div>
              <Button onClick={handleCallLog} className="w-full rounded-full bg-[#3B5249] hover:bg-[#4F6B60] text-white" data-testid="submit-call-log-btn">Save Call Log</Button>
            </div>
          </DialogContent>
        </Dialog>

        {/* Create Order Dialog */}
        <Dialog open={showOrder} onOpenChange={setShowOrder}>
          <DialogContent className="max-w-sm rounded-2xl max-h-[85vh] overflow-y-auto" data-testid="create-order-dialog">
            <DialogHeader><DialogTitle className="font-heading">Create Order</DialogTitle></DialogHeader>
            <div className="space-y-4">
              <div><Label className="text-xs">Customer Name</Label><Input value={orderForm.customer_name} onChange={e => setOrderForm(f => ({ ...f, customer_name: e.target.value }))} className="rounded-xl" data-testid="order-name-input" /></div>
              <div><Label className="text-xs">Phone</Label><Input value={orderForm.customer_phone} onChange={e => setOrderForm(f => ({ ...f, customer_phone: e.target.value }))} className="rounded-xl" data-testid="order-phone-input" /></div>
              <div><Label className="text-xs">Address</Label><Textarea value={orderForm.customer_address} onChange={e => setOrderForm(f => ({ ...f, customer_address: e.target.value }))} className="rounded-xl" data-testid="order-address-input" /></div>
              <div>
                <Label className="text-xs">Add Products</Label>
                <div className="space-y-2 mt-2 max-h-40 overflow-y-auto">
                  {products.map(p => (
                    <div key={p.id} className="flex items-center justify-between bg-[#F9F8F6] rounded-xl p-2.5">
                      <div><p className="text-sm font-medium">{p.name}</p><p className="text-xs text-[#59615D]">{p.category} - Rs.{p.price}</p></div>
                      <Button size="sm" variant="outline" className="rounded-full text-xs" onClick={() => addItemToOrder(p)} data-testid={`add-product-${p.id}`}><Plus className="w-3 h-3" /></Button>
                    </div>
                  ))}
                </div>
              </div>
              {orderForm.items.length > 0 && (
                <div className="border border-[#E5E3DB] rounded-xl p-3 space-y-2">
                  <p className="text-xs font-medium uppercase tracking-wider text-[#59615D]">Order Items</p>
                  {orderForm.items.map(i => (
                    <div key={i.product_id} className="flex items-center justify-between text-sm">
                      <span>{i.product_name} x{i.quantity}</span>
                      <div className="flex items-center gap-2">
                        <span className="font-medium">Rs.{i.price * i.quantity}</span>
                        <button onClick={() => removeItem(i.product_id)} className="text-red-400 hover:text-red-600"><X className="w-3 h-3" /></button>
                      </div>
                    </div>
                  ))}
                  <div className="border-t border-[#E5E3DB] pt-2 flex justify-between font-heading font-semibold">
                    <span>Total</span><span data-testid="order-total">Rs.{orderForm.items.reduce((s, i) => s + i.price * i.quantity, 0)}</span>
                  </div>
                </div>
              )}
              <div><Label className="text-xs">Payment Type</Label>
                <Select value={orderForm.payment_type} onValueChange={v => setOrderForm(f => ({ ...f, payment_type: v }))}>
                  <SelectTrigger className="rounded-xl" data-testid="order-payment-select"><SelectValue /></SelectTrigger>
                  <SelectContent><SelectItem value="cod">Cash on Delivery</SelectItem><SelectItem value="online">Online Payment</SelectItem><SelectItem value="upi">UPI</SelectItem></SelectContent>
                </Select>
              </div>
              <Button onClick={handleCreateOrder} className="w-full rounded-full bg-[#3B5249] hover:bg-[#4F6B60] text-white" data-testid="submit-order-btn">Submit Order</Button>
            </div>
          </DialogContent>
        </Dialog>

        {/* AI Parse Dialog */}
        <Dialog open={showAI} onOpenChange={setShowAI}>
          <DialogContent className="max-w-sm rounded-2xl" data-testid="ai-parse-dialog">
            <DialogHeader><DialogTitle className="font-heading flex items-center gap-2"><Sparkles className="w-5 h-5 text-[#A66E4E]" />AI Lead Parser</DialogTitle></DialogHeader>
            <div className="space-y-4">
              <Textarea value={aiMessage} onChange={e => setAiMessage(e.target.value)}
                placeholder="Paste customer WhatsApp message here..." className="rounded-xl min-h-[100px]" data-testid="ai-message-input" />
              <Button onClick={handleAIParse} disabled={aiLoading} className="w-full rounded-full bg-[#A66E4E] hover:bg-[#B88262] text-white" data-testid="ai-parse-btn">
                {aiLoading ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : <Sparkles className="w-4 h-4 mr-2" />}Parse with AI
              </Button>
              {aiResult && (
                <div className="bg-[#F9F8F6] rounded-xl p-4 space-y-2 animate-fade-in" data-testid="ai-result">
                  <p className="text-sm"><b>Name:</b> {aiResult.customer_name}</p>
                  <p className="text-sm"><b>Interest:</b> {aiResult.product_interest}</p>
                  <p className="text-sm"><b>Summary:</b> {aiResult.inquiry_summary}</p>
                  <p className="text-sm"><b>Urgency:</b> <Badge variant="outline">{aiResult.urgency}</Badge></p>
                  {aiResult.suggested_response && <p className="text-sm italic text-[#59615D]">"{aiResult.suggested_response}"</p>}
                  <Button onClick={createLeadFromAI} className="w-full rounded-full bg-[#3B5249] hover:bg-[#4F6B60] text-white mt-2" data-testid="create-lead-from-ai-btn">
                    Create Lead from AI Result
                  </Button>
                </div>
              )}
            </div>
          </DialogContent>
        </Dialog>
      </div>
    </div>
  );
}
