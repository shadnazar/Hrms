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
import { LogOut, Users, Layers, FileVideo, Package, Plus, Loader2, Send, Eye, Film, ChevronDown, ChevronUp } from "lucide-react";
import RoleGuidelines from "../components/RoleGuidelines";
import AttendanceCheckIn from "../components/AttendanceCheckIn";
import NotificationBell from "../components/NotificationBell";

const API = "/api";
const PRIORITY_COLORS = { P1: "bg-red-100 text-red-800", P2: "bg-yellow-100 text-yellow-800", P3: "bg-green-100 text-green-800" };

export default function SocialMediaDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [pillars, setPillars] = useState([]);
  const [briefs, setBriefs] = useState([]);
  const [influencerStats, setInfluencerStats] = useState({ total: 0, contacted: 0, responded: 0, converted: 0, product_sent: 0 });
  const [influencerEntries, setInfluencerEntries] = useState([]);
  const [contentDevs, setContentDevs] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [instructions, setInstructions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showPillar, setShowPillar] = useState(false);
  const [showScript, setShowScript] = useState(false);
  const [showAssign, setShowAssign] = useState(false);
  const [showAddTask, setShowAddTask] = useState(false);
  const [selectedScript, setSelectedScript] = useState(null);
  const [expandedPillar, setExpandedPillar] = useState(null);
  const [pillarForm, setPillarForm] = useState({ title: "", description: "" });
  const [scriptForm, setScriptForm] = useState({ pillar_id: "", title: "", script_text: "", priority: "P2" });
  const [assignForm, setAssignForm] = useState({ content_developer_id: "" });
  const [taskForm, setTaskForm] = useState({ title: "", description: "", assigned_to: "", priority: "medium" });
  const [calendar, setCalendar] = useState([]);
  const [showCal, setShowCal] = useState(false);
  const [showInf, setShowInf] = useState(false);
  const [calForm, setCalForm] = useState({title:"",platform:"instagram",content_type:"post",scheduled_date:"",notes:""});
  const [infForm, setInfForm] = useState({influencer_name:"",contact:"",platform:"instagram",followers:"",category:"beauty",barter_type:"",status:"pending",notes:""});
  const [assignments, setAssignments] = useState([]);
  const [contentDevs, setContentDevs] = useState([]);
  const [showAsn, setShowAsn] = useState(false);
  const [asnForm, setAsnForm] = useState({title:"",description:"",content_type:"reel",platform:"instagram",script:"",brief:"",reference_links:"",assigned_to:"",assigned_to_name:"",priority:"medium",deadline:""});

  const fetchData = useCallback(async () => {
    try {
      const [pl, br, inf, t, i, cal] = await Promise.all([
        axios.get(`${API}/content/pillars`).catch(() => ({ data: { pillars: [] } })),
        axios.get(`${API}/content-briefs`).catch(() => ({ data: { briefs: [] } })),
        axios.get(`${API}/influencer/outreach`).catch(() => ({ data: { entries: [], stats: {} } })),
        axios.get(`${API}/tasks`).catch(() => ({ data: { tasks: [] } })),
        axios.get(`${API}/instructions`).catch(() => ({ data: { instructions: [] } })),
        axios.get(`${API}/content-calendar`).catch(() => ({ data: { entries: [] } }))
      ]);
      setPillars(pl.data.pillars || []);
      setBriefs(br.data.briefs || []);
      setInfluencerEntries(inf.data.entries || []);
      setInfluencerStats(inf.data.stats || {});
      setTasks(t.data.tasks || []);
      setInstructions(i.data.instructions || []);
      setCalendar(cal.data.entries || []);
      try {
        const [as, cds] = await Promise.all([
          axios.get(`${API}/content-assignments`).catch(()=>({data:{assignments:[]}})),
          axios.get(`${API}/content-developers`).catch(()=>({data:{content_developers:[]}}))
        ]);
        setAssignments(as.data.assignments||[]); setContentDevs(cds.data.content_developers||[]);
      } catch {}
      try {
        const au = await axios.get(`${API}/all-users`);
        const users = au.data.users || [];
        setContentDevs(users.filter(u => u.role === 'content_developer'));
      } catch { /* all-users may fail, fallback to empty */ }
    } catch (err) { console.error(err); }
    setLoading(false);
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const createPillar = async () => {
    if (!pillarForm.title) return toast.error("Title required");
    try { await axios.post(`${API}/content/pillars`, pillarForm); toast.success("Pillar created!"); setShowPillar(false); setPillarForm({ title: "", description: "" }); fetchData(); } catch (e) { toast.error(e.response?.data?.detail || "Failed"); }
  };

  const createScript = async () => {
    if (!scriptForm.pillar_id || !scriptForm.title) return toast.error("Fill required fields");
    try { await axios.post(`${API}/content/scripts`, scriptForm); toast.success("Script created!"); setShowScript(false); setScriptForm({ pillar_id: "", title: "", script_text: "", priority: "P2" }); fetchData(); } catch (e) { toast.error(e.response?.data?.detail || "Failed"); }
  };

  const assignScript = async () => {
    if (!selectedScript) return;
    try { await axios.post(`${API}/content/scripts/${selectedScript.id}/assign`, assignForm); toast.success("Assigned!"); setShowAssign(false); fetchData(); } catch (e) { toast.error(e.response?.data?.detail || "Failed"); }
  };

  const createTask = async () => {
    if (!taskForm.title || !taskForm.assigned_to) return toast.error("Fill title and assignee");
    try { await axios.post(`${API}/tasks`, { ...taskForm, status: "pending" }); toast.success("Task created!"); setShowAddTask(false); setTaskForm({ title: "", description: "", assigned_to: "", priority: "medium" }); fetchData(); } catch (e) { toast.error(e.response?.data?.detail || "Failed"); }
  };

  const updatePostStatus = async (sid, status, link) => {
    try { await axios.put(`${API}/content/scripts/${sid}`, { post_status: status, ...(link ? { post_link: link } : {}) }); toast.success("Updated"); fetchData(); } catch { toast.error("Failed"); }
  };

  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const allScripts = pillars.flatMap(p => (p.scripts || []).map(s => ({ ...s, pillar_title: p.title })));
  const pendingScripts = allScripts.filter(s => s.status === 'draft' || s.status === 'assigned');

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="social-media-dashboard">
      <div className="sticky top-0 z-40 backdrop-blur-xl bg-[#F9F8F6]/80 border-b border-[#E5E3DB]">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div><h1 className="font-heading text-xl sm:text-2xl font-medium text-[#2C3531]">Celesta <span className="text-[#3B5249] font-semibold">Glow</span></h1><p className="text-xs text-[#59615D] uppercase tracking-[0.15em]">Social Media Manager - {user.name}</p></div>
          <div className="flex items-center gap-2"><NotificationBell /><AttendanceCheckIn /><Button variant="outline" onClick={logout} className="rounded-full border-[#E5E3DB] text-sm" data-testid="logout-btn"><LogOut className="w-4 h-4 mr-1" />Logout</Button></div>
        </div>
      </div>
      <div className="max-w-7xl mx-auto px-6 py-6">
        <RoleGuidelines role="social_media_manager" />
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-8">
          {[{ l: "Pillars", v: pillars.length, i: Layers, c: "#3B5249" }, { l: "Scripts", v: allScripts.length, i: FileVideo, c: "#6B8E6B" }, { l: "Pending", v: pendingScripts.length, i: Film, c: "#D4A373" }, { l: "Influencers", v: influencerStats.total || 0, i: Users, c: "#A66E4E" }, { l: "Converted", v: influencerStats.converted || 0, i: Send, c: "#6B8E6B" }].map((s, i) => (
            <div key={i} className="bg-white rounded-2xl border border-[#E5E3DB] p-4"><s.i className="w-5 h-5 mb-2" style={{ color: s.c }} /><p className="font-heading text-2xl font-semibold">{s.v}</p><p className="text-[10px] text-[#59615D] uppercase tracking-wide">{s.l}</p></div>
          ))}
        </div>

        <Tabs defaultValue="pillars" className="space-y-6">
          <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1 h-auto flex-wrap gap-0.5">
            {[{ v: "pillars", l: "Content Pillars" }, { v: "pipeline", l: "Production Pipeline" }, { v: "calendar", l: "Calendar" }, { v: "assignments", l: "CD Assignments" }, { v: "influencer", l: "Influencer Outreach" }, { v: "tasks", l: "Tasks" }].map(t => (
              <TabsTrigger key={t.v} value={t.v} className="rounded-full text-[11px] data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-3" data-testid={`smm-tab-${t.v}`}>{t.l}</TabsTrigger>
            ))}
          </TabsList>

          {/* CONTENT PILLARS */}
          <TabsContent value="pillars"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
            <div className="flex justify-between mb-4">
              <h3 className="font-heading text-lg font-medium">Content Pillars</h3>
              <div className="flex gap-2">
                <Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={() => setShowPillar(true)} data-testid="add-pillar-btn"><Plus className="w-3 h-3 mr-1" />New Pillar</Button>
                <Button size="sm" variant="outline" className="rounded-full text-xs" onClick={() => setShowScript(true)} data-testid="add-script-btn"><Plus className="w-3 h-3 mr-1" />New Script</Button>
              </div>
            </div>
            {pillars.length === 0 ? <p className="text-center py-8 text-[#59615D] text-sm">No pillars yet. Create your first content pillar!</p> :
              <div className="space-y-3">{pillars.map(p => (
                <div key={p.id} className="border border-[#E5E3DB] rounded-xl overflow-hidden">
                  <button onClick={() => setExpandedPillar(expandedPillar === p.id ? null : p.id)} className="w-full px-4 py-3 flex items-center justify-between hover:bg-[#F9F8F6] transition-all">
                    <div className="flex items-center gap-2">
                      <Layers className="w-4 h-4 text-[#3B5249]" />
                      <span className="font-medium text-sm">{p.title}</span>
                      <Badge variant="outline" className="text-[8px]">{(p.scripts || []).length} scripts</Badge>
                    </div>
                    {expandedPillar === p.id ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                  </button>
                  {expandedPillar === p.id && (
                    <div className="px-4 pb-4 border-t border-[#E5E3DB]">
                      {p.description && <p className="text-xs text-[#59615D] mt-2 mb-3">{p.description}</p>}
                      {(p.scripts || []).length === 0 ? <p className="text-xs text-[#59615D] py-2">No scripts yet</p> :
                        <div className="space-y-2">{(p.scripts || []).map(s => {
                          const devName = contentDevs.find(d=>d.id===s.assigned_to)?.name;
                          return (
                          <div key={s.id} className="bg-[#F9F8F6] rounded-lg p-3">
                            <div className="flex justify-between items-start">
                              <div className="flex-1">
                                <div className="flex items-center gap-2 mb-1">
                                  <p className="font-medium text-xs">{s.title}</p>
                                  <Badge className={`text-[8px] ${PRIORITY_COLORS[s.priority] || PRIORITY_COLORS.P2}`}>{s.priority}</Badge>
                                  <Badge variant="outline" className="text-[8px] capitalize">{s.status}</Badge>
                                  {s.post_status === 'posted' && <Badge className="bg-green-100 text-green-800 text-[8px]">POSTED</Badge>}
                                </div>
                                {s.script_text && <p className="text-[10px] text-[#59615D] line-clamp-2">{s.script_text}</p>}
                                {devName && <p className="text-[9px] text-[#A66E4E] mt-1">Assigned: {devName}</p>}
                                <div className="flex flex-wrap gap-1 mt-1">
                                  {s.video_status && s.video_status !== 'pending' && <span className="text-[9px] bg-blue-50 text-blue-700 px-1.5 py-0.5 rounded">Video: {s.video_status}</span>}
                                  {s.edit_status && s.edit_status !== 'pending' && <span className="text-[9px] bg-purple-50 text-purple-700 px-1.5 py-0.5 rounded">Edit: {s.edit_status}</span>}
                                  {s.design_status && s.design_status !== 'pending' && <span className="text-[9px] bg-pink-50 text-pink-700 px-1.5 py-0.5 rounded">Design: {s.design_status}</span>}
                                </div>
                                {s.video_link && <a href={s.video_link} target="_blank" rel="noreferrer" className="text-[9px] text-[#3B5249] underline mt-0.5 inline-block mr-2">Raw Video</a>}
                                {s.edited_link && <a href={s.edited_link} target="_blank" rel="noreferrer" className="text-[9px] text-[#6B8E6B] underline mt-0.5 inline-block mr-2">Edited</a>}
                                {s.design_link && <a href={s.design_link} target="_blank" rel="noreferrer" className="text-[9px] text-[#A66E4E] underline mt-0.5 inline-block mr-2">Design</a>}
                                {s.post_link && <a href={s.post_link} target="_blank" rel="noreferrer" className="text-[9px] text-green-700 underline mt-0.5 inline-block">Live Post</a>}
                              </div>
                              <div className="flex gap-1 ml-2 flex-col">
                                {s.status === 'draft' && <Button size="sm" className="rounded-full text-[10px] bg-[#3B5249] text-white h-6 px-2" onClick={() => { setSelectedScript(s); setAssignForm({ content_developer_id: s.assigned_to||"" }); setShowAssign(true); }}>Assign</Button>}
                              </div>
                            </div>
                          </div>);
                        })}</div>}
                    </div>
                  )}
                </div>
              ))}</div>}
          </div></TabsContent>

          {/* PRODUCTION PIPELINE */}
          <TabsContent value="pipeline"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
            <h3 className="font-heading text-lg font-medium mb-4">Production Pipeline</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {[{ title: "Draft", items: allScripts.filter(s => s.status === 'draft'), color: "#59615D" },
                { title: "In Production", items: allScripts.filter(s => s.status === 'assigned'), color: "#D4A373" },
                { title: "Completed", items: allScripts.filter(s => s.status === 'completed'), color: "#6B8E6B" }].map((col, i) => (
                <div key={i} className="border border-[#E5E3DB] rounded-xl p-3">
                  <div className="flex items-center gap-2 mb-3"><div className="w-2 h-2 rounded-full" style={{ backgroundColor: col.color }} /><p className="text-xs font-medium uppercase">{col.title} ({col.items.length})</p></div>
                  {col.items.length === 0 ? <p className="text-center py-4 text-[#59615D] text-[10px]">Empty</p> :
                    <div className="space-y-2">{col.items.map(s => (
                      <div key={s.id} className="bg-[#F9F8F6] rounded-lg p-2">
                        <div className="flex items-center justify-between mb-1"><p className="text-xs font-medium">{s.title}</p><Badge className={`text-[7px] ${PRIORITY_COLORS[s.priority]}`}>{s.priority}</Badge></div>
                        <p className="text-[9px] text-[#59615D]">{s.pillar_title}</p>
                        {s.video_status !== 'pending' && <p className="text-[9px] mt-0.5">Video: <Badge variant="outline" className="text-[7px] capitalize">{s.video_status}</Badge> Edit: <Badge variant="outline" className="text-[7px] capitalize">{s.edit_status}</Badge></p>}
                      </div>
                    ))}</div>}
                </div>
              ))}
            </div>
          </div></TabsContent>

          {/* CALENDAR */}
          <TabsContent value="calendar"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
            <div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Content Calendar ({calendar.length})</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowCal(true)} data-testid="add-calendar-btn"><Plus className="w-3 h-3 mr-1"/>Schedule Post</Button></div>
            {calendar.length === 0 ? <p className="text-center py-6 text-[#59615D] text-sm">No scheduled posts</p> :
              <div className="space-y-2">{calendar.map(c=>(
                <div key={c.id} className="border border-[#E5E3DB] rounded-xl p-3 flex justify-between items-center" data-testid={`cal-${c.id}`}>
                  <div><p className="font-medium text-sm">{c.title} <Badge variant="outline" className="text-[8px] ml-1 capitalize">{c.platform}</Badge> <Badge variant="outline" className="text-[8px] ml-1">{c.content_type}</Badge></p><p className="text-[10px] text-[#59615D]">📅 {c.scheduled_date} | Notes: {c.notes||'—'}</p></div>
                  <div className="flex gap-1 items-center"><Select value={c.status} onValueChange={async(v)=>{await axios.put(`${API}/content-calendar/${c.id}`,{status:v}); fetchData();}}><SelectTrigger className="h-6 w-20 text-[9px] rounded-full"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="scheduled">Scheduled</SelectItem><SelectItem value="published">Published</SelectItem><SelectItem value="cancelled">Cancelled</SelectItem></SelectContent></Select>
                    <Button size="sm" variant="ghost" className="h-6 w-6 p-0 text-red-400" onClick={async()=>{if(window.confirm("Delete?")){await axios.delete(`${API}/content-calendar/${c.id}`); fetchData();}}}>×</Button></div>
                </div>
              ))}</div>}
          </div></TabsContent>

          {/* CONTENT DEVELOPER ASSIGNMENTS */}
          <TabsContent value="assignments"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
            <div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Content Developer Assignments ({assignments.length})</h3>
              <Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowAsn(true)} data-testid="add-assignment-btn"><Plus className="w-3 h-3 mr-1"/>Assign Content</Button>
            </div>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-2 mb-4">
              {[{l:"Total",v:assignments.length},{l:"Assigned",v:assignments.filter(a=>a.status==='assigned').length},{l:"In Progress",v:assignments.filter(a=>a.status==='in_progress').length},{l:"Submitted",v:assignments.filter(a=>a.status==='submitted').length},{l:"Completed",v:assignments.filter(a=>a.status==='completed').length}].map(s=>(
                <div key={s.l} className="bg-[#F9F8F6] rounded-lg p-2 text-center"><p className="text-[9px] text-[#59615D] uppercase">{s.l}</p><p className="font-heading text-lg font-bold">{s.v}</p></div>
              ))}
            </div>
            {assignments.length===0?<p className="text-center py-6 text-[#59615D] text-sm">No assignments yet. Click "Assign Content".</p>:
              <div className="space-y-2" data-testid="assignment-list">{assignments.map(a=>(
                <div key={a.id} className="border border-[#E5E3DB] rounded-xl p-3" data-testid={`asn-${a.id}`}>
                  <div className="flex justify-between items-start gap-2 flex-wrap">
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 flex-wrap"><p className="font-medium text-sm">{a.title}</p>
                        <Badge variant="outline" className="text-[8px] capitalize">{a.content_type}</Badge>
                        <Badge variant="outline" className="text-[8px] capitalize">{a.platform}</Badge>
                        <Badge className={`text-[8px] ${a.status==='completed'||a.status==='approved'?'bg-green-100 text-green-800':a.status==='submitted'?'bg-blue-100 text-blue-800':a.status==='revision'?'bg-orange-100 text-orange-800':a.status==='in_progress'?'bg-purple-100 text-purple-800':'bg-yellow-100 text-yellow-800'}`}>{a.status}</Badge>
                        {a.priority==='high'&&<Badge className="text-[8px] bg-red-100 text-red-800">HIGH</Badge>}
                      </div>
                      <p className="text-[10px] text-[#59615D]">→ {a.assigned_to_name} {a.deadline&&`| ⏰ ${a.deadline}`} {a.revision_count>0&&`| Rev ${a.revision_count}`}</p>
                      {a.description&&<p className="text-[10px] text-[#59615D] mt-1">{a.description.slice(0,120)}</p>}
                      {a.completion_link&&<p className="text-[10px] text-blue-700 mt-1">📎 <a href={a.completion_link} target="_blank" rel="noreferrer" className="underline">Submission</a></p>}
                      {a.completion_notes&&<p className="text-[10px] text-[#A66E4E] mt-0.5">CD: "{a.completion_notes}"</p>}
                      {a.feedback&&<p className="text-[10px] text-purple-700 mt-0.5">Feedback: "{a.feedback}"</p>}
                    </div>
                    <div className="flex flex-col gap-1 items-end">
                      {a.status==='submitted'&&<>
                        <Button size="sm" className="rounded-full text-[9px] h-6 bg-[#6B8E6B] text-white" onClick={async()=>{try{await axios.put(`${API}/content-assignments/${a.id}`,{status:"completed",feedback:"Approved"}); toast.success("Approved"); fetchData();}catch{toast.error("Failed");}}} data-testid={`approve-${a.id}`}>Approve ✓</Button>
                        <Button size="sm" variant="outline" className="rounded-full text-[9px] h-6 text-orange-600" onClick={async()=>{const fb=window.prompt("Revision notes:");if(fb){try{await axios.put(`${API}/content-assignments/${a.id}`,{status:"revision",feedback:fb}); toast.success("Sent for revision"); fetchData();}catch{toast.error("Failed");}}}}>Revision</Button>
                      </>}
                      <Button size="sm" variant="ghost" className="h-5 w-5 p-0 text-red-400" onClick={async()=>{if(window.confirm("Delete?")){await axios.delete(`${API}/content-assignments/${a.id}`); fetchData();}}}>×</Button>
                    </div>
                  </div>
                </div>
              ))}</div>}
          </div></TabsContent>

          {/* INFLUENCER OUTREACH */}
          <TabsContent value="influencer"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
            <div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Influencer Outreach</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowInf(true)} data-testid="add-influencer-btn"><Plus className="w-3 h-3 mr-1"/>Add Influencer</Button></div>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-4">
              {[{ l: "Total Called", v: influencerStats.total || 0 }, { l: "Responded", v: influencerStats.responded || 0 }, { l: "Converted", v: influencerStats.converted || 0 }, { l: "Product Sent", v: influencerStats.product_sent || 0 }, { l: "Conversion %", v: influencerStats.total ? Math.round((influencerStats.converted || 0) / influencerStats.total * 100) + "%" : "0%" }].map((s, i) => (
                <div key={i} className="bg-[#F9F8F6] rounded-xl p-3 text-center"><p className="text-[10px] text-[#59615D] uppercase">{s.l}</p><p className="font-heading text-lg font-bold">{s.v}</p></div>
              ))}
            </div>
            {influencerEntries.length === 0 ? <p className="text-center py-6 text-[#59615D] text-sm">No outreach data yet</p> :
              <div className="space-y-2">{influencerEntries.slice(0, 20).map(e => (
                <div key={e.id} className="border border-[#E5E3DB] rounded-lg p-3 flex justify-between items-center">
                  <div><p className="font-medium text-xs">{e.influencer_name} <Badge variant="outline" className="text-[8px] capitalize">{e.category}</Badge></p><p className="text-[10px] text-[#59615D]">{e.platform} | {e.followers} followers | {e.contact}</p>{e.barter_type && <p className="text-[9px] text-[#A66E4E]">Barter: {e.barter_type}</p>}</div>
                  <div className="flex gap-1 items-center">
                    <Select value={e.status} onValueChange={async(v)=>{await axios.put(`${API}/influencers/${e.id}`,{status:v}); fetchData();}}><SelectTrigger className="h-6 w-24 text-[8px] rounded-full"><SelectValue/></SelectTrigger><SelectContent>{["pending","contacted","responded","product_sent","converted","rejected"].map(s=><SelectItem key={s} value={s} className="text-xs">{s}</SelectItem>)}</SelectContent></Select>
                    <Button size="sm" variant="ghost" className="h-6 w-6 p-0 text-red-400" onClick={async()=>{if(window.confirm("Delete?")){await axios.delete(`${API}/influencers/${e.id}`); fetchData();}}}>×</Button>
                  </div>
                </div>
              ))}</div>}
          </div></TabsContent>

          {/* TASKS */}
          <TabsContent value="tasks"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
            <div className="flex justify-between mb-4">
              <h3 className="font-heading text-lg font-medium">Tasks & Instructions</h3>
              <Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={() => setShowAddTask(true)} data-testid="sm-add-task-btn"><Plus className="w-3 h-3 mr-1" />Assign Task</Button>
            </div>
            {tasks.length === 0 && instructions.length === 0 ? <p className="text-center py-6 text-[#59615D] text-sm">No tasks</p> :
              <div className="space-y-2">{[...tasks, ...instructions].map((t, i) => (
                <div key={i} className="border border-[#E5E3DB] rounded-lg p-3"><p className="font-medium text-xs">{t.title || t.name}</p><p className="text-[10px] text-[#59615D]">{t.content || t.description}</p>{t.assigned_to && <Badge variant="outline" className="text-[8px] mt-1">To: {t.assigned_to}</Badge>}</div>
              ))}</div>}
          </div></TabsContent>
        </Tabs>
      </div>

      {/* CREATE PILLAR */}
      <Dialog open={showPillar} onOpenChange={setShowPillar}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">New Content Pillar</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div><Label className="text-xs">Pillar Title</Label><Input value={pillarForm.title} onChange={e => setPillarForm(f => ({ ...f, title: e.target.value }))} placeholder="e.g. Product Education, Behind the Scenes" className="rounded-xl" data-testid="pillar-title-input" /></div>
          <div><Label className="text-xs">Description</Label><Textarea value={pillarForm.description} onChange={e => setPillarForm(f => ({ ...f, description: e.target.value }))} placeholder="What content falls under this pillar?" className="rounded-xl" /></div>
          <Button onClick={createPillar} className="w-full rounded-full bg-[#3B5249] text-white">Create Pillar</Button>
        </div>
      </DialogContent></Dialog>

      {/* CREATE SCRIPT */}
      <Dialog open={showScript} onOpenChange={setShowScript}><DialogContent className="rounded-2xl max-h-[85vh] overflow-y-auto"><DialogHeader><DialogTitle className="font-heading">New Script</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div><Label className="text-xs">Content Pillar</Label><Select value={scriptForm.pillar_id} onValueChange={v => setScriptForm(f => ({ ...f, pillar_id: v }))}><SelectTrigger className="rounded-xl"><SelectValue placeholder="Select pillar" /></SelectTrigger><SelectContent>{pillars.map(p => <SelectItem key={p.id} value={p.id}>{p.title}</SelectItem>)}</SelectContent></Select></div>
          <div><Label className="text-xs">Script Title</Label><Input value={scriptForm.title} onChange={e => setScriptForm(f => ({ ...f, title: e.target.value }))} placeholder="e.g. Product Demo - Glow Serum" className="rounded-xl" data-testid="script-title-input" /></div>
          <div><Label className="text-xs">Priority</Label><Select value={scriptForm.priority} onValueChange={v => setScriptForm(f => ({ ...f, priority: v }))}><SelectTrigger className="rounded-xl"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="P1">P1 - Urgent</SelectItem><SelectItem value="P2">P2 - Normal</SelectItem><SelectItem value="P3">P3 - Low</SelectItem></SelectContent></Select></div>
          <div><Label className="text-xs">Script / Brief</Label><Textarea value={scriptForm.script_text} onChange={e => setScriptForm(f => ({ ...f, script_text: e.target.value }))} placeholder="Full script or detailed brief for the production team..." className="rounded-xl min-h-[120px]" data-testid="script-text-input" /></div>
          <Button onClick={createScript} className="w-full rounded-full bg-[#3B5249] text-white">Create Script</Button>
        </div>
      </DialogContent></Dialog>

      {/* ASSIGN SCRIPT */}
      <Dialog open={showAssign} onOpenChange={setShowAssign}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Assign: {selectedScript?.title}</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div><Label className="text-xs font-medium">Content Developer</Label><Select value={assignForm.content_developer_id} onValueChange={v => setAssignForm(f => ({ ...f, content_developer_id: v }))}><SelectTrigger className="rounded-xl"><SelectValue placeholder="Select content developer" /></SelectTrigger><SelectContent>{contentDevs.length === 0 ? <SelectItem value="none" disabled>No content developers found</SelectItem> : contentDevs.map(d => <SelectItem key={d.id} value={d.id}>{d.name} ({d.email})</SelectItem>)}</SelectContent></Select></div>
          <p className="text-[10px] text-[#59615D]">This person will handle videography, editing, and design for this script.</p>
          <Button onClick={assignScript} className="w-full rounded-full bg-[#3B5249] text-white">Assign</Button>
        </div>
      </DialogContent></Dialog>

      {/* CREATE TASK */}
      <Dialog open={showAddTask} onOpenChange={setShowAddTask}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Assign Task</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div><Label className="text-xs">Task Title</Label><Input value={taskForm.title} onChange={e => setTaskForm(f => ({ ...f, title: e.target.value }))} placeholder="e.g. Create thumbnail for product launch" className="rounded-xl" /></div>
          <div><Label className="text-xs">Description</Label><Textarea value={taskForm.description} onChange={e => setTaskForm(f => ({ ...f, description: e.target.value }))} className="rounded-xl" /></div>
          <div><Label className="text-xs">Assign To</Label><Select value={taskForm.assigned_to} onValueChange={v => setTaskForm(f => ({ ...f, assigned_to: v }))}><SelectTrigger className="rounded-xl"><SelectValue placeholder="Select team member" /></SelectTrigger><SelectContent>
            {contentDevs.map(u => <SelectItem key={u.id} value={u.id}>{u.name} (Content Developer)</SelectItem>)}
          </SelectContent></Select></div>
          <div><Label className="text-xs">Priority</Label><Select value={taskForm.priority} onValueChange={v => setTaskForm(f => ({ ...f, priority: v }))}><SelectTrigger className="rounded-xl"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="high">High</SelectItem><SelectItem value="medium">Medium</SelectItem><SelectItem value="low">Low</SelectItem></SelectContent></Select></div>
          <Button onClick={createTask} className="w-full rounded-full bg-[#3B5249] text-white">Create Task</Button>
        </div>
      </DialogContent></Dialog>

      {/* Calendar Dialog */}
      <Dialog open={showCal} onOpenChange={setShowCal}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Schedule Post</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <Input placeholder="Title" value={calForm.title} onChange={e=>setCalForm(f=>({...f,title:e.target.value}))} className="rounded-xl" data-testid="cal-title-input"/>
          <Select value={calForm.platform} onValueChange={v=>setCalForm(f=>({...f,platform:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent>{["instagram","facebook","youtube","tiktok","linkedin","twitter","blog"].map(p=><SelectItem key={p} value={p} className="capitalize">{p}</SelectItem>)}</SelectContent></Select>
          <Select value={calForm.content_type} onValueChange={v=>setCalForm(f=>({...f,content_type:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent>{["post","reel","story","video","blog","ad"].map(p=><SelectItem key={p} value={p} className="capitalize">{p}</SelectItem>)}</SelectContent></Select>
          <Input type="date" placeholder="Scheduled Date" value={calForm.scheduled_date} onChange={e=>setCalForm(f=>({...f,scheduled_date:e.target.value}))} className="rounded-xl"/>
          <Textarea placeholder="Notes" value={calForm.notes} onChange={e=>setCalForm(f=>({...f,notes:e.target.value}))} className="rounded-xl"/>
          <Button onClick={async()=>{if(!calForm.title)return toast.error("Title required");try{await axios.post(`${API}/content-calendar`,calForm); toast.success("Scheduled");setShowCal(false);setCalForm({title:"",platform:"instagram",content_type:"post",scheduled_date:"",notes:""}); fetchData();}catch{toast.error("Failed");}}} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="cal-submit">Schedule</Button>
        </div>
      </DialogContent></Dialog>

      {/* Assignment Dialog */}
      <Dialog open={showAsn} onOpenChange={setShowAsn}><DialogContent className="rounded-2xl max-h-[85vh] overflow-y-auto" data-testid="asn-dialog"><DialogHeader><DialogTitle className="font-heading">Assign Content to Developer</DialogTitle></DialogHeader>
        <div className="space-y-2">
          <Input placeholder="Title *" value={asnForm.title} onChange={e=>setAsnForm(f=>({...f,title:e.target.value}))} className="rounded-xl" data-testid="asn-title-input"/>
          <div className="grid grid-cols-2 gap-2">
            <Select value={asnForm.content_type} onValueChange={v=>setAsnForm(f=>({...f,content_type:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent>{["reel","post","story","video","script","design","edit","carousel","ad","other"].map(t=><SelectItem key={t} value={t} className="capitalize">{t}</SelectItem>)}</SelectContent></Select>
            <Select value={asnForm.platform} onValueChange={v=>setAsnForm(f=>({...f,platform:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent>{["instagram","facebook","youtube","tiktok","linkedin","whatsapp","blog","other"].map(p=><SelectItem key={p} value={p} className="capitalize">{p}</SelectItem>)}</SelectContent></Select>
          </div>
          <Select value={asnForm.assigned_to} onValueChange={v=>{const cd=contentDevs.find(x=>x.id===v); setAsnForm(f=>({...f,assigned_to:v,assigned_to_name:cd?.name||""}));}}><SelectTrigger className="rounded-xl" data-testid="asn-cd-select"><SelectValue placeholder="Select Content Developer *"/></SelectTrigger><SelectContent>{contentDevs.map(cd=><SelectItem key={cd.id} value={cd.id}>{cd.name}</SelectItem>)}</SelectContent></Select>
          <Textarea placeholder="Description / Brief" value={asnForm.description} onChange={e=>setAsnForm(f=>({...f,description:e.target.value}))} className="rounded-xl" rows={2}/>
          <Textarea placeholder="Script (full text)" value={asnForm.script} onChange={e=>setAsnForm(f=>({...f,script:e.target.value}))} className="rounded-xl" rows={3}/>
          <Input placeholder="Reference Links (comma separated)" value={asnForm.reference_links} onChange={e=>setAsnForm(f=>({...f,reference_links:e.target.value}))} className="rounded-xl"/>
          <div className="grid grid-cols-2 gap-2">
            <Select value={asnForm.priority} onValueChange={v=>setAsnForm(f=>({...f,priority:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent>{["low","medium","high","urgent"].map(p=><SelectItem key={p} value={p} className="capitalize">{p}</SelectItem>)}</SelectContent></Select>
            <Input type="date" placeholder="Deadline" value={asnForm.deadline} onChange={e=>setAsnForm(f=>({...f,deadline:e.target.value}))} className="rounded-xl"/>
          </div>
          <Button onClick={async()=>{if(!asnForm.title||!asnForm.assigned_to)return toast.error("Title & developer required");try{await axios.post(`${API}/content-assignments`,asnForm); toast.success("Assigned!");setShowAsn(false);setAsnForm({title:"",description:"",content_type:"reel",platform:"instagram",script:"",brief:"",reference_links:"",assigned_to:"",assigned_to_name:"",priority:"medium",deadline:""}); fetchData();}catch(e){toast.error(e.response?.data?.detail||"Failed");}}} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="asn-submit">Assign to Developer</Button>
        </div>
      </DialogContent></Dialog>

      {/* Influencer Dialog */}
      <Dialog open={showInf} onOpenChange={setShowInf}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Add Influencer</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <Input placeholder="Influencer Name" value={infForm.influencer_name} onChange={e=>setInfForm(f=>({...f,influencer_name:e.target.value}))} className="rounded-xl" data-testid="inf-name-input"/>
          <Input placeholder="Contact (phone/email)" value={infForm.contact} onChange={e=>setInfForm(f=>({...f,contact:e.target.value}))} className="rounded-xl"/>
          <Select value={infForm.platform} onValueChange={v=>setInfForm(f=>({...f,platform:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent>{["instagram","youtube","facebook","tiktok","blog","other"].map(p=><SelectItem key={p} value={p} className="capitalize">{p}</SelectItem>)}</SelectContent></Select>
          <Input placeholder="Followers (e.g., 50000)" value={infForm.followers} onChange={e=>setInfForm(f=>({...f,followers:e.target.value}))} className="rounded-xl"/>
          <Input placeholder="Category (e.g., beauty/fashion)" value={infForm.category} onChange={e=>setInfForm(f=>({...f,category:e.target.value}))} className="rounded-xl"/>
          <Input placeholder="Barter type (free product / paid)" value={infForm.barter_type} onChange={e=>setInfForm(f=>({...f,barter_type:e.target.value}))} className="rounded-xl"/>
          <Button onClick={async()=>{if(!infForm.influencer_name)return toast.error("Name required");try{await axios.post(`${API}/influencer/outreach`,infForm); toast.success("Added");setShowInf(false);setInfForm({influencer_name:"",contact:"",platform:"instagram",followers:"",category:"beauty",barter_type:"",status:"pending",notes:""}); fetchData();}catch{toast.error("Failed");}}} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="inf-submit">Add</Button>
        </div>
      </DialogContent></Dialog>
    </div>
  );
}
