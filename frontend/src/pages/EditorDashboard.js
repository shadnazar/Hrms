import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { LogOut, Loader2, Film, Link, Upload } from "lucide-react";
import RoleGuidelines from "../components/RoleGuidelines";

const API = "/api";
const PRIORITY_COLORS = { P1: "bg-red-100 text-red-800", P2: "bg-yellow-100 text-yellow-800", P3: "bg-green-100 text-green-800" };

export default function EditorDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [briefs, setBriefs] = useState([]);
  const [contentTasks, setContentTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showUpload, setShowUpload] = useState(false);
  const [selectedBrief, setSelectedBrief] = useState(null);
  const [editedLink, setEditedLink] = useState("");

  const fetchData = useCallback(async () => {
    try {
      const [b, ct] = await Promise.all([
        axios.get(`${API}/content-briefs/assigned`).catch(() => ({ data: { briefs: [] } })),
        axios.get(`${API}/content/my-tasks`).catch(() => ({ data: { tasks: [] } }))
      ]);
      setBriefs(b.data.briefs || []);
      setContentTasks(ct.data.tasks || []);
    } catch (err) { console.error(err); }
    setLoading(false);
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const uploadLink = async () => {
    if (!selectedBrief || !editedLink) return toast.error("Enter edited video link");
    try {
      if (selectedBrief.id?.startsWith("scr-")) {
        await axios.put(`${API}/content/scripts/${selectedBrief.id}`, { edited_link: editedLink, edit_status: "uploaded" });
      } else {
        await axios.put(`${API}/content-briefs/${selectedBrief.id}/edited`, { edited_link: editedLink });
      }
      toast.success("Edited video uploaded!"); setShowUpload(false); setEditedLink(""); fetchData();
    } catch (e) { toast.error(e.response?.data?.detail || "Failed"); }
  };

  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const allTasks = [...briefs, ...contentTasks];
  const pending = allTasks.filter(t => (t.edit_status || t.status) === 'assigned' || (t.edit_status || t.status) === 'pending');
  const completed = allTasks.filter(t => (t.edit_status || t.status) === 'uploaded' || (t.edit_status || t.status) === 'completed');

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="editor-dashboard">
      <div className="sticky top-0 z-40 backdrop-blur-xl bg-[#F9F8F6]/80 border-b border-[#E5E3DB]">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div><h1 className="font-heading text-xl font-medium text-[#2C3531]">Celesta <span className="text-[#3B5249] font-semibold">Glow</span></h1><p className="text-xs text-[#59615D] uppercase tracking-[0.15em]">Editor - {user.name}</p></div>
          <Button variant="outline" onClick={logout} className="rounded-full border-[#E5E3DB] text-sm"><LogOut className="w-4 h-4 mr-1" />Logout</Button>
        </div>
      </div>
      <div className="max-w-4xl mx-auto px-4 sm:px-6 py-4">
        <RoleGuidelines role="editor" />
        <div className="grid grid-cols-3 gap-3 mb-6">
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 text-center"><Film className="w-5 h-5 mx-auto mb-1 text-[#D4A373]" /><p className="font-heading text-xl font-bold">{pending.length}</p><p className="text-[10px] text-[#59615D] uppercase">Pending Edits</p></div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 text-center"><Upload className="w-5 h-5 mx-auto mb-1 text-[#6B8E6B]" /><p className="font-heading text-xl font-bold">{completed.length}</p><p className="text-[10px] text-[#59615D] uppercase">Uploaded</p></div>
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 text-center"><Film className="w-5 h-5 mx-auto mb-1 text-[#3B5249]" /><p className="font-heading text-xl font-bold">{allTasks.length}</p><p className="text-[10px] text-[#59615D] uppercase">Total</p></div>
        </div>

        <Tabs defaultValue="pending" className="space-y-4">
          <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1"><TabsTrigger value="pending" className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white">Pending ({pending.length})</TabsTrigger><TabsTrigger value="completed" className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white">Completed ({completed.length})</TabsTrigger></TabsList>
          {["pending", "completed"].map(tab => (
            <TabsContent key={tab} value={tab}>
              {(tab === "pending" ? pending : completed).length === 0 ? <p className="text-center py-8 text-[#59615D] text-sm">{tab === "pending" ? "No pending edits" : "No completed edits"}</p> :
                <div className="space-y-3">{(tab === "pending" ? pending : completed).map(t => (
                  <div key={t.id} className="bg-white rounded-xl border border-[#E5E3DB] p-4">
                    <div className="flex justify-between items-start">
                      <div>
                        <div className="flex items-center gap-2 mb-1"><p className="font-heading font-medium text-sm">{t.title || t.name}</p>{t.priority && <Badge className={`text-[8px] ${PRIORITY_COLORS[t.priority]}`}>{t.priority}</Badge>}</div>
                        {t.pillar_title && <p className="text-[10px] text-[#A66E4E]">Pillar: {t.pillar_title}</p>}
                        {t.script_text && <p className="text-xs text-[#59615D] mt-1 line-clamp-3">{t.script_text}</p>}
                        {t.video_link && <a href={t.video_link} target="_blank" rel="noreferrer" className="text-xs text-[#3B5249] underline flex items-center gap-1 mt-1"><Link className="w-3 h-3" />Raw Video</a>}
                        {t.edited_link && <a href={t.edited_link} target="_blank" rel="noreferrer" className="text-xs text-[#6B8E6B] underline flex items-center gap-1 mt-1"><Link className="w-3 h-3" />Edited Video</a>}
                      </div>
                      {tab === "pending" && <Button size="sm" className="rounded-full bg-[#3B5249] text-white text-[10px]" onClick={() => { setSelectedBrief(t); setEditedLink(""); setShowUpload(true); }}><Upload className="w-3 h-3 mr-1" />Upload</Button>}
                    </div>
                  </div>
                ))}</div>}
            </TabsContent>
          ))}
        </Tabs>
      </div>

      <Dialog open={showUpload} onOpenChange={setShowUpload}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Upload Edited Video</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <p className="text-sm font-medium">{selectedBrief?.title || selectedBrief?.name}</p>
          <div><Label className="text-xs">Edited Video Link</Label><Input value={editedLink} onChange={e => setEditedLink(e.target.value)} placeholder="https://drive.google.com/..." className="rounded-xl" /></div>
          <Button onClick={uploadLink} className="w-full rounded-full bg-[#3B5249] text-white">Upload</Button>
        </div>
      </DialogContent></Dialog>
    </div>
  );
}
