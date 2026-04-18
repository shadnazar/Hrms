import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { LogOut, Loader2, Video, Link, Film, Upload } from "lucide-react";
import RoleGuidelines from "../components/RoleGuidelines";

const API = "/api";

export default function VideographerDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [briefs, setBriefs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showUpload, setShowUpload] = useState(false);
  const [selected, setSelected] = useState(null);
  const [uploadLink, setUploadLink] = useState("");

  const fetchData = useCallback(async () => {
    try { const { data } = await axios.get(`${API}/production/my-briefs`); setBriefs(data.briefs); }
    catch (err) { console.error(err); }
    setLoading(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const handleUpload = async () => {
    if (!uploadLink || !selected) return toast.error("Add a link");
    try {
      await axios.put(`${API}/production/briefs/${selected.id}/upload-link`, {
        raw_footage_link: uploadLink, status: selected.status === "in_production" ? "footage_ready" : selected.status
      });
      toast.success("Link uploaded!"); setShowUpload(false); setUploadLink(""); fetchData();
    } catch { toast.error("Failed"); }
  };

  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const pending = briefs.filter(b => ["in_production","scripted"].includes(b.status));
  const done = briefs.filter(b => ["footage_ready","completed"].includes(b.status));

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="videographer-dashboard">
      <div className="max-w-lg mx-auto sm:max-w-4xl">
        <div className="bg-[#3B5249] text-white px-4 sm:px-6 py-5 sm:rounded-b-3xl">
          <div className="flex items-center justify-between">
            <div><p className="text-[10px] uppercase tracking-[0.2em] text-white/70">Videographer</p><h2 className="font-heading text-lg font-medium">{user.name}</h2></div>
            <Button variant="ghost" size="icon" onClick={logout} className="text-white hover:bg-white/20 rounded-full" data-testid="logout-btn"><LogOut className="w-4 h-4"/></Button>
          </div>
        </div>
        <div className="px-4 sm:px-6 py-4">
          <RoleGuidelines role="videographer" />
          <div className="grid grid-cols-2 gap-3 mb-6">
            <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 text-center"><p className="font-heading text-2xl font-semibold text-[#D4A373]">{pending.length}</p><p className="text-[10px] text-[#59615D] uppercase">Pending Shoots</p></div>
            <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 text-center"><p className="font-heading text-2xl font-semibold text-[#6B8E6B]">{done.length}</p><p className="text-[10px] text-[#59615D] uppercase">Completed</p></div>
          </div>

          <h3 className="font-heading text-base font-medium mb-3">Assigned Shoots</h3>
          {pending.length === 0 ? <p className="text-center py-8 text-[#59615D] text-sm">No pending shoots</p> :
          <div className="space-y-3 mb-6">{pending.map(b => (
            <div key={b.id} className="bg-white rounded-xl border border-[#E5E3DB] p-4" data-testid={`brief-${b.id}`}>
              <div className="flex justify-between items-start">
                <div><p className="font-heading font-medium text-sm">{b.title}</p>
                  <p className="text-xs text-[#A66E4E]">{b.content_type} | {b.pillar_name}</p>
                  <Badge className="bg-yellow-100 text-yellow-800 text-[9px] mt-1">{b.status?.replace(/_/g," ").toUpperCase()}</Badge>
                </div>
              </div>
              {b.script && <div className="bg-[#F9F8F6] rounded-lg p-2 mt-2"><p className="text-[10px] font-medium">Script:</p><p className="text-xs line-clamp-3">{b.script}</p></div>}
              {b.production_notes && <p className="text-xs text-[#59615D] mt-1 italic">Notes: {b.production_notes}</p>}
              <Button size="sm" className="mt-3 rounded-full bg-[#3B5249] text-white text-xs" onClick={() => { setSelected(b); setUploadLink(b.raw_footage_link || ""); setShowUpload(true); }} data-testid={`upload-${b.id}`}><Upload className="w-3 h-3 mr-1"/>Upload Footage Link</Button>
            </div>
          ))}</div>}

          {done.length > 0 && <><h3 className="font-heading text-base font-medium mb-3">Completed</h3>
          <div className="space-y-2 pb-20">{done.map(b => (
            <div key={b.id} className="bg-white rounded-xl border border-[#E5E3DB] p-3">
              <div className="flex justify-between"><p className="font-medium text-sm">{b.title}</p><Badge className="bg-green-100 text-green-800 text-[9px]">DONE</Badge></div>
              {b.raw_footage_link && <a href={b.raw_footage_link} target="_blank" rel="noreferrer" className="text-xs text-[#3B5249] underline mt-1 inline-flex items-center"><Link className="w-3 h-3 mr-1"/>Footage</a>}
            </div>
          ))}</div></>}
        </div>
      </div>

      <Dialog open={showUpload} onOpenChange={setShowUpload}><DialogContent className="rounded-2xl" data-testid="upload-dialog"><DialogHeader><DialogTitle className="font-heading">Upload Footage Link</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div className="bg-[#F9F8F6] rounded-xl p-3 text-xs"><p className="font-medium">{selected?.title}</p><p className="text-[#59615D]">{selected?.content_type}</p></div>
          <div><Label className="text-xs font-medium">Drive / YouTube Link</Label><Input value={uploadLink} onChange={e => setUploadLink(e.target.value)} placeholder="https://drive.google.com/..." className="rounded-xl" data-testid="footage-link-input"/></div>
          <Button onClick={handleUpload} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-footage-btn">Upload & Notify</Button>
        </div>
      </DialogContent></Dialog>
    </div>
  );
}
