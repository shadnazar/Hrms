import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { LogOut, Loader2, Video, Film, Palette, Upload, Link, Check } from "lucide-react";
import RoleGuidelines from "../components/RoleGuidelines";
import AttendanceCheckIn from "../components/AttendanceCheckIn";
import NotificationBell from "../components/NotificationBell";

const API = "/api";
const PRIORITY_COLORS = { P1: "bg-red-100 text-red-800", P2: "bg-yellow-100 text-yellow-800", P3: "bg-green-100 text-green-800" };

export default function ContentDeveloperDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [tasks, setTasks] = useState([]);
  const [generalTasks, setGeneralTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showUpload, setShowUpload] = useState(false);
  const [selectedTask, setSelectedTask] = useState(null);
  const [uploadType, setUploadType] = useState("video");
  const [uploadLink, setUploadLink] = useState("");
  const [shootPlans, setShootPlans] = useState([]);
  const [showShoot, setShowShoot] = useState(false);
  const [shootForm, setShootForm] = useState({title:"",shoot_date:new Date().toISOString().slice(0,10),location:"",deadline:"",notes:""});
  const [assignments, setAssignments] = useState([]);
  const [updatingAsn, setUpdatingAsn] = useState(null);
  const [updateForm, setUpdateForm] = useState({status:"in_progress",completion_link:"",completion_notes:""});

  const fetchData = useCallback(async () => {
    try {
      const [ct, gt, sp, asn] = await Promise.all([
        axios.get(`${API}/content/my-tasks`).catch(() => ({ data: { tasks: [] } })),
        axios.get(`${API}/tasks`).catch(() => ({ data: { tasks: [] } })),
        axios.get(`${API}/shoot-plans`).catch(() => ({ data: { plans: [] } })),
        axios.get(`${API}/content-assignments`).catch(() => ({ data: { assignments: [] } }))
      ]);
      setTasks(ct.data.tasks || []);
      setGeneralTasks(gt.data.tasks || []);
      setShootPlans(sp.data.plans || []);
      setAssignments(asn.data.assignments || []);
    } catch {}
    setLoading(false);
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const handleUpload = async () => {
    if (!selectedTask || !uploadLink) return toast.error("Enter link");
    const updates = {};
    if (uploadType === "video") { updates.video_link = uploadLink; updates.video_status = "uploaded"; }
    else if (uploadType === "edit") { updates.edited_link = uploadLink; updates.edit_status = "uploaded"; }
    else if (uploadType === "design") { updates.design_link = uploadLink; updates.design_status = "uploaded"; }
    else if (uploadType === "post") { updates.post_link = uploadLink; updates.post_status = "posted"; updates.status = "completed"; }
    try { await axios.put(`${API}/content/scripts/${selectedTask.id}`, updates); toast.success("Updated!"); setShowUpload(false); setUploadLink(""); fetchData(); } catch { toast.error("Failed"); }
  };

  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const pending = tasks.filter(t => t.status !== 'completed');
  const completed = tasks.filter(t => t.status === 'completed');

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="content-developer-dashboard">
      <div className="sticky top-0 z-40 backdrop-blur-xl bg-[#F9F8F6]/80 border-b border-[#E5E3DB]">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div><h1 className="font-heading text-xl font-medium text-[#2C3531]">Celesta <span className="text-[#3B5249] font-semibold">Glow</span></h1><p className="text-xs text-[#59615D] uppercase tracking-[0.15em]">Content Developer - {user.name}</p></div>
          <div className="flex items-center gap-2"><NotificationBell /><AttendanceCheckIn /><Button variant="outline" onClick={logout} className="rounded-full border-[#E5E3DB] text-sm"><LogOut className="w-4 h-4 mr-1" />Logout</Button></div>
        </div>
      </div>
      <div className="max-w-5xl mx-auto px-4 sm:px-6 py-4">
        <RoleGuidelines role="content_developer" />
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 text-center"><Video className="w-5 h-5 mx-auto mb-1 text-[#D4A373]" /><p className="font-heading text-xl font-bold">{pending.length}</p><p className="text-[10px] text-[#59615D] uppercase">Pending Tasks</p></div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 text-center"><Check className="w-5 h-5 mx-auto mb-1 text-[#6B8E6B]" /><p className="font-heading text-xl font-bold">{completed.length}</p><p className="text-[10px] text-[#59615D] uppercase">Completed</p></div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 text-center"><Film className="w-5 h-5 mx-auto mb-1 text-[#3B5249]" /><p className="font-heading text-xl font-bold">{tasks.filter(t => t.video_status === 'uploaded').length}</p><p className="text-[10px] text-[#59615D] uppercase">Videos Shot</p></div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 text-center"><Palette className="w-5 h-5 mx-auto mb-1 text-[#A66E4E]" /><p className="font-heading text-xl font-bold">{tasks.filter(t => t.design_status === 'uploaded').length}</p><p className="text-[10px] text-[#59615D] uppercase">Designs Done</p></div>
        </div>

        <Tabs defaultValue="pending" className="space-y-4">
          <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1 h-auto flex-wrap">
            <TabsTrigger value="pending" className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white">Active ({pending.length})</TabsTrigger>
            <TabsTrigger value="completed" className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white">Completed ({completed.length})</TabsTrigger>
            <TabsTrigger value="general" className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white">General Tasks</TabsTrigger>
            <TabsTrigger value="shoots" className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white" data-testid="cd-tab-shoots">Shoot Plans ({shootPlans.length})</TabsTrigger>
            <TabsTrigger value="assignments" className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white" data-testid="cd-tab-assignments">From SMM ({assignments.filter(a=>a.status!=='completed'&&a.status!=='approved').length})</TabsTrigger>
          </TabsList>

          {/* ACTIVE TASKS */}
          <TabsContent value="pending">
            {pending.length === 0 ? <p className="text-center py-8 text-[#59615D] text-sm">No active tasks</p> :
            <div className="space-y-3">{pending.map(t => (
              <div key={t.id} className="bg-white rounded-xl border border-[#E5E3DB] p-4">
                <div className="flex justify-between items-start mb-3">
                  <div>
                    <div className="flex items-center gap-2 mb-1"><p className="font-heading font-medium">{t.title}</p><Badge className={`text-[8px] ${PRIORITY_COLORS[t.priority]}`}>{t.priority}</Badge></div>
                    {t.pillar_title && <p className="text-[10px] text-[#A66E4E]">Pillar: {t.pillar_title}</p>}
                    {t.script_text && <p className="text-xs text-[#59615D] mt-1">{t.script_text}</p>}
                  </div>
                </div>
                {/* Status tracker */}
                <div className="grid grid-cols-4 gap-2 mb-3">
                  {[{l:"Videography",s:t.video_status,icon:Video,type:"video",link:t.video_link},
                    {l:"Editing",s:t.edit_status,icon:Film,type:"edit",link:t.edited_link},
                    {l:"Design",s:t.design_status,icon:Palette,type:"design",link:t.design_link},
                    {l:"Posted",s:t.post_status,icon:Check,type:"post",link:t.post_link}].map((step,i) => (
                    <div key={i} className={`rounded-lg p-2 text-center border ${step.s==='uploaded'||step.s==='posted'?'border-green-200 bg-green-50':step.s==='assigned'?'border-yellow-200 bg-yellow-50':'border-[#E5E3DB] bg-[#F9F8F6]'}`}>
                      <step.icon className={`w-4 h-4 mx-auto mb-1 ${step.s==='uploaded'||step.s==='posted'?'text-green-600':step.s==='assigned'?'text-yellow-600':'text-[#59615D]'}`} />
                      <p className="text-[9px] font-medium">{step.l}</p>
                      <Badge className={`text-[7px] mt-0.5 ${step.s==='uploaded'||step.s==='posted'?'bg-green-100 text-green-800':step.s==='assigned'?'bg-yellow-100 text-yellow-800':'bg-gray-100 text-gray-600'}`}>{step.s || 'pending'}</Badge>
                      {step.link && <a href={step.link} target="_blank" rel="noreferrer" className="text-[8px] text-[#3B5249] underline block mt-0.5">View</a>}
                    </div>
                  ))}
                </div>
                {/* Action buttons */}
                <div className="flex flex-wrap gap-2">
                  {t.video_status !== 'uploaded' && <Button size="sm" className="rounded-full text-[10px] bg-[#3B5249] text-white h-7" onClick={() => { setSelectedTask(t); setUploadType("video"); setUploadLink(""); setShowUpload(true); }}><Video className="w-3 h-3 mr-1" />Upload Raw Video</Button>}
                  {t.video_status === 'uploaded' && t.edit_status !== 'uploaded' && <Button size="sm" className="rounded-full text-[10px] bg-[#3B5249] text-white h-7" onClick={() => { setSelectedTask(t); setUploadType("edit"); setUploadLink(""); setShowUpload(true); }}><Film className="w-3 h-3 mr-1" />Upload Edited Video</Button>}
                  {t.design_status !== 'uploaded' && <Button size="sm" variant="outline" className="rounded-full text-[10px] h-7" onClick={() => { setSelectedTask(t); setUploadType("design"); setUploadLink(""); setShowUpload(true); }}><Palette className="w-3 h-3 mr-1" />Upload Design</Button>}
                  {(t.edit_status === 'uploaded' || t.design_status === 'uploaded') && t.post_status !== 'posted' && <Button size="sm" className="rounded-full text-[10px] bg-[#6B8E6B] text-white h-7" onClick={() => { setSelectedTask(t); setUploadType("post"); setUploadLink(""); setShowUpload(true); }}><Check className="w-3 h-3 mr-1" />Mark Posted</Button>}
                </div>
              </div>
            ))}</div>}
          </TabsContent>

          {/* COMPLETED */}
          <TabsContent value="completed">
            {completed.length === 0 ? <p className="text-center py-8 text-[#59615D] text-sm">No completed tasks</p> :
            <div className="space-y-2">{completed.map(t => (
              <div key={t.id} className="bg-white rounded-xl border border-[#E5E3DB] p-3 flex justify-between items-center">
                <div><p className="font-medium text-sm">{t.title}</p>{t.pillar_title && <p className="text-[10px] text-[#A66E4E]">{t.pillar_title}</p>}</div>
                <div className="flex gap-2 items-center">
                  {t.post_link && <a href={t.post_link} target="_blank" rel="noreferrer" className="text-xs text-[#3B5249] underline"><Link className="w-3 h-3 inline mr-1" />Post</a>}
                  <Badge className="bg-green-100 text-green-800 text-[8px]">POSTED</Badge>
                </div>
              </div>
            ))}</div>}
          </TabsContent>

          {/* GENERAL TASKS */}
          <TabsContent value="general">
            {generalTasks.length === 0 ? <p className="text-center py-8 text-[#59615D] text-sm">No general tasks</p> :
            <div className="space-y-2">{generalTasks.map(t => (
              <div key={t.id} className="bg-white rounded-xl border border-[#E5E3DB] p-3"><p className="font-medium text-xs">{t.title}</p><p className="text-[10px] text-[#59615D]">{t.description || t.content}</p><Badge className={`text-[8px] mt-1 ${t.status==='completed'?'bg-green-100 text-green-800':'bg-yellow-100 text-yellow-800'}`}>{t.status}</Badge></div>
            ))}</div>}
          </TabsContent>

          {/* SHOOT PLANS */}
          <TabsContent value="shoots">
            <div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
              <div className="flex justify-between mb-3"><h3 className="font-heading font-medium">Shoot Plans & Deadlines</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white text-xs" onClick={()=>setShowShoot(true)} data-testid="add-shoot-btn">+ Add Plan</Button></div>
              {shootPlans.length === 0 ? <p className="text-center py-6 text-[#59615D] text-sm">No shoot plans</p> :
                <div className="space-y-2">{shootPlans.map(p=>(
                  <div key={p.id} className="border border-[#E5E3DB] rounded-xl p-3 flex justify-between items-center" data-testid={`shoot-${p.id}`}>
                    <div><p className="font-medium text-sm">{p.title} <Badge className="text-[8px] ml-1">{p.status}</Badge></p><p className="text-[10px] text-[#59615D]">📅 {p.shoot_date} {p.location?`📍 ${p.location}`:''} {p.deadline?`⏰ Due: ${p.deadline}`:''}</p>{p.notes&&<p className="text-[9px] text-[#A66E4E]">{p.notes}</p>}</div>
                    <Select value={p.status} onValueChange={async(v)=>{await axios.put(`${API}/shoot-plans/${p.id}`,{status:v}); fetchData();}}><SelectTrigger className="h-7 w-24 text-[9px] rounded-full"><SelectValue/></SelectTrigger><SelectContent>{["scheduled","in_progress","completed","cancelled"].map(s=><SelectItem key={s} value={s} className="text-xs">{s.replace("_"," ")}</SelectItem>)}</SelectContent></Select>
                  </div>
                ))}</div>}
            </div>
          </TabsContent>
        </Tabs>
      </div>

          {/* SMM ASSIGNMENTS */}
          <TabsContent value="assignments">
            <div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
              <h3 className="font-heading font-medium mb-3">Assignments from SMM / Strategist ({assignments.length})</h3>
              {assignments.length===0 ? <p className="text-center py-6 text-[#59615D] text-sm">No assignments. Wait for SMM to assign content.</p> :
                <div className="space-y-2">{assignments.map(a=>(
                  <div key={a.id} className="border border-[#E5E3DB] rounded-xl p-3" data-testid={`my-asn-${a.id}`}>
                    <div className="flex justify-between items-start gap-2 flex-wrap">
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 flex-wrap"><p className="font-medium text-sm">{a.title}</p>
                          <Badge variant="outline" className="text-[8px] capitalize">{a.content_type}</Badge>
                          <Badge variant="outline" className="text-[8px] capitalize">{a.platform}</Badge>
                          <Badge className={`text-[8px] ${a.status==='completed'||a.status==='approved'?'bg-green-100 text-green-800':a.status==='submitted'?'bg-blue-100 text-blue-800':a.status==='revision'?'bg-orange-100 text-orange-800':a.status==='in_progress'?'bg-purple-100 text-purple-800':'bg-yellow-100 text-yellow-800'}`}>{a.status}</Badge>
                          {a.priority==='high'&&<Badge className="text-[8px] bg-red-100 text-red-800">HIGH</Badge>}
                        </div>
                        <p className="text-[10px] text-[#59615D]">From: {a.assigned_by_name} {a.deadline&&`| ⏰ ${a.deadline}`} {a.revision_count>0&&`| Rev ${a.revision_count}`}</p>
                        {a.description&&<p className="text-[10px] text-[#59615D] mt-1">{a.description}</p>}
                        {a.script && <details className="mt-1"><summary className="text-[10px] text-[#3B5249] cursor-pointer underline">View Script</summary><pre className="text-[10px] mt-1 bg-[#F9F8F6] p-2 rounded whitespace-pre-wrap">{a.script}</pre></details>}
                        {a.reference_links && <p className="text-[10px] text-blue-700 mt-1">🔗 {a.reference_links}</p>}
                        {a.feedback&&<p className="text-[10px] text-purple-700 mt-1">⚠ Feedback: "{a.feedback}"</p>}
                        {a.completion_link&&<p className="text-[10px] text-green-700 mt-0.5">✓ Submitted: {a.completion_link}</p>}
                      </div>
                      <Button size="sm" className="rounded-full text-[10px] h-7 bg-[#3B5249] text-white" onClick={()=>{setUpdatingAsn(a);setUpdateForm({status:a.status==='assigned'?'in_progress':a.status,completion_link:a.completion_link||"",completion_notes:a.completion_notes||""});}} data-testid={`update-asn-${a.id}`}>Update Status</Button>
                    </div>
                  </div>
                ))}</div>}
            </div>
          </TabsContent>
        </Tabs>
      </div>

      {/* Update Assignment Status Dialog */}
      <Dialog open={!!updatingAsn} onOpenChange={(o)=>!o&&setUpdatingAsn(null)}><DialogContent className="rounded-2xl" data-testid="update-asn-dialog"><DialogHeader><DialogTitle className="font-heading">Update Status: {updatingAsn?.title}</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <Select value={updateForm.status} onValueChange={v=>setUpdateForm(f=>({...f,status:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent>{["in_progress","submitted","completed"].map(s=><SelectItem key={s} value={s} className="capitalize">{s.replace("_"," ")}</SelectItem>)}</SelectContent></Select>
          <div><Label className="text-xs">Completion Link (Drive/YouTube/file)</Label><Input value={updateForm.completion_link} onChange={e=>setUpdateForm(f=>({...f,completion_link:e.target.value}))} className="rounded-xl" data-testid="update-link-input"/></div>
          <div><Label className="text-xs">Notes / Comments to SMM</Label><Input value={updateForm.completion_notes} onChange={e=>setUpdateForm(f=>({...f,completion_notes:e.target.value}))} className="rounded-xl"/></div>
          <p className="text-[10px] text-[#A66E4E]">📩 SMM will receive a notification with your update</p>
          <Button onClick={async()=>{try{await axios.put(`${API}/content-assignments/${updatingAsn.id}`,updateForm); toast.success("Updated! SMM notified");setUpdatingAsn(null); fetchData();}catch(e){toast.error(e.response?.data?.detail||"Failed");}}} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="update-asn-submit">Submit Update</Button>
        </div>
      </DialogContent></Dialog>
      <Dialog open={showShoot} onOpenChange={setShowShoot}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Add Shoot Plan</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <Input placeholder="Title" value={shootForm.title} onChange={e=>setShootForm(f=>({...f,title:e.target.value}))} className="rounded-xl" data-testid="shoot-title-input"/>
          <div><Label className="text-xs">Shoot Date</Label><Input type="date" value={shootForm.shoot_date} onChange={e=>setShootForm(f=>({...f,shoot_date:e.target.value}))} className="rounded-xl"/></div>
          <Input placeholder="Location" value={shootForm.location} onChange={e=>setShootForm(f=>({...f,location:e.target.value}))} className="rounded-xl"/>
          <div><Label className="text-xs">Deadline</Label><Input type="date" value={shootForm.deadline} onChange={e=>setShootForm(f=>({...f,deadline:e.target.value}))} className="rounded-xl"/></div>
          <Input placeholder="Notes" value={shootForm.notes} onChange={e=>setShootForm(f=>({...f,notes:e.target.value}))} className="rounded-xl"/>
          <Button onClick={async()=>{if(!shootForm.title)return toast.error("Title required");try{await axios.post(`${API}/shoot-plans`,shootForm); toast.success("Added");setShowShoot(false);setShootForm({title:"",shoot_date:new Date().toISOString().slice(0,10),location:"",deadline:"",notes:""}); fetchData();}catch{toast.error("Failed");}}} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="shoot-submit">Add</Button>
        </div>
      </DialogContent></Dialog>

      {/* UPLOAD DIALOG */}
      <Dialog open={showUpload} onOpenChange={setShowUpload}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Upload {uploadType === "video" ? "Raw Video" : uploadType === "edit" ? "Edited Video" : uploadType === "design" ? "Design" : "Post Link"}</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <p className="text-sm font-medium">{selectedTask?.title}</p>
          <div><Label className="text-xs">{uploadType === "post" ? "Live Post URL" : "Google Drive / Link"}</Label><Input value={uploadLink} onChange={e => setUploadLink(e.target.value)} placeholder="https://..." className="rounded-xl" /></div>
          <Button onClick={handleUpload} className="w-full rounded-full bg-[#3B5249] text-white">Upload</Button>
        </div>
      </DialogContent></Dialog>
    </div>
  );
}
