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
import { LogOut, Loader2, Phone, Plus, Target, Calendar, ClipboardList, UserPlus } from "lucide-react";
import RoleGuidelines from "../components/RoleGuidelines";

const API = "/api";
const CALL_TYPES = [
  { value: "influencer_outreach", label: "Influencer Outreach" },
  { value: "product_sale", label: "Product Sale" },
  { value: "investor_call", label: "Investor Call" },
  { value: "plumber_call", label: "Plumber / Maintenance" },
  { value: "technician_call", label: "Technician Coordination" },
  { value: "complaint_handling", label: "Complaint Handling" },
  { value: "follow_up", label: "Follow Up" },
  { value: "general", label: "General Call" },
];

export default function InHouseTelecallerDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [callLogs, setCallLogs] = useState([]);
  const [influencers, setInfluencers] = useState([]);
  const [goals, setGoals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddCall, setShowAddCall] = useState(false);
  const [showAddInfluencer, setShowAddInfluencer] = useState(false);
  const [showSetGoal, setShowSetGoal] = useState(false);
  const [callForm, setCallForm] = useState({ call_type: "general", contact_name: "", contact_phone: "", notes: "", status: "completed", follow_up_date: "" });
  const [influencerForm, setInfluencerForm] = useState({ name: "", platform: "instagram", followers: 0, contact_phone: "", contact_email: "", niche: "", status: "new" });
  const [goalForm, setGoalForm] = useState({ target_calls: 10, target_followups: 5 });

  const fetchData = useCallback(async () => {
    try {
      const [cl, inf, g] = await Promise.all([
        axios.get(`${API}/inhouse/call-logs`), axios.get(`${API}/influencers`), axios.get(`${API}/inhouse/daily-goals`)
      ]);
      setCallLogs(cl.data.call_logs); setInfluencers(inf.data.influencers); setGoals(g.data.goals);
    } catch (err) { console.error(err); }
    setLoading(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const handleAddCall = async () => {
    if (!callForm.contact_name) return toast.error("Enter contact name");
    try { await axios.post(`${API}/inhouse/call-logs`, callForm); toast.success("Call logged!"); setShowAddCall(false); setCallForm({ call_type: "general", contact_name: "", contact_phone: "", notes: "", status: "completed", follow_up_date: "" }); fetchData(); }
    catch { toast.error("Failed"); }
  };

  const handleAddInfluencer = async () => {
    if (!influencerForm.name) return toast.error("Enter name");
    try { await axios.post(`${API}/influencers`, influencerForm); toast.success("Added!"); setShowAddInfluencer(false); setInfluencerForm({ name: "", platform: "instagram", followers: 0, contact_phone: "", contact_email: "", niche: "", status: "new" }); fetchData(); }
    catch { toast.error("Failed"); }
  };

  const handleSetGoal = async () => {
    try { await axios.post(`${API}/inhouse/daily-goals`, goalForm); toast.success("Goals set!"); setShowSetGoal(false); fetchData(); }
    catch { toast.error("Failed"); }
  };

  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const today = new Date().toISOString().slice(0, 10);
  const todayCalls = callLogs.filter(c => c.created_at?.slice(0, 10) === today);
  const todayFollowups = callLogs.filter(c => c.created_at?.slice(0, 10) === today && c.call_type === "follow_up");
  const todayGoal = goals.find(g => g.date === today);
  const callsByType = {};
  todayCalls.forEach(c => { callsByType[c.call_type] = (callsByType[c.call_type] || 0) + 1; });

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="inhouse-telecaller-dashboard">
      <div className="max-w-lg mx-auto sm:max-w-5xl">
        <div className="bg-[#3B5249] text-white px-4 sm:px-6 py-5 sm:rounded-b-3xl">
          <div className="flex items-center justify-between">
            <div><p className="text-[10px] uppercase tracking-[0.2em] text-white/70">In-House Telecaller</p><h2 className="font-heading text-lg font-medium">{user.name}</h2></div>
            <Button variant="ghost" size="icon" onClick={logout} className="text-white hover:bg-white/20 rounded-full" data-testid="logout-btn"><LogOut className="w-4 h-4"/></Button>
          </div>
        </div>

        <div className="px-4 sm:px-6 py-4">
          <RoleGuidelines role="inhouse_telecaller" />
          {/* Daily Goals & Progress */}
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 mb-4">
            <div className="flex justify-between items-center mb-3">
              <h3 className="font-heading text-base font-medium flex items-center gap-1"><Target className="w-4 h-4 text-[#3B5249]"/>Today's Goals</h3>
              <Button size="sm" variant="outline" className="rounded-full text-xs" onClick={() => setShowSetGoal(true)} data-testid="set-goal-btn"><Target className="w-3 h-3 mr-1"/>Set Goals</Button>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div className="bg-[#F9F8F6] rounded-lg p-3 text-center"><p className="text-[10px] text-[#59615D] uppercase">Calls Done</p><p className="font-heading text-xl font-bold text-[#3B5249]">{todayCalls.length}<span className="text-sm text-[#59615D] font-normal">/{todayGoal?.target_calls || "-"}</span></p></div>
              <div className="bg-[#F9F8F6] rounded-lg p-3 text-center"><p className="text-[10px] text-[#59615D] uppercase">Follow-ups</p><p className="font-heading text-xl font-bold text-[#A66E4E]">{todayFollowups.length}<span className="text-sm text-[#59615D] font-normal">/{todayGoal?.target_followups || "-"}</span></p></div>
              <div className="bg-[#F9F8F6] rounded-lg p-3 text-center"><p className="text-[10px] text-[#59615D] uppercase">Total Logs</p><p className="font-heading text-xl font-bold">{callLogs.length}</p></div>
              <div className="bg-[#F9F8F6] rounded-lg p-3 text-center"><p className="text-[10px] text-[#59615D] uppercase">Influencers</p><p className="font-heading text-xl font-bold text-[#6B8E6B]">{influencers.length}</p></div>
            </div>
            {/* Call type breakdown for today */}
            {Object.keys(callsByType).length > 0 && <div className="flex flex-wrap gap-1.5 mt-3">
              {Object.entries(callsByType).map(([type, count]) => (
                <Badge key={type} variant="outline" className="text-[9px] capitalize">{type.replace(/_/g, " ")}: {count}</Badge>
              ))}
            </div>}
          </div>

          {/* Actions */}
          <div className="grid grid-cols-2 gap-3 mb-4">
            <Button className="h-12 rounded-xl bg-[#3B5249] hover:bg-[#4F6B60] text-white text-xs" onClick={() => setShowAddCall(true)} data-testid="log-call-btn"><Phone className="w-4 h-4 mr-1"/>Log Call</Button>
            <Button className="h-12 rounded-xl bg-[#A66E4E] hover:bg-[#B88262] text-white text-xs" onClick={() => setShowAddInfluencer(true)} data-testid="add-contact-btn"><UserPlus className="w-4 h-4 mr-1"/>Add Contact</Button>
          </div>

          <Tabs defaultValue="today" className="space-y-4">
            <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1 h-auto">
              <TabsTrigger value="today" className="rounded-full text-[11px] data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-3">Today ({todayCalls.length})</TabsTrigger>
              <TabsTrigger value="all" className="rounded-full text-[11px] data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-3">All Logs ({callLogs.length})</TabsTrigger>
              <TabsTrigger value="influencers" className="rounded-full text-[11px] data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-3">Contacts ({influencers.length})</TabsTrigger>
            </TabsList>

            <TabsContent value="today"><div className="space-y-2">
              {todayCalls.length === 0 ? <div className="text-center py-6"><p className="text-[#59615D] text-sm mb-2">No calls logged today. Start by logging a call!</p><p className="text-xs text-[#A66E4E] italic">"Every call is an opportunity. The more you connect, the more you grow!"</p></div> :
              todayCalls.map(c => (
                <div key={c.id} className="bg-white rounded-xl border border-[#E5E3DB] p-3">
                  <div className="flex justify-between items-start">
                    <div><p className="font-medium text-sm">{c.contact_name}</p><p className="text-xs text-[#59615D]">{c.contact_phone}</p></div>
                    <Badge variant="outline" className="text-[9px] capitalize">{c.call_type?.replace(/_/g, " ")}</Badge>
                  </div>
                  {c.notes && <p className="text-xs text-[#59615D] mt-1">{c.notes}</p>}
                  {c.follow_up_date && <p className="text-[10px] text-[#A66E4E] mt-1">Follow-up: {c.follow_up_date}</p>}
                </div>
              ))}
            </div></TabsContent>

            <TabsContent value="all"><div className="space-y-2 max-h-96 overflow-y-auto pb-20">
              {callLogs.map(c => (
                <div key={c.id} className="bg-white rounded-xl border border-[#E5E3DB] p-3">
                  <div className="flex justify-between items-start">
                    <div><p className="font-medium text-sm">{c.contact_name} <span className="text-xs text-[#59615D]">{c.contact_phone}</span></p></div>
                    <div className="flex gap-1"><Badge variant="outline" className="text-[9px] capitalize">{c.call_type?.replace(/_/g, " ")}</Badge><Badge className="text-[9px] bg-gray-100 text-gray-700">{c.created_at?.slice(0, 10)}</Badge></div>
                  </div>
                  {c.notes && <p className="text-xs text-[#59615D] mt-1 truncate">{c.notes}</p>}
                </div>
              ))}
            </div></TabsContent>

            <TabsContent value="influencers"><div className="space-y-2 pb-20">
              {influencers.map(i => (
                <div key={i.id} className="bg-white rounded-xl border border-[#E5E3DB] p-3">
                  <div className="flex justify-between"><div><p className="font-medium text-sm">{i.name}</p><p className="text-xs text-[#59615D]">{i.platform} | {i.niche} | {i.followers} followers</p></div><Badge className={`text-[9px] ${i.status === "active" ? "bg-green-100 text-green-800" : "bg-gray-100 text-gray-700"}`}>{i.status}</Badge></div>
                </div>
              ))}
            </div></TabsContent>
          </Tabs>
        </div>
      </div>

      {/* Log Call Dialog */}
      <Dialog open={showAddCall} onOpenChange={setShowAddCall}><DialogContent className="rounded-2xl" data-testid="log-call-dialog"><DialogHeader><DialogTitle className="font-heading">Log a Call</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div><Label className="text-xs font-medium">Call Type</Label><Select value={callForm.call_type} onValueChange={v => setCallForm(f => ({ ...f, call_type: v }))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent>{CALL_TYPES.map(t => <SelectItem key={t.value} value={t.value}>{t.label}</SelectItem>)}</SelectContent></Select></div>
          <div><Label className="text-xs font-medium">Contact Name</Label><Input value={callForm.contact_name} onChange={e => setCallForm(f => ({ ...f, contact_name: e.target.value }))} placeholder="Who did you call?" className="rounded-xl" data-testid="call-contact-input"/></div>
          <div><Label className="text-xs font-medium">Phone Number</Label><Input value={callForm.contact_phone} onChange={e => setCallForm(f => ({ ...f, contact_phone: e.target.value }))} placeholder="Phone number" className="rounded-xl"/></div>
          <div><Label className="text-xs font-medium">Notes</Label><Textarea value={callForm.notes} onChange={e => setCallForm(f => ({ ...f, notes: e.target.value }))} placeholder="Call summary..." className="rounded-xl"/></div>
          <div><Label className="text-xs font-medium">Call Status</Label><Select value={callForm.status} onValueChange={v => setCallForm(f => ({ ...f, status: v }))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="completed">Completed</SelectItem><SelectItem value="interested">Interested</SelectItem><SelectItem value="not_interested">Not Interested</SelectItem><SelectItem value="callback">Callback Required</SelectItem><SelectItem value="no_answer">No Answer</SelectItem></SelectContent></Select></div>
          {callForm.status === "not_interested" && <div className="bg-yellow-50 rounded-xl p-3 text-xs text-yellow-800 border border-yellow-200"><b>Motivation:</b> Not interested today doesn't mean no forever! Try a different angle next time — share a success story, offer a sample, or call back after 7 days with a new offer. Persistence converts!</div>}
          <div><Label className="text-xs font-medium">Follow-up Date (optional)</Label><Input type="date" value={callForm.follow_up_date} onChange={e => setCallForm(f => ({ ...f, follow_up_date: e.target.value }))} className="rounded-xl"/></div>
          <Button onClick={handleAddCall} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-call-btn">Log Call</Button>
        </div>
      </DialogContent></Dialog>

      {/* Add Contact Dialog */}
      <Dialog open={showAddInfluencer} onOpenChange={setShowAddInfluencer}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Add Contact</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div><Label className="text-xs font-medium">Name</Label><Input value={influencerForm.name} onChange={e => setInfluencerForm(f => ({ ...f, name: e.target.value }))} placeholder="Contact name" className="rounded-xl"/></div>
          <div><Label className="text-xs font-medium">Platform</Label><Select value={influencerForm.platform} onValueChange={v => setInfluencerForm(f => ({ ...f, platform: v }))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="instagram">Instagram</SelectItem><SelectItem value="youtube">YouTube</SelectItem><SelectItem value="facebook">Facebook</SelectItem><SelectItem value="other">Other</SelectItem></SelectContent></Select></div>
          <div><Label className="text-xs font-medium">Followers</Label><Input type="number" value={influencerForm.followers} onChange={e => setInfluencerForm(f => ({ ...f, followers: Number(e.target.value) }))} className="rounded-xl"/></div>
          <div><Label className="text-xs font-medium">Phone</Label><Input value={influencerForm.contact_phone} onChange={e => setInfluencerForm(f => ({ ...f, contact_phone: e.target.value }))} className="rounded-xl"/></div>
          <div><Label className="text-xs font-medium">Niche</Label><Input value={influencerForm.niche} onChange={e => setInfluencerForm(f => ({ ...f, niche: e.target.value }))} placeholder="Beauty, Lifestyle..." className="rounded-xl"/></div>
          <Button onClick={handleAddInfluencer} className="w-full rounded-full bg-[#A66E4E] text-white">Add Contact</Button>
        </div>
      </DialogContent></Dialog>

      {/* Set Goals Dialog */}
      <Dialog open={showSetGoal} onOpenChange={setShowSetGoal}><DialogContent className="rounded-2xl" data-testid="set-goal-dialog"><DialogHeader><DialogTitle className="font-heading">Set Today's Goals</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div><Label className="text-xs font-medium">Target Calls Today</Label><Input type="number" value={goalForm.target_calls} onChange={e => setGoalForm(f => ({ ...f, target_calls: Number(e.target.value) }))} className="rounded-xl"/></div>
          <div><Label className="text-xs font-medium">Target Follow-ups Today</Label><Input type="number" value={goalForm.target_followups} onChange={e => setGoalForm(f => ({ ...f, target_followups: Number(e.target.value) }))} className="rounded-xl"/></div>
          <Button onClick={handleSetGoal} className="w-full rounded-full bg-[#3B5249] text-white">Set Goals</Button>
        </div>
      </DialogContent></Dialog>
    </div>
  );
}
