import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Textarea } from "@/components/ui/textarea";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { LogOut, FileText, Loader2, Upload, Link, User } from "lucide-react";

const API = "/api";

export default function ContentStrategistDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [briefs, setBriefs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showScript, setShowScript] = useState(false);
  const [showDeliver, setShowDeliver] = useState(false);
  const [selected, setSelected] = useState(null);
  const [script, setScript] = useState("");
  const [deliveryLink, setDeliveryLink] = useState("");

  const fetchData = useCallback(async () => {
    try {
      const { data } = await axios.get(`${API}/content-briefs`);
      setBriefs(data.briefs);
    } catch (err) { console.error(err); }
    setLoading(false);
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const handleScript = async () => {
    if (!script || !selected) return toast.error("Write the script");
    try { await axios.put(`${API}/content-briefs/${selected.id}`, { script, status: "scripted" }); toast.success("Script submitted!"); setShowScript(false); setScript(""); fetchData(); } catch { toast.error("Failed"); }
  };

  const handleDeliver = async () => {
    if (!deliveryLink || !selected) return toast.error("Add delivery link");
    try { await axios.put(`${API}/content-briefs/${selected.id}`, { delivery_link: deliveryLink, status: "completed" }); toast.success("Delivered!"); setShowDeliver(false); setDeliveryLink(""); fetchData(); } catch { toast.error("Failed"); }
  };

  const forwardToProduction = async (brief) => {
    try { await axios.put(`${API}/content-briefs/${brief.id}`, { status: "in_production" }); toast.success("Forwarded to production!"); fetchData(); } catch { toast.error("Failed"); }
  };

  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const pending = briefs.filter(b => b.status === "pending");
  const scripted = briefs.filter(b => b.status === "scripted");
  const inProduction = briefs.filter(b => b.status === "in_production");
  const completed = briefs.filter(b => b.status === "completed");

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="content-strategist-dashboard">
      <div className="sticky top-0 z-40 backdrop-blur-xl bg-[#F9F8F6]/80 border-b border-[#E5E3DB]">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div><h1 className="font-heading text-2xl font-medium text-[#2C3531]">Celesta <span className="text-[#3B5249] font-semibold">Glow</span></h1><p className="text-xs text-[#59615D] uppercase tracking-[0.15em]">Content Strategist - {user.name}</p></div>
          <Button variant="outline" onClick={logout} className="rounded-full border-[#E5E3DB]" data-testid="logout-btn"><LogOut className="w-4 h-4 mr-2"/>Logout</Button>
        </div>
      </div>
      <div className="max-w-7xl mx-auto px-6 py-6">
        {/* Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5 hover:shadow-md transition-all"><p className="font-heading text-2xl font-semibold text-[#D4A373]">{pending.length}</p><p className="text-xs text-[#59615D] uppercase mt-1">Pending Briefs</p></div>
          <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5 hover:shadow-md transition-all"><p className="font-heading text-2xl font-semibold text-[#3B5249]">{scripted.length}</p><p className="text-xs text-[#59615D] uppercase mt-1">Scripted</p></div>
          <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5 hover:shadow-md transition-all"><p className="font-heading text-2xl font-semibold text-[#A66E4E]">{inProduction.length}</p><p className="text-xs text-[#59615D] uppercase mt-1">In Production</p></div>
          <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5 hover:shadow-md transition-all"><p className="font-heading text-2xl font-semibold text-[#6B8E6B]">{completed.length}</p><p className="text-xs text-[#59615D] uppercase mt-1">Completed</p></div>
        </div>

        <Tabs defaultValue="pending" className="space-y-6">
          <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1 h-auto">
            {[{v:"pending",l:`Pending (${pending.length})`},{v:"scripted",l:`Scripted (${scripted.length})`},{v:"production",l:`Production (${inProduction.length})`},{v:"completed",l:`Done (${completed.length})`}].map(t=>(
              <TabsTrigger key={t.v} value={t.v} className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-4" data-testid={`tab-${t.v}`}>{t.l}</TabsTrigger>
            ))}
          </TabsList>

          {/* Pending - Write Script */}
          <TabsContent value="pending" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">Pending Briefs - Write Scripts</h3>
            {pending.length===0?<p className="text-center py-8 text-[#59615D]">No pending briefs</p>:
            <div className="space-y-4">{pending.map(b=>(<div key={b.id} className="border border-[#E5E3DB] rounded-xl p-4" data-testid={`brief-${b.id}`}>
              <div className="flex justify-between items-start mb-2"><div><p className="font-heading font-medium">{b.title}</p><p className="text-xs text-[#A66E4E]">{b.pillar_name} | {b.content_type}</p></div><Badge className="bg-yellow-100 text-yellow-800 text-[10px]">PENDING</Badge></div>
              <p className="text-sm text-[#59615D] mt-1">{b.description}</p>
              {b.due_date&&<p className="text-xs text-[#B75D69] mt-1">Due: {b.due_date}</p>}
              <Button size="sm" className="mt-3 rounded-full bg-[#3B5249] text-white" onClick={()=>{setSelected(b);setShowScript(true);}} data-testid={`write-script-${b.id}`}><FileText className="w-3 h-3 mr-1"/>Write Script</Button>
            </div>))}</div>}
          </div></TabsContent>

          {/* Scripted - Forward to Production */}
          <TabsContent value="scripted" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">Scripted - Forward to Production</h3>
            {scripted.length===0?<p className="text-center py-8 text-[#59615D]">No scripted briefs</p>:
            <div className="space-y-4">{scripted.map(b=>(<div key={b.id} className="border border-[#E5E3DB] rounded-xl p-4" data-testid={`scripted-${b.id}`}>
              <div className="flex justify-between"><p className="font-heading font-medium">{b.title}</p><Badge className="bg-blue-100 text-blue-800 text-[10px]">SCRIPTED</Badge></div>
              <p className="text-xs text-[#A66E4E]">{b.content_type}</p>
              <div className="bg-[#F9F8F6] rounded-lg p-2 mt-2"><p className="text-xs font-medium">Script:</p><p className="text-xs whitespace-pre-wrap">{b.script}</p></div>
              <Button size="sm" className="mt-3 rounded-full bg-[#A66E4E] text-white" onClick={()=>forwardToProduction(b)} data-testid={`forward-${b.id}`}><Upload className="w-3 h-3 mr-1"/>Forward to Production</Button>
            </div>))}</div>}
          </div></TabsContent>

          {/* In Production - Upload Deliverable */}
          <TabsContent value="production" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">In Production - Upload Deliverables</h3>
            {inProduction.length===0?<p className="text-center py-8 text-[#59615D]">Nothing in production</p>:
            <div className="space-y-4">{inProduction.map(b=>(<div key={b.id} className="border border-[#E5E3DB] rounded-xl p-4" data-testid={`production-${b.id}`}>
              <div className="flex justify-between"><p className="font-heading font-medium">{b.title}</p><Badge className="bg-purple-100 text-purple-800 text-[10px]">IN PRODUCTION</Badge></div>
              <p className="text-xs text-[#A66E4E]">{b.content_type} | Due: {b.due_date}</p>
              <Button size="sm" className="mt-3 rounded-full bg-[#3B5249] text-white" onClick={()=>{setSelected(b);setShowDeliver(true);}} data-testid={`deliver-${b.id}`}><Link className="w-3 h-3 mr-1"/>Upload Link</Button>
            </div>))}</div>}
          </div></TabsContent>

          {/* Completed */}
          <TabsContent value="completed" className="animate-fade-in"><div className="bg-white rounded-2xl border border-[#E5E3DB] p-5"><h3 className="font-heading text-lg font-medium mb-4">Completed</h3>
            {completed.length===0?<p className="text-center py-8 text-[#59615D]">No completed content</p>:
            <div className="space-y-3">{completed.map(b=>(<div key={b.id} className="border border-[#E5E3DB] rounded-xl p-4" data-testid={`completed-${b.id}`}>
              <div className="flex justify-between"><p className="font-heading font-medium">{b.title}</p><Badge className="bg-green-100 text-green-800 text-[10px]">COMPLETED</Badge></div>
              <p className="text-xs text-[#A66E4E]">{b.content_type} | {b.pillar_name}</p>
              {b.delivery_link&&<a href={b.delivery_link} target="_blank" rel="noreferrer" className="text-xs text-[#3B5249] underline mt-1 inline-flex items-center"><Link className="w-3 h-3 mr-1"/>View</a>}
            </div>))}</div>}
          </div></TabsContent>
        </Tabs>
      </div>

      {/* Write Script Dialog */}
      <Dialog open={showScript} onOpenChange={setShowScript}><DialogContent className="rounded-2xl" data-testid="write-script-dialog"><DialogHeader><DialogTitle className="font-heading">Write Script - {selected?.title}</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div className="bg-[#F9F8F6] rounded-xl p-3"><p className="text-xs font-medium">Brief:</p><p className="text-xs text-[#59615D]">{selected?.description}</p><p className="text-xs text-[#A66E4E] mt-1">{selected?.content_type} | {selected?.pillar_name}</p></div>
          <Textarea value={script} onChange={e=>setScript(e.target.value)} placeholder="Write the script here..." className="rounded-xl min-h-[150px]" data-testid="script-input"/>
          <Button onClick={handleScript} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-script-btn">Submit Script</Button>
        </div>
      </DialogContent></Dialog>

      {/* Deliver Dialog */}
      <Dialog open={showDeliver} onOpenChange={setShowDeliver}><DialogContent className="rounded-2xl" data-testid="deliver-dialog"><DialogHeader><DialogTitle className="font-heading">Upload Deliverable - {selected?.title}</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <Input placeholder="Delivery Link (Google Drive, Dropbox, etc.)" value={deliveryLink} onChange={e=>setDeliveryLink(e.target.value)} className="rounded-xl" data-testid="delivery-link-input"/>
          <Button onClick={handleDeliver} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-delivery-btn">Mark as Delivered</Button>
        </div>
      </DialogContent></Dialog>
    </div>
  );
}
