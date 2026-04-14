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
import { LogOut, Users, Calendar, AlertTriangle, CreditCard, Plus, Loader2, Check, X, FileText } from "lucide-react";

const API = "/api";

export default function HRManagerDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [leaves, setLeaves] = useState([]);
  const [complaints, setComplaints] = useState([]);
  const [payroll, setPayroll] = useState([]);
  const [hrTeam, setHrTeam] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showResolve, setShowResolve] = useState(false);
  const [selectedComplaint, setSelectedComplaint] = useState(null);
  const [resolution, setResolution] = useState("");

  const fetchData = useCallback(async () => {
    try {
      const [l, c, p, h] = await Promise.all([
        axios.get(`${API}/leaves`), axios.get(`${API}/complaints`), axios.get(`${API}/payroll`), axios.get(`${API}/hr-team`)
      ]);
      setLeaves(l.data.leaves); setComplaints(c.data.complaints); setPayroll(p.data.payroll); setHrTeam(h.data.hr_team);
    } catch (err) { console.error(err); }
    setLoading(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const approveLeave = async (id, status) => { try { await axios.put(`${API}/leaves/${id}/approve`, {status}); toast.success("Updated"); fetchData(); } catch { toast.error("Failed"); } };
  const handleResolve = async () => {
    if (!selectedComplaint) return;
    try { await axios.put(`${API}/complaints/${selectedComplaint.id}`, { status: "resolved", resolution }); toast.success("Resolved"); setShowResolve(false); setResolution(""); fetchData(); } catch { toast.error("Failed"); }
  };
  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const pendingLeaves = leaves.filter(l => l.status === "pending");
  const openComplaints = complaints.filter(c => c.status === "open");

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="hr-manager-dashboard">
      <div className="sticky top-0 z-40 backdrop-blur-xl bg-[#F9F8F6]/80 border-b border-[#E5E3DB]">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div><h1 className="font-heading text-2xl font-medium text-[#2C3531]">Celesta <span className="text-[#3B5249] font-semibold">Glow</span></h1><p className="text-xs text-[#59615D] uppercase tracking-[0.15em]">HR Manager - {user.name}</p></div>
          <Button variant="outline" onClick={logout} className="rounded-full border-[#E5E3DB]" data-testid="logout-btn"><LogOut className="w-4 h-4 mr-2"/>Logout</Button>
        </div>
      </div>
      <div className="max-w-7xl mx-auto px-6 py-6">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          {[{l:"Pending Leaves",v:pendingLeaves.length,i:Calendar,c:"#D4A373"},{l:"Open Complaints",v:openComplaints.length,i:AlertTriangle,c:"#B75D69"},{l:"HR Team",v:hrTeam.length,i:Users,c:"#3B5249"},{l:"Payroll Records",v:payroll.length,i:CreditCard,c:"#6B8E6B"}].map((s,i)=>(
            <div key={i} className="bg-white rounded-2xl border border-[#E5E3DB] p-5 hover:shadow-md transition-all"><s.i className="w-5 h-5 mb-3" style={{color:s.c}}/><p className="font-heading text-2xl font-semibold">{s.v}</p><p className="text-xs text-[#59615D] uppercase mt-1">{s.l}</p></div>
          ))}
        </div>
        <Tabs defaultValue="leaves" className="space-y-6">
          <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1 h-auto">
            {[{v:"leaves",l:"Leaves"},{v:"complaints",l:"Complaints"},{v:"team",l:"HR Team"},{v:"payroll",l:"Payroll"}].map(t=>(
              <TabsTrigger key={t.v} value={t.v} className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-4" data-testid={`tab-${t.v}`}>{t.l}</TabsTrigger>
            ))}
          </TabsList>
          <TabsContent value="leaves" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">Leave Requests ({pendingLeaves.length} pending)</h3>
            <div className="space-y-3">{leaves.map(l=>(<div key={l.id} className="border border-[#E5E3DB] rounded-xl p-4 flex justify-between items-center" data-testid={`leave-${l.id}`}><div><p className="font-medium">{l.user_name} <Badge variant="outline" className="text-[10px]">{l.user_role}</Badge></p><p className="text-xs text-[#59615D]">{l.type} | {l.start_date} to {l.end_date}</p><p className="text-xs text-[#59615D] mt-1">{l.reason}</p></div><div className="flex gap-2 items-center"><Badge className={`text-[10px] ${l.status==="approved"?"bg-green-100 text-green-800":l.status==="rejected"?"bg-red-100 text-red-800":"bg-yellow-100 text-yellow-800"}`}>{l.status}</Badge>{l.status==="pending"&&<><Button size="sm" className="rounded-full text-xs bg-[#6B8E6B] text-white" onClick={()=>approveLeave(l.id,"approved")} data-testid={`approve-leave-${l.id}`}><Check className="w-3 h-3"/></Button><Button size="sm" variant="outline" className="rounded-full text-xs" onClick={()=>approveLeave(l.id,"rejected")}><X className="w-3 h-3"/></Button></>}</div></div>))}</div>
          </div></TabsContent>
          <TabsContent value="complaints" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">Complaints ({openComplaints.length} open)</h3>
            <div className="space-y-3">{complaints.map(c=>(<div key={c.id} className="border border-[#E5E3DB] rounded-xl p-4" data-testid={`complaint-${c.id}`}><div className="flex justify-between mb-2"><p className="font-medium">{c.subject}</p><Badge className={`text-[10px] ${c.status==="resolved"?"bg-green-100 text-green-800":"bg-red-100 text-red-800"}`}>{c.status}</Badge></div><p className="text-xs text-[#59615D]">By: {c.user_name} ({c.user_role}) | {c.category}</p><p className="text-sm mt-2">{c.description}</p>{c.resolution&&<div className="mt-2 bg-[#F9F8F6] rounded-lg p-2"><p className="text-xs font-medium">Resolution:</p><p className="text-xs text-[#59615D]">{c.resolution}</p></div>}{c.status==="open"&&<Button size="sm" className="mt-2 rounded-full text-xs bg-[#3B5249] text-white" onClick={()=>{setSelectedComplaint(c);setShowResolve(true);}} data-testid={`resolve-${c.id}`}>Resolve</Button>}</div>))}</div>
          </div></TabsContent>
          <TabsContent value="team" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">HR Team</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">{hrTeam.map(h=>(<div key={h.id} className="border border-[#E5E3DB] rounded-xl p-4"><p className="font-heading font-medium">{h.name}</p><Badge variant="outline" className="text-[10px] mt-1">{h.role_title}</Badge><p className="text-xs text-[#59615D] mt-1">{h.department}</p><p className="text-xs text-[#59615D]">{h.email} | {h.phone}</p><p className="text-xs font-medium mt-1">Salary: Rs.{h.salary}</p></div>))}</div>
          </div></TabsContent>
          <TabsContent value="payroll" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] overflow-x-auto"><div className="p-5 border-b border-[#E5E3DB]"><h3 className="font-heading text-lg font-medium">Payroll</h3></div>
            {payroll.length===0?<div className="p-10 text-center text-[#59615D]">No records</div>:
            <table className="w-full"><thead><tr className="border-b bg-[#F9F8F6]">{["Employee","Role","Period","Basic","Bonus","Deduct","Net","Status"].map(h=><th key={h} className="text-left p-3 text-xs uppercase text-[#59615D]">{h}</th>)}</tr></thead>
            <tbody className="divide-y divide-[#E5E3DB]">{payroll.map(p=>(<tr key={p.id}><td className="p-3 text-sm">{p.user_name}</td><td className="p-3"><Badge variant="outline" className="text-[10px]">{p.user_role}</Badge></td><td className="p-3 text-sm">{p.month}/{p.year}</td><td className="p-3 text-sm">Rs.{p.basic_salary}</td><td className="p-3 text-sm text-[#6B8E6B]">+{p.bonus}</td><td className="p-3 text-sm text-[#B75D69]">-{p.deductions}</td><td className="p-3 font-semibold">Rs.{p.net_salary}</td><td className="p-3"><Badge className={`text-[10px] ${p.status==="processed"?"bg-green-100 text-green-800":"bg-yellow-100 text-yellow-800"}`}>{p.status}</Badge></td></tr>))}</tbody></table>}
          </div></TabsContent>
        </Tabs>
      </div>
      <Dialog open={showResolve} onOpenChange={setShowResolve}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Resolve Complaint</DialogTitle></DialogHeader>
        <div className="space-y-3">{selectedComplaint&&<div className="bg-[#F9F8F6] rounded-xl p-3"><p className="font-medium">{selectedComplaint.subject}</p><p className="text-xs text-[#59615D]">{selectedComplaint.description}</p></div>}<div><Label className="text-xs">Resolution</Label><Textarea value={resolution} onChange={e=>setResolution(e.target.value)} placeholder="How was this resolved..." className="rounded-xl" data-testid="resolution-input"/></div><Button onClick={handleResolve} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-resolution-btn">Resolve</Button></div>
      </DialogContent></Dialog>
    </div>
  );
}
