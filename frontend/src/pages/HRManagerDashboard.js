import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { LogOut, Loader2, Users, IndianRupee, Check, X, Calendar, Phone, Target } from "lucide-react";

const API = "/api";

export default function HRManagerDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [employees, setEmployees] = useState([]);
  const [payroll, setPayroll] = useState([]);
  const [leaves, setLeaves] = useState([]);
  const [complaints, setComplaints] = useState([]);
  const [callLogs, setCallLogs] = useState([]);
  const [dailyGoals, setDailyGoals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [payrollMonth, setPayrollMonth] = useState("");
  const [payrollYear, setPayrollYear] = useState(new Date().getFullYear().toString());

  const fetchData = useCallback(async () => {
    try {
      const [emp, pr, lv, cp, cl, dg] = await Promise.all([
        axios.get(`${API}/hr/employees`), axios.get(`${API}/payroll`),
        axios.get(`${API}/leaves`), axios.get(`${API}/complaints`),
        axios.get(`${API}/inhouse/call-logs`), axios.get(`${API}/inhouse/daily-goals`)
      ]);
      setEmployees(emp.data.employees); setPayroll(pr.data.payroll);
      setLeaves(lv.data.leaves); setComplaints(cp.data.complaints);
      setCallLogs(cl.data.call_logs); setDailyGoals(dg.data.goals);
    } catch (err) { console.error(err); }
    setLoading(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const approveLeave = async (id, status) => { try { await axios.put(`${API}/leaves/${id}/approve`, { status }); toast.success("Updated"); fetchData(); } catch { toast.error("Failed"); } };
  const resolveComplaint = async (id) => { try { await axios.put(`${API}/complaints/${id}/resolve`, {}); toast.success("Resolved"); fetchData(); } catch { toast.error("Failed"); } };
  const processPayroll = async (id) => { try { await axios.put(`${API}/payroll/${id}/process`, {}); toast.success("Processed"); fetchData(); } catch { toast.error("Failed"); } };

  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const filteredPayroll = payroll.filter(p => {
    if (payrollMonth && p.month !== payrollMonth) return false;
    if (payrollYear && p.year !== payrollYear) return false;
    return true;
  });

  const today = new Date().toISOString().slice(0, 10);
  const todayCallLogs = callLogs.filter(c => c.created_at?.slice(0, 10) === today);

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="hr-manager-dashboard">
      <div className="sticky top-0 z-40 backdrop-blur-xl bg-[#F9F8F6]/80 border-b border-[#E5E3DB]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div><h1 className="font-heading text-xl sm:text-2xl font-medium text-[#2C3531]">Celesta <span className="text-[#3B5249] font-semibold">Glow</span></h1><p className="text-xs text-[#59615D] uppercase tracking-[0.15em]">HR Manager - {user.name}</p></div>
          <Button variant="outline" onClick={logout} className="rounded-full border-[#E5E3DB] text-sm" data-testid="logout-btn"><LogOut className="w-4 h-4 mr-1"/>Logout</Button>
        </div>
      </div>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6">
        <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-6">
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4"><Users className="w-4 h-4 text-[#3B5249] mb-1"/><p className="font-heading text-xl font-semibold">{employees.length}</p><p className="text-[10px] text-[#59615D] uppercase">Employees</p></div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4"><IndianRupee className="w-4 h-4 text-[#A66E4E] mb-1"/><p className="font-heading text-xl font-semibold">{payroll.filter(p => p.status === "pending").length}</p><p className="text-[10px] text-[#59615D] uppercase">Pending Payroll</p></div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4"><Calendar className="w-4 h-4 text-[#D4A373] mb-1"/><p className="font-heading text-xl font-semibold">{leaves.filter(l => l.status === "pending").length}</p><p className="text-[10px] text-[#59615D] uppercase">Leave Requests</p></div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4"><X className="w-4 h-4 text-[#B75D69] mb-1"/><p className="font-heading text-xl font-semibold">{complaints.filter(c => c.status !== "resolved").length}</p><p className="text-[10px] text-[#59615D] uppercase">Complaints</p></div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4"><Phone className="w-4 h-4 text-[#6B8E6B] mb-1"/><p className="font-heading text-xl font-semibold">{todayCallLogs.length}</p><p className="text-[10px] text-[#59615D] uppercase">Calls Today</p></div>
        </div>

        <Tabs defaultValue="employees" className="space-y-4">
          <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1 h-auto flex-wrap gap-0.5">
            {[{v:"employees",l:"Employees"},{v:"payroll",l:"Payroll"},{v:"leaves",l:"Leaves"},{v:"complaints",l:"Complaints"},{v:"monitoring",l:"Activity Monitor"}].map(t => (
              <TabsTrigger key={t.v} value={t.v} className="rounded-full text-[11px] data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-3" data-testid={`hr-tab-${t.v}`}>{t.l}</TabsTrigger>
            ))}
          </TabsList>

          {/* EMPLOYEES */}
          <TabsContent value="employees"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
            <h3 className="font-heading text-lg font-medium mb-4">Employee Directory ({employees.length})</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {employees.map(e => (
                <div key={e.id} className="border border-[#E5E3DB] rounded-xl p-3" data-testid={`emp-${e.id}`}>
                  <div className="flex justify-between items-start">
                    <div><p className="font-heading font-medium text-sm">{e.name}</p><p className="text-xs text-[#59615D]">{e.email}</p></div>
                    <Badge variant="outline" className="text-[9px] capitalize">{e.role?.replace(/_/g, " ")}</Badge>
                  </div>
                  {e.language && <Badge className="bg-[#F9F8F6] text-[#2C3531] text-[9px] mt-1">{e.language}</Badge>}
                  {e.district && <p className="text-[10px] text-[#A66E4E] mt-0.5">{e.area ? `${e.area}, ` : ""}{e.district}</p>}
                  {e.latest_payroll ? (
                    <div className="bg-[#F9F8F6] rounded-lg p-2 mt-2 text-xs">
                      <p>Last Salary: <b>Rs.{e.latest_payroll.net_salary}</b> ({e.latest_payroll.month}/{e.latest_payroll.year})</p>
                      <Badge className={`text-[8px] ${e.latest_payroll.status === "processed" ? "bg-green-100 text-green-800" : "bg-yellow-100 text-yellow-800"}`}>{e.latest_payroll.status}</Badge>
                    </div>
                  ) : <p className="text-[10px] text-[#59615D] mt-2">No payroll record</p>}
                </div>
              ))}
            </div>
          </div></TabsContent>

          {/* PAYROLL with monthly filter */}
          <TabsContent value="payroll"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 mb-4">
              <h3 className="font-heading text-lg font-medium">Payroll ({filteredPayroll.length} records)</h3>
              <div className="flex gap-2">
                <Select value={payrollMonth} onValueChange={setPayrollMonth}><SelectTrigger className="w-28 rounded-xl text-xs h-8"><SelectValue placeholder="Month"/></SelectTrigger><SelectContent>{["","1","2","3","4","5","6","7","8","9","10","11","12"].map(m => <SelectItem key={m} value={m}>{m ? `Month ${m}` : "All"}</SelectItem>)}</SelectContent></Select>
                <Select value={payrollYear} onValueChange={setPayrollYear}><SelectTrigger className="w-24 rounded-xl text-xs h-8"><SelectValue placeholder="Year"/></SelectTrigger><SelectContent>{["","2025","2026","2027"].map(y => <SelectItem key={y} value={y}>{y || "All"}</SelectItem>)}</SelectContent></Select>
              </div>
            </div>
            {filteredPayroll.length === 0 ? <p className="text-center py-6 text-[#59615D] text-sm">No payroll records for this period</p> :
            <><div className="bg-[#F9F8F6] rounded-xl p-3 mb-3 text-center"><p className="text-xs text-[#59615D]">Total Salary (filtered)</p><p className="font-heading text-xl font-bold text-[#3B5249]">Rs.{filteredPayroll.reduce((s,p)=>s+p.net_salary,0)}</p></div>
            <div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="border-b bg-[#F9F8F6]">{["Employee","Role","Period","Days","Basic","Bonus","Ded.","Comm.","Net Salary","Status","Action"].map(h => <th key={h} className="text-left p-2 text-[10px] uppercase text-[#59615D] whitespace-nowrap">{h}</th>)}</tr></thead>
            <tbody className="divide-y divide-[#E5E3DB]">{filteredPayroll.map(p => (<tr key={p.id}><td className="p-2 text-sm">{p.user_name}</td><td className="p-2"><Badge variant="outline" className="text-[9px] capitalize">{p.user_role?.replace(/_/g," ")}</Badge></td><td className="p-2 text-xs">{p.month}/{p.year}</td><td className="p-2 text-xs">{p.working_days||"-"}/{p.total_working_days||30}</td><td className="p-2">Rs.{p.basic_salary}</td><td className="p-2 text-[#6B8E6B]">+Rs.{p.bonus}</td><td className="p-2 text-[#B75D69]">-Rs.{p.deductions}</td><td className="p-2">Rs.{p.commission}</td><td className="p-2 font-semibold text-[#3B5249]">Rs.{p.net_salary}</td><td className="p-2"><Badge className={`text-[9px] ${p.status === "processed" ? "bg-green-100 text-green-800" : "bg-yellow-100 text-yellow-800"}`}>{p.status}</Badge></td><td className="p-2">{p.status === "pending" && <Button size="sm" className="rounded-full text-xs bg-[#6B8E6B] text-white h-6" onClick={() => processPayroll(p.id)}>Process</Button>}</td></tr>))}</tbody></table></div></>}
          </div></TabsContent>

          {/* LEAVES */}
          <TabsContent value="leaves"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
            <h3 className="font-heading text-lg font-medium mb-4">Leave Requests</h3>
            {leaves.length === 0 ? <p className="text-center py-6 text-[#59615D] text-sm">No leave requests</p> :
            <div className="space-y-2">{leaves.map(l => (
              <div key={l.id} className="border border-[#E5E3DB] rounded-xl p-3 flex flex-col sm:flex-row justify-between gap-2">
                <div><p className="font-medium text-sm">{l.user_name} <Badge variant="outline" className="text-[9px] capitalize">{l.leave_type}</Badge></p><p className="text-xs text-[#59615D]">{l.from_date} to {l.to_date} | {l.reason}</p></div>
                <div className="flex gap-2 items-center"><Badge className={`text-[9px] ${l.status === "approved" ? "bg-green-100 text-green-800" : l.status === "rejected" ? "bg-red-100 text-red-800" : "bg-yellow-100 text-yellow-800"}`}>{l.status}</Badge>
                  {l.status === "pending" && <><Button size="sm" className="rounded-full text-xs bg-[#6B8E6B] text-white h-7" onClick={() => approveLeave(l.id, "approved")}><Check className="w-3 h-3"/></Button><Button size="sm" variant="outline" className="rounded-full text-xs h-7" onClick={() => approveLeave(l.id, "rejected")}><X className="w-3 h-3"/></Button></>}
                </div>
              </div>
            ))}</div>}
          </div></TabsContent>

          {/* COMPLAINTS */}
          <TabsContent value="complaints"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
            <h3 className="font-heading text-lg font-medium mb-4">Complaints</h3>
            {complaints.length === 0 ? <p className="text-center py-6 text-[#59615D] text-sm">No complaints</p> :
            <div className="space-y-2">{complaints.map(c => (
              <div key={c.id} className="border border-[#E5E3DB] rounded-xl p-3 flex flex-col sm:flex-row justify-between gap-2">
                <div><p className="font-medium text-sm">{c.title}</p><p className="text-xs text-[#59615D]">{c.description} | By: {c.user_name}</p></div>
                <div className="flex gap-2 items-center"><Badge className={`text-[9px] ${c.status === "resolved" ? "bg-green-100 text-green-800" : "bg-red-100 text-red-800"}`}>{c.status}</Badge>
                  {c.status !== "resolved" && <Button size="sm" className="rounded-full text-xs bg-[#6B8E6B] text-white h-7" onClick={() => resolveComplaint(c.id)}>Resolve</Button>}
                </div>
              </div>
            ))}</div>}
          </div></TabsContent>

          {/* ACTIVITY MONITOR — In-house telecaller monitoring */}
          <TabsContent value="monitoring"><div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
            <h3 className="font-heading text-lg font-medium mb-4">In-House Telecaller Activity (Today)</h3>
            <div className="space-y-4">
              {/* Group by user */}
              {(() => {
                const byUser = {};
                todayCallLogs.forEach(c => {
                  if (!byUser[c.user_id]) byUser[c.user_id] = { name: c.user_name, calls: [], goal: null };
                  byUser[c.user_id].calls.push(c);
                });
                dailyGoals.filter(g => g.date === today).forEach(g => {
                  if (byUser[g.user_id]) byUser[g.user_id].goal = g;
                });
                const entries = Object.entries(byUser);
                if (entries.length === 0) return <p className="text-center py-6 text-[#59615D] text-sm">No activity today</p>;
                return entries.map(([uid, data]) => (
                  <div key={uid} className="border border-[#E5E3DB] rounded-xl p-4">
                    <div className="flex justify-between items-start mb-2">
                      <p className="font-heading font-medium">{data.name}</p>
                      <div className="flex gap-2 text-xs">
                        <span className="flex items-center gap-1"><Phone className="w-3 h-3"/>{data.calls.length}{data.goal ? `/${data.goal.target_calls}` : ""}</span>
                        <span className="flex items-center gap-1"><Target className="w-3 h-3"/>{data.calls.filter(c => c.call_type === "follow_up").length}{data.goal ? `/${data.goal.target_followups}` : ""}</span>
                      </div>
                    </div>
                    {data.goal && <div className="mb-2"><div className="w-full bg-[#E5E3DB] rounded-full h-1.5"><div className="bg-[#3B5249] h-1.5 rounded-full" style={{ width: `${Math.min(100, (data.calls.length / data.goal.target_calls) * 100)}%` }}/></div></div>}
                    <div className="flex flex-wrap gap-1">
                      {(() => { const types = {}; data.calls.forEach(c => { types[c.call_type] = (types[c.call_type] || 0) + 1; });
                        return Object.entries(types).map(([t, c]) => <Badge key={t} variant="outline" className="text-[9px] capitalize">{t.replace(/_/g, " ")}: {c}</Badge>);
                      })()}
                    </div>
                    <div className="mt-2 space-y-1 max-h-32 overflow-y-auto">{data.calls.slice(0, 5).map(c => (
                      <p key={c.id} className="text-[10px] text-[#59615D]">{c.created_at?.slice(11, 16)} - {c.contact_name} ({c.call_type?.replace(/_/g, " ")})</p>
                    ))}{data.calls.length > 5 && <p className="text-[10px] text-[#A66E4E]">+{data.calls.length - 5} more</p>}</div>
                  </div>
                ));
              })()}
            </div>
          </div></TabsContent>
        </Tabs>
      </div>
    </div>
  );
}
