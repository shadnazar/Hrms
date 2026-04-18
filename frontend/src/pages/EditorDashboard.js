import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { LogOut, Loader2, Film, Link, Upload } from "lucide-react";
import RoleGuidelines from "../components/RoleGuidelines";

const API = "/api";

export default function EditorDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [briefs, setBriefs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showUpload, setShowUpload] = useState(false);
  const [selected, setSelected] = useState(null);
  const [editedLink, setEditedLink] = useState("");

  const fetchData = useCallback(async () => {
    try { const { data } = await axios.get(`${API}/production/my-briefs`); setBriefs(data.briefs); }
    catch (err) { console.error(err); }
    setLoading(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const handleUpload = async () => {
    if (!editedLink || !selected) return toast.error("Add edited video link");
    try {
      await axios.put(`${API}/production/briefs/${selected.id}/upload-link`, { edited_link: editedLink, delivery_link: editedLink, status: "completed" });
      toast.success("Edited video submitted!"); setShowUpload(false); setEditedLink(""); fetchData();
    } catch { toast.error("Failed"); }
  };

  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const pending = briefs.filter(b => ["footage_ready","in_production","scripted"].includes(b.status));
  const done = briefs.filter(b => b.status === "completed");

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="editor-dashboard">
      <div className="max-w-lg mx-auto sm:max-w-4xl">
        <div className="bg-[#A66E4E] text-white px-4 sm:px-6 py-5 sm:rounded-b-3xl">
          <div className="flex items-center justify-between">
            <div><p className="text-[10px] uppercase tracking-[0.2em] text-white/70">Video Editor</p><h2 className="font-heading text-lg font-medium">{user.name}</h2></div>
            <Button variant="ghost" size="icon" onClick={logout} className="text-white hover:bg-white/20 rounded-full" data-testid="logout-btn"><LogOut className="w-4 h-4"/></Button>
          </div>
        </div>
        <div className="px-4 sm:px-6 py-4">
          <RoleGuidelines role="editor" />
          <div className="grid grid-cols-2 gap-3 mb-6">
            <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 text-center"><p className="font-heading text-2xl font-semibold text-[#D4A373]">{pending.length}</p><p className="text-[10px] text-[#59615D] uppercase">To Edit</p></div>
            <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 text-center"><p className="font-heading text-2xl font-semibold text-[#6B8E6B]">{done.length}</p><p className="text-[10px] text-[#59615D] uppercase">Completed</p></div>
          </div>

          <h3 className="font-heading text-base font-medium mb-3">Pending Edits</h3>
          {pending.length === 0 ? <p className="text-center py-8 text-[#59615D] text-sm">No pending edits</p> :
          <div className="space-y-3 mb-6">{pending.map(b => (
            <div key={b.id} className="bg-white rounded-xl border border-[#E5E3DB] p-4" data-testid={`brief-${b.id}`}>
              <p className="font-heading font-medium text-sm">{b.title}</p>
              <p className="text-xs text-[#A66E4E]">{b.content_type}</p>
              <Badge className="bg-purple-100 text-purple-800 text-[9px] mt-1">{b.status?.replace(/_/g," ").toUpperCase()}</Badge>
              {b.raw_footage_link && <a href={b.raw_footage_link} target="_blank" rel="noreferrer" className="text-xs text-[#3B5249] underline mt-2 flex items-center"><Link className="w-3 h-3 mr-1"/>Raw Footage</a>}
              {b.production_notes && <p className="text-xs text-[#59615D] mt-1 italic">{b.production_notes}</p>}
              <Button size="sm" className="mt-3 rounded-full bg-[#A66E4E] text-white text-xs" onClick={() => { setSelected(b); setEditedLink(b.edited_link || ""); setShowUpload(true); }}><Upload className="w-3 h-3 mr-1"/>Upload Edited Video</Button>
            </div>
          ))}</div>}

          {done.length > 0 && <><h3 className="font-heading text-base font-medium mb-3">Completed</h3>
          <div className="space-y-2 pb-20">{done.map(b => (
            <div key={b.id} className="bg-white rounded-xl border border-[#E5E3DB] p-3">
              <div className="flex justify-between"><p className="font-medium text-sm">{b.title}</p><Badge className="bg-green-100 text-green-800 text-[9px]">DONE</Badge></div>
              {b.edited_link && <a href={b.edited_link} target="_blank" rel="noreferrer" className="text-xs text-[#3B5249] underline mt-1 inline-flex items-center"><Film className="w-3 h-3 mr-1"/>Final Video</a>}
            </div>
          ))}</div></>}
        </div>
      </div>

      <Dialog open={showUpload} onOpenChange={setShowUpload}><DialogContent className="rounded-2xl"><DialogHeader><DialogTitle className="font-heading">Upload Edited Video</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div className="bg-[#F9F8F6] rounded-xl p-3 text-xs"><p className="font-medium">{selected?.title}</p></div>
          {selected?.raw_footage_link && <a href={selected.raw_footage_link} target="_blank" rel="noreferrer" className="text-xs text-[#3B5249] underline flex items-center"><Link className="w-3 h-3 mr-1"/>View Raw Footage</a>}
          <div><Label className="text-xs font-medium">Edited Video Link</Label><Input value={editedLink} onChange={e => setEditedLink(e.target.value)} placeholder="https://drive.google.com/..." className="rounded-xl"/></div>
          <Button onClick={handleUpload} className="w-full rounded-full bg-[#A66E4E] text-white">Submit & Mark Complete</Button>
        </div>
      </DialogContent></Dialog>
    </div>
  );
}
