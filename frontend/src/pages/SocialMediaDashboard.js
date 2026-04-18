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
import { LogOut, Users, Layers, FileVideo, Package, Plus, Loader2, Send, Eye } from "lucide-react";
import RoleGuidelines from "../components/RoleGuidelines";

const API = "/api";

export default function SocialMediaDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [pillars, setPillars] = useState([]);
  const [briefs, setBriefs] = useState([]);
  const [influencers, setInfluencers] = useState([]);
  const [infStats, setInfStats] = useState({});
  const [contentList, setContentList] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showPillar, setShowPillar] = useState(false);
  const [showBrief, setShowBrief] = useState(false);
  const [pillarForm, setPillarForm] = useState({ name: "", description: "", target_count: 0 });
  const [briefForm, setBriefForm] = useState({ pillar_id: "", pillar_name: "", title: "", description: "", content_type: "video", assigned_to: "", assigned_to_name: "", due_date: "" });
  const [strategists, setStrategists] = useState([]);

  const fetchData = useCallback(async () => {
    try {
      const [p, b, i, s, c] = await Promise.all([
        axios.get(`${API}/content-pillars`), axios.get(`${API}/content-briefs`),
        axios.get(`${API}/influencers`), axios.get(`${API}/influencer-stats`), axios.get(`${API}/content`)
      ]);
      setPillars(p.data.pillars); setBriefs(b.data.briefs); setInfluencers(i.data.influencers);
      setInfStats(s.data.stats); setContentList(c.data.content);
      try { const cs = await axios.get(`${API}/hr-team`); setStrategists(cs.data.hr_team?.filter(h => h.role_title === "Content Strategist") || []); } catch (err) { console.error("Failed to load strategists:", err); }
    } catch (err) { console.error(err); }
    setLoading(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const handlePillar = async () => { if (!pillarForm.name) return toast.error("Name required"); try { await axios.post(`${API}/content-pillars`, {...pillarForm,target_count:Number(pillarForm.target_count)}); toast.success("Pillar created"); setShowPillar(false); setPillarForm({name:"",description:"",target_count:0}); fetchData(); } catch { toast.error("Failed"); } };
  const handleBrief = async () => { if (!briefForm.title) return toast.error("Title required"); try { await axios.post(`${API}/content-briefs`, briefForm); toast.success("Brief created"); setShowBrief(false); fetchData(); } catch { toast.error("Failed"); } };
  const dispatchProduct = async (iid) => { try { await axios.put(`${API}/influencers/${iid}/dispatch`, {}); toast.success("Dispatched!"); fetchData(); } catch { toast.error("Failed"); } };
  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const pendingDispatches = influencers.filter(i => i.product_requests?.some(pr => pr.status === "requested"));

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="social-media-dashboard">
      <div className="sticky top-0 z-40 backdrop-blur-xl bg-[#F9F8F6]/80 border-b border-[#E5E3DB]">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div><h1 className="font-heading text-2xl font-medium text-[#2C3531]">Celesta <span className="text-[#3B5249] font-semibold">Glow</span></h1><p className="text-xs text-[#59615D] uppercase tracking-[0.15em]">Social Media Manager - {user.name}</p></div>
          <Button variant="outline" onClick={logout} className="rounded-full border-[#E5E3DB]" data-testid="logout-btn"><LogOut className="w-4 h-4 mr-2"/>Logout</Button>
        </div>
      </div>
      <div className="max-w-7xl mx-auto px-6 py-6">
        <RoleGuidelines role="social_media_manager" />
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-8">
          {[{l:"Pillars",v:pillars.length},{l:"Briefs",v:briefs.length},{l:"Influencers",v:infStats.total_influencers||0},{l:"Products Sent",v:infStats.products_sent||0},{l:"Dispatch Pending",v:pendingDispatches.length}].map((s,i)=>(
            <div key={i} className="bg-white rounded-2xl border border-[#E5E3DB] p-5 hover:shadow-md transition-all"><p className="font-heading text-2xl font-semibold">{s.v}</p><p className="text-xs text-[#59615D] uppercase mt-1">{s.l}</p></div>
          ))}
        </div>
        <Tabs defaultValue="pillars" className="space-y-6">
          <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1 h-auto flex-wrap">
            {[{v:"pillars",l:"Content Pillars"},{v:"briefs",l:"Briefs"},{v:"dispatch",l:"Product Dispatch"},{v:"influencers",l:"All Influencers"},{v:"content",l:"Content Delivered"}].map(t=>(
              <TabsTrigger key={t.v} value={t.v} className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-3" data-testid={`tab-${t.v}`}>{t.l}</TabsTrigger>
            ))}
          </TabsList>
          <TabsContent value="pillars" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><div className="flex justify-between mb-4"><h3 className="font-heading text-lg font-medium">Content Pillars</h3><Button size="sm" className="rounded-full bg-[#3B5249] text-white" onClick={()=>setShowPillar(true)} data-testid="add-pillar-btn"><Plus className="w-4 h-4 mr-1"/>Add Pillar</Button></div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">{pillars.map(p=>(<div key={p.id} className="border border-[#E5E3DB] rounded-xl p-5" data-testid={`pillar-${p.id}`}><p className="font-heading text-lg font-medium">{p.name}</p><p className="text-xs text-[#59615D] mt-1">{p.description}</p><div className="mt-3 bg-[#F9F8F6] rounded-lg p-3"><div className="flex justify-between text-sm"><span>Progress</span><span className="font-semibold">{p.completed_count}/{p.target_count}</span></div><div className="w-full bg-[#E5E3DB] rounded-full h-2 mt-2"><div className="bg-[#3B5249] h-2 rounded-full transition-all" style={{width:`${p.target_count?Math.min((p.completed_count/p.target_count)*100,100):0}%`}}/></div></div><Button size="sm" className="mt-3 rounded-full text-xs bg-[#A66E4E] text-white w-full" onClick={()=>{setBriefForm(f=>({...f,pillar_id:p.id,pillar_name:p.name}));setShowBrief(true);}} data-testid={`create-brief-${p.id}`}><Plus className="w-3 h-3 mr-1"/>Create Brief</Button></div>))}</div>
          </div></TabsContent>
          <TabsContent value="briefs" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">Content Briefs</h3>
            <div className="space-y-3">{briefs.map(b=>(<div key={b.id} className="border border-[#E5E3DB] rounded-xl p-4" data-testid={`brief-${b.id}`}><div className="flex justify-between mb-2"><div><p className="font-medium">{b.title}</p><p className="text-xs text-[#A66E4E]">{b.pillar_name} | {b.content_type}</p></div><Badge className={`text-[10px] ${b.status==="completed"?"bg-green-100 text-green-800":b.status==="scripted"?"bg-blue-100 text-blue-800":b.status==="in_production"?"bg-purple-100 text-purple-800":"bg-yellow-100 text-yellow-800"}`}>{b.status}</Badge></div><p className="text-xs text-[#59615D]">{b.description}</p>{b.script&&<div className="mt-2 bg-[#F9F8F6] rounded-lg p-2"><p className="text-xs font-medium">Script:</p><p className="text-xs">{b.script?.substring(0,200)}</p></div>}{b.delivery_link&&<a href={b.delivery_link} target="_blank" rel="noreferrer" className="text-xs text-[#3B5249] underline mt-1 inline-flex items-center"><Eye className="w-3 h-3 mr-1"/>View Deliverable</a>}<p className="text-xs text-[#59615D] mt-1">Assigned: {b.assigned_to_name} | Due: {b.due_date}</p></div>))}</div>
          </div></TabsContent>
          <TabsContent value="dispatch" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">Product Dispatch Requests ({pendingDispatches.length})</h3>
            {pendingDispatches.length===0?<p className="text-center py-8 text-[#59615D]">No pending dispatches</p>:
            <div className="space-y-3">{pendingDispatches.map(i=>(<div key={i.id} className="border border-[#E5E3DB] rounded-xl p-4 flex justify-between items-center" data-testid={`dispatch-${i.id}`}><div><p className="font-medium">{i.name}</p><p className="text-xs text-[#59615D]">{i.platform} | {i.followers} followers</p><p className="text-xs text-[#A66E4E] mt-1">Products requested: {i.product_requests?.filter(pr=>pr.status==="requested").length}</p>{i.remuneration>0&&<p className="text-xs font-medium mt-1">Remuneration: Rs.{i.remuneration}</p>}</div><Button size="sm" className="rounded-full bg-[#3B5249] text-white" onClick={()=>dispatchProduct(i.id)} data-testid={`dispatch-btn-${i.id}`}><Send className="w-4 h-4 mr-1"/>Dispatch</Button></div>))}</div>}
          </div></TabsContent>
          <TabsContent value="influencers" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">All Influencers ({influencers.length})</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">{influencers.map(i=>(<div key={i.id} className="border border-[#E5E3DB] rounded-xl p-4"><div className="flex justify-between"><p className="font-heading font-medium">{i.name}</p><Badge className={`text-[10px] ${i.status==="product_sent"?"bg-green-100 text-green-800":i.status==="follow_up"?"bg-yellow-100 text-yellow-800":"bg-blue-100 text-blue-800"}`}>{i.status}</Badge></div><p className="text-xs text-[#59615D]">{i.platform} | {i.followers} followers</p><p className="text-xs text-[#59615D]">{i.phone} | {i.email}</p><p className="text-xs mt-1">Contacts: {i.contact_logs?.length||0} | Products: {i.product_requests?.length||0}</p>{i.remuneration>0&&<p className="text-xs font-medium text-[#3B5249]">Remuneration: Rs.{i.remuneration}</p>}</div>))}</div>
          </div></TabsContent>
          <TabsContent value="content" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">Content Delivered</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
              <div className="bg-[#F9F8F6] rounded-xl p-3 text-center"><p className="text-xs text-[#59615D]">Total Briefs</p><p className="font-heading text-xl font-semibold">{briefs.length}</p></div>
              <div className="bg-[#F9F8F6] rounded-xl p-3 text-center"><p className="text-xs text-[#59615D]">Completed</p><p className="font-heading text-xl font-semibold text-[#6B8E6B]">{briefs.filter(b=>b.status==="completed").length}</p></div>
              <div className="bg-[#F9F8F6] rounded-xl p-3 text-center"><p className="text-xs text-[#59615D]">In Production</p><p className="font-heading text-xl font-semibold text-[#A66E4E]">{briefs.filter(b=>b.status==="in_production").length}</p></div>
              <div className="bg-[#F9F8F6] rounded-xl p-3 text-center"><p className="text-xs text-[#59615D]">Pending</p><p className="font-heading text-xl font-semibold text-[#D4A373]">{briefs.filter(b=>b.status==="pending").length}</p></div>
            </div>
            {contentList.length>0&&<div className="space-y-2">{contentList.map(c=>(<div key={c.id} className="border border-[#E5E3DB] rounded-xl p-3 flex justify-between"><div><p className="font-medium text-sm">{c.title}</p><p className="text-xs text-[#59615D]">{c.type} | {c.platform}</p></div><Badge className={`text-[10px] ${c.status==="published"?"bg-green-100 text-green-800":"bg-yellow-100 text-yellow-800"}`}>{c.status}</Badge></div>))}</div>}
          </div></TabsContent>
        </Tabs>
      </div>
      <Dialog open={showPillar} onOpenChange={setShowPillar}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Create Content Pillar</DialogTitle></DialogHeader><div className="space-y-3"><Input placeholder="Pillar Name" value={pillarForm.name} onChange={e=>setPillarForm(f=>({...f,name:e.target.value}))} className="rounded-xl" data-testid="pillar-name-input"/><Textarea placeholder="Description" value={pillarForm.description} onChange={e=>setPillarForm(f=>({...f,description:e.target.value}))} className="rounded-xl"/><div><Label className="text-xs">Target Content Count</Label><Input type="number" value={pillarForm.target_count} onChange={e=>setPillarForm(f=>({...f,target_count:e.target.value}))} className="rounded-xl"/></div><Button onClick={handlePillar} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-pillar-btn">Create</Button></div></DialogContent></Dialog>
      <Dialog open={showBrief} onOpenChange={setShowBrief}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Create Content Brief</DialogTitle></DialogHeader><div className="space-y-3"><div className="bg-[#F9F8F6] rounded-xl p-2 text-xs">Pillar: <b>{briefForm.pillar_name}</b></div><Input placeholder="Title" value={briefForm.title} onChange={e=>setBriefForm(f=>({...f,title:e.target.value}))} className="rounded-xl" data-testid="brief-title-input"/><Textarea placeholder="Description / Requirements" value={briefForm.description} onChange={e=>setBriefForm(f=>({...f,description:e.target.value}))} className="rounded-xl"/><Select value={briefForm.content_type} onValueChange={v=>setBriefForm(f=>({...f,content_type:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="video">Video</SelectItem><SelectItem value="reel">Reel</SelectItem><SelectItem value="flyer">Flyer</SelectItem><SelectItem value="carousel">Carousel</SelectItem><SelectItem value="post">Post</SelectItem></SelectContent></Select><Input type="date" placeholder="Due Date" value={briefForm.due_date} onChange={e=>setBriefForm(f=>({...f,due_date:e.target.value}))} className="rounded-xl"/><Button onClick={handleBrief} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-brief-btn">Create Brief</Button></div></DialogContent></Dialog>
    </div>
  );
}
