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
import { LogOut, Users, Phone, UserPlus, Plus, Loader2, MessageSquare, Package, Calendar, TrendingUp, User } from "lucide-react";

const API = "/api";

export default function InHouseTelecallerDashboard() {
  const navigate = useNavigate();
  const userObj = JSON.parse(localStorage.getItem("user") || "{}");
  const [influencers, setInfluencers] = useState([]);
  const [infStats, setInfStats] = useState({});
  const [loading, setLoading] = useState(true);
  const [showAdd, setShowAdd] = useState(false);
  const [showContact, setShowContact] = useState(false);
  const [showProductReq, setShowProductReq] = useState(false);
  const [showProfile, setShowProfile] = useState(false);
  const [selected, setSelected] = useState(null);
  const [profile, setProfile] = useState({ earnings: {} });
  const [addForm, setAddForm] = useState({ name: "", platform: "instagram", followers: 0, phone: "", email: "", remuneration: 0 });
  const [contactForm, setContactForm] = useState({ type: "call", notes: "", follow_up_date: "" });
  const [productReqForm, setProductReqForm] = useState({ product_name: "", quantity: 1 });

  const fetchData = useCallback(async () => {
    try {
      const [i, s, p] = await Promise.all([axios.get(`${API}/influencers`), axios.get(`${API}/influencer-stats`), axios.get(`${API}/profile`)]);
      setInfluencers(i.data.influencers); setInfStats(s.data.stats); setProfile(p.data);
    } catch (err) { console.error(err); }
    setLoading(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const handleAdd = async () => { if (!addForm.name) return toast.error("Name required"); try { await axios.post(`${API}/influencers`, {...addForm,followers:Number(addForm.followers),remuneration:Number(addForm.remuneration)}); toast.success("Added"); setShowAdd(false); setAddForm({name:"",platform:"instagram",followers:0,phone:"",email:"",remuneration:0}); fetchData(); } catch { toast.error("Failed"); } };
  const handleContactLog = async () => { if (!contactForm.notes) return toast.error("Add notes"); try { await axios.put(`${API}/influencers/${selected.id}`, { status: contactForm.follow_up_date ? "follow_up" : "contacted", contact_log: { type: contactForm.type, notes: contactForm.notes, follow_up_date: contactForm.follow_up_date } }); toast.success("Logged!"); setShowContact(false); setContactForm({type:"call",notes:"",follow_up_date:""}); fetchData(); } catch { toast.error("Failed"); } };
  const handleProductReq = async () => { if (!productReqForm.product_name) return toast.error("Product required"); try { await axios.put(`${API}/influencers/${selected.id}`, { product_request: { product_name: productReqForm.product_name, quantity: Number(productReqForm.quantity) } }); toast.success("Product requested! SM Manager will dispatch."); setShowProductReq(false); setProductReqForm({product_name:"",quantity:1}); fetchData(); } catch { toast.error("Failed"); } };
  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const today = new Date().toISOString().split("T")[0];
  const todayFollowups = influencers.filter(i => i.contact_logs?.some(cl => cl.follow_up_date === today));

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="inhouse-telecaller-dashboard">
      <div className="max-w-md mx-auto">
        <div className="bg-[#3B5249] text-white px-5 py-5 rounded-b-3xl">
          <div className="flex items-center justify-between mb-4">
            <div><p className="text-xs uppercase tracking-[0.2em] text-white/70">Influencer Outreach</p><h2 className="font-heading text-xl font-medium">{userObj.name}</h2></div>
            <div className="flex gap-2">
              <Button variant="ghost" size="icon" onClick={()=>setShowProfile(true)} className="text-white hover:bg-white/20 rounded-full" data-testid="profile-btn"><User className="w-5 h-5"/></Button>
              <Button variant="ghost" size="icon" onClick={logout} className="text-white hover:bg-white/20 rounded-full" data-testid="logout-btn"><LogOut className="w-5 h-5"/></Button>
            </div>
          </div>
          <div className="grid grid-cols-4 gap-2">
            {[{l:"Total",v:infStats.total_influencers||0,i:Users},{l:"Today",v:infStats.today_contacted||0,i:Phone},{l:"Follow-ups",v:infStats.pending_followups||0,i:Calendar},{l:"Sent",v:infStats.products_sent||0,i:Package}].map((s,i)=>(
              <div key={i} className="bg-white/15 rounded-xl p-3 text-center backdrop-blur-sm"><s.i className="w-4 h-4 mx-auto mb-1 text-white/80"/><p className="text-lg font-bold">{s.v}</p><p className="text-[10px] text-white/70 uppercase">{s.l}</p></div>
            ))}
          </div>
        </div>

        {/* Today's Follow-ups */}
        {todayFollowups.length > 0 && (
          <div className="mx-4 mt-4 bg-[#D4A373]/10 border border-[#D4A373]/30 rounded-2xl p-4">
            <p className="text-xs font-medium text-[#D4A373] uppercase mb-2">Today's Follow-ups ({todayFollowups.length})</p>
            {todayFollowups.map(i => (
              <div key={i.id} className="flex justify-between items-center py-1">
                <p className="text-sm font-medium">{i.name}</p>
                <Button size="sm" variant="outline" className="rounded-full text-xs" onClick={()=>{setSelected(i);setShowContact(true);}} data-testid={`followup-${i.id}`}><Phone className="w-3 h-3 mr-1"/>Call</Button>
              </div>
            ))}
          </div>
        )}

        {/* Influencer List */}
        <div className="px-4 py-4 space-y-3 pb-24">
          <h3 className="font-heading text-base font-medium">My Influencers ({influencers.length})</h3>
          {influencers.map(inf => (
            <div key={inf.id} className="bg-white rounded-2xl border border-[#E5E3DB] p-4 hover:shadow-md transition-all" data-testid={`influencer-${inf.id}`}>
              <div className="flex justify-between items-start mb-2">
                <div><p className="font-heading font-medium">{inf.name}</p><p className="text-xs text-[#59615D]">{inf.platform} | {inf.followers} followers</p></div>
                <Badge className={`text-[10px] ${inf.status==="product_sent"?"bg-green-100 text-green-800":inf.status==="follow_up"?"bg-yellow-100 text-yellow-800":inf.status==="contacted"?"bg-blue-100 text-blue-800":"bg-gray-100"}`}>{inf.status}</Badge>
              </div>
              <p className="text-xs text-[#59615D]">{inf.phone} | {inf.email}</p>
              {inf.contact_logs?.length > 0 && (
                <div className="mt-2 bg-[#F9F8F6] rounded-lg p-2">
                  <p className="text-[10px] font-medium text-[#59615D]">Last Contact:</p>
                  <p className="text-xs">{inf.contact_logs[inf.contact_logs.length-1].notes}</p>
                </div>
              )}
              <div className="flex gap-2 mt-3">
                <Button size="sm" variant="outline" className="rounded-full text-xs flex-1" onClick={()=>{setSelected(inf);setShowContact(true);}} data-testid={`contact-${inf.id}`}><MessageSquare className="w-3 h-3 mr-1"/>Log Contact</Button>
                <Button size="sm" className="rounded-full text-xs bg-[#A66E4E] text-white flex-1" onClick={()=>{setSelected(inf);setShowProductReq(true);}} data-testid={`product-req-${inf.id}`}><Package className="w-3 h-3 mr-1"/>Product</Button>
              </div>
            </div>
          ))}
        </div>

        {/* FAB */}
        <div className="fixed bottom-6 right-1/2 translate-x-[calc(50%+6rem)]">
          <button onClick={()=>setShowAdd(true)} className="w-14 h-14 rounded-full bg-[#3B5249] text-white shadow-xl flex items-center justify-center hover:scale-110 transition-all" data-testid="add-influencer-fab"><UserPlus className="w-6 h-6"/></button>
        </div>

        {/* Add Influencer */}
        <Dialog open={showAdd} onOpenChange={setShowAdd}><DialogContent className="max-w-sm rounded-2xl" data-testid="add-influencer-dialog"><DialogHeader><DialogTitle className="font-heading">Add Influencer</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <Input placeholder="Name" value={addForm.name} onChange={e=>setAddForm(f=>({...f,name:e.target.value}))} className="rounded-xl" data-testid="inf-name-input"/>
            <Select value={addForm.platform} onValueChange={v=>setAddForm(f=>({...f,platform:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="instagram">Instagram</SelectItem><SelectItem value="youtube">YouTube</SelectItem><SelectItem value="facebook">Facebook</SelectItem><SelectItem value="tiktok">TikTok</SelectItem></SelectContent></Select>
            <Input type="number" placeholder="Followers" value={addForm.followers} onChange={e=>setAddForm(f=>({...f,followers:e.target.value}))} className="rounded-xl"/>
            <Input placeholder="Phone" value={addForm.phone} onChange={e=>setAddForm(f=>({...f,phone:e.target.value}))} className="rounded-xl"/>
            <Input placeholder="Email" value={addForm.email} onChange={e=>setAddForm(f=>({...f,email:e.target.value}))} className="rounded-xl"/>
            <Input type="number" placeholder="Remuneration (Rs.)" value={addForm.remuneration} onChange={e=>setAddForm(f=>({...f,remuneration:e.target.value}))} className="rounded-xl"/>
            <Button onClick={handleAdd} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-inf-btn">Add Influencer</Button>
          </div>
        </DialogContent></Dialog>
        {/* Contact Log */}
        <Dialog open={showContact} onOpenChange={setShowContact}><DialogContent className="max-w-sm rounded-2xl" data-testid="contact-log-dialog"><DialogHeader><DialogTitle className="font-heading">Log Contact - {selected?.name}</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <Select value={contactForm.type} onValueChange={v=>setContactForm(f=>({...f,type:v}))}><SelectTrigger className="rounded-xl"><SelectValue/></SelectTrigger><SelectContent><SelectItem value="call">Call</SelectItem><SelectItem value="text">Text/SMS</SelectItem><SelectItem value="dm">DM</SelectItem><SelectItem value="email">Email</SelectItem></SelectContent></Select>
            <Textarea placeholder="Notes - what was discussed..." value={contactForm.notes} onChange={e=>setContactForm(f=>({...f,notes:e.target.value}))} className="rounded-xl" data-testid="contact-notes-input"/>
            <div><Label className="text-xs">Follow-up Date</Label><Input type="date" value={contactForm.follow_up_date} onChange={e=>setContactForm(f=>({...f,follow_up_date:e.target.value}))} className="rounded-xl"/></div>
            <Button onClick={handleContactLog} className="w-full rounded-full bg-[#3B5249] text-white" data-testid="submit-contact-log-btn">Save</Button>
          </div>
        </DialogContent></Dialog>
        {/* Product Request */}
        <Dialog open={showProductReq} onOpenChange={setShowProductReq}><DialogContent className="max-w-sm rounded-2xl" data-testid="product-request-dialog"><DialogHeader><DialogTitle className="font-heading">Product Request - {selected?.name}</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <Input placeholder="Product Name" value={productReqForm.product_name} onChange={e=>setProductReqForm(f=>({...f,product_name:e.target.value}))} className="rounded-xl" data-testid="product-name-input"/>
            <Input type="number" placeholder="Quantity" value={productReqForm.quantity} onChange={e=>setProductReqForm(f=>({...f,quantity:e.target.value}))} className="rounded-xl"/>
            <p className="text-xs text-[#59615D]">This request will be sent to the Social Media Manager for dispatch.</p>
            <Button onClick={handleProductReq} className="w-full rounded-full bg-[#A66E4E] text-white" data-testid="submit-product-req-btn">Request Product</Button>
          </div>
        </DialogContent></Dialog>
        {/* Profile */}
        <Dialog open={showProfile} onOpenChange={setShowProfile}><DialogContent className="max-w-sm rounded-2xl"><DialogHeader><DialogTitle className="font-heading">My Profile</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <div className="bg-[#F9F8F6] rounded-xl p-4 text-center"><p className="font-heading text-lg font-semibold">{userObj.name}</p><p className="text-xs text-[#59615D]">{userObj.email}</p><Badge className="mt-1 bg-[#3B5249] text-white text-[10px]">In-House Telecaller</Badge></div>
            <div className="grid grid-cols-2 gap-3">
              <div className="bg-white border border-[#E5E3DB] rounded-xl p-3 text-center"><p className="text-xs text-[#59615D]">Total Contacted</p><p className="font-heading font-semibold">{infStats.total_influencers||0}</p></div>
              <div className="bg-white border border-[#E5E3DB] rounded-xl p-3 text-center"><p className="text-xs text-[#59615D]">Products Sent</p><p className="font-heading font-semibold">{infStats.products_sent||0}</p></div>
            </div>
          </div>
        </DialogContent></Dialog>
      </div>
    </div>
  );
}
