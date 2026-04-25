import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { LogOut, Loader2, Package, Truck, Check, AlertTriangle, Search } from "lucide-react";
import AttendanceCheckIn from "../components/AttendanceCheckIn";

const API = "/api";
const MONTHS = [{v:"1",l:"Jan"},{v:"2",l:"Feb"},{v:"3",l:"Mar"},{v:"4",l:"Apr"},{v:"5",l:"May"},{v:"6",l:"Jun"},{v:"7",l:"Jul"},{v:"8",l:"Aug"},{v:"9",l:"Sep"},{v:"10",l:"Oct"},{v:"11",l:"Nov"},{v:"12",l:"Dec"}];

export default function InventoryManagerDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [orders, setOrders] = useState([]);
  const [stats, setStats] = useState({});
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [month, setMonth] = useState((new Date().getMonth()+1).toString());

  const fetchData = useCallback(async () => {
    try { const r = await axios.get(`${API}/inventory/orders`); setOrders(r.data.orders||[]); setStats(r.data.stats||{}); } catch {}
    setLoading(false);
  }, []);
  useEffect(() => { fetchData(); }, [fetchData]);

  const markShipped = async (oid) => { try { await axios.put(`${API}/inventory/orders/${oid}/ship`); toast.success("Shipped!"); fetchData(); } catch { toast.error("Failed"); } };
  const markDelivered = async (oid) => { try { await axios.put(`${API}/inventory/orders/${oid}/deliver`); toast.success("Delivered! Commission credited."); fetchData(); } catch { toast.error("Failed"); } };

  const logout = () => { localStorage.clear(); navigate("/login"); };
  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const filtered = orders.filter(o => {
    if (statusFilter !== "all" && o.status !== statusFilter) return false;
    if (month !== "all") { const m = o.created_at?.slice(5,7)?.replace(/^0/,""); if (m !== month) return false; }
    if (search) { const s = search.toLowerCase(); return (o.customer_name||"").toLowerCase().includes(s) || (o.id||"").toLowerCase().includes(s) || (o.customer_phone||"").includes(s); }
    return true;
  });

  const statuses = ["pending","confirmed","shipped","delivered"];

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="inventory-manager-dashboard">
      <div className="sticky top-0 z-40 backdrop-blur-xl bg-[#F9F8F6]/80 border-b border-[#E5E3DB]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div><h1 className="font-heading text-xl font-medium text-[#2C3531]">Celesta <span className="text-[#3B5249] font-semibold">Glow</span></h1><p className="text-xs text-[#59615D] uppercase tracking-[0.15em]">Inventory Manager - {user.name}</p></div>
          <div className="flex items-center gap-2"><AttendanceCheckIn /><Button variant="outline" onClick={logout} className="rounded-full border-[#E5E3DB] text-sm"><LogOut className="w-4 h-4 mr-1"/>Logout</Button></div>
        </div>
      </div>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6">
        {/* Stats */}
        <div className="grid grid-cols-2 md:grid-cols-6 gap-3 mb-6">
          <div className="bg-white rounded-xl border border-[#E5E3DB] p-4 text-center"><Package className="w-5 h-5 mx-auto mb-1 text-[#3B5249]"/><p className="font-heading text-xl font-bold">{stats.total||0}</p><p className="text-[9px] text-[#59615D] uppercase">Total Orders</p></div>
          <div className="bg-yellow-50 rounded-xl border border-yellow-200 p-4 text-center"><p className="font-heading text-xl font-bold text-yellow-700">{stats.pending||0}</p><p className="text-[9px] text-yellow-600 uppercase">Pending</p></div>
          <div className="bg-blue-50 rounded-xl border border-blue-200 p-4 text-center"><p className="font-heading text-xl font-bold text-blue-700">{stats.confirmed||0}</p><p className="text-[9px] text-blue-600 uppercase">Confirmed</p></div>
          <div className="bg-purple-50 rounded-xl border border-purple-200 p-4 text-center"><Truck className="w-5 h-5 mx-auto mb-1 text-purple-600"/><p className="font-heading text-xl font-bold text-purple-700">{stats.shipped||0}</p><p className="text-[9px] text-purple-600 uppercase">Shipped</p></div>
          <div className="bg-green-50 rounded-xl border border-green-200 p-4 text-center"><Check className="w-5 h-5 mx-auto mb-1 text-green-600"/><p className="font-heading text-xl font-bold text-green-700">{stats.delivered||0}</p><p className="text-[9px] text-green-600 uppercase">Delivered</p></div>
          <div className={`rounded-xl border p-4 text-center ${stats.not_shipped>0?'bg-red-50 border-red-200':'bg-[#F9F8F6] border-[#E5E3DB]'}`}><AlertTriangle className={`w-5 h-5 mx-auto mb-1 ${stats.not_shipped>0?'text-red-600':'text-[#59615D]'}`}/><p className={`font-heading text-xl font-bold ${stats.not_shipped>0?'text-red-700':''}`}>{stats.not_shipped||0}</p><p className="text-[9px] text-[#59615D] uppercase">Not Shipped</p></div>
        </div>

        {/* Filters */}
        <div className="flex gap-2 mb-4 flex-wrap items-center">
          <div className="relative flex-1 max-w-xs"><Search className="w-4 h-4 absolute left-3 top-2 text-[#59615D]"/><Input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search orders..." className="rounded-full pl-9 h-8 text-xs"/></div>
          <div className="flex gap-1">{["all",...statuses].map(s=>(<button key={s} onClick={()=>setStatusFilter(s)} className={`px-2.5 py-1 rounded-full text-[9px] font-medium capitalize ${statusFilter===s?"bg-[#3B5249] text-white":"bg-white border border-[#E5E3DB] text-[#59615D]"}`}>{s}</button>))}</div>
          <div className="flex gap-1">{MONTHS.map(m=>(<button key={m.v} onClick={()=>setMonth(m.v)} className={`px-2 py-0.5 rounded-full text-[9px] ${month===m.v?"bg-[#3B5249] text-white":"bg-white border border-[#E5E3DB] text-[#59615D]"}`}>{m.l}</button>))}<button onClick={()=>setMonth("all")} className={`px-2 py-0.5 rounded-full text-[9px] ${month==="all"?"bg-[#3B5249] text-white":"bg-white border border-[#E5E3DB] text-[#59615D]"}`}>All</button></div>
        </div>

        {/* Order Pipeline */}
        <Tabs defaultValue="pipeline" className="space-y-4">
          <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1">
            <TabsTrigger value="pipeline" className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white">Pipeline View</TabsTrigger>
            <TabsTrigger value="list" className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white">List View</TabsTrigger>
          </TabsList>

          {/* PIPELINE */}
          <TabsContent value="pipeline">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              {statuses.map(status => {
                const items = filtered.filter(o => o.status === status);
                const colors = {pending:"border-yellow-200 bg-yellow-50",confirmed:"border-blue-200 bg-blue-50",shipped:"border-purple-200 bg-purple-50",delivered:"border-green-200 bg-green-50"};
                return (
                  <div key={status} className={`rounded-xl border-2 p-3 ${colors[status]}`}>
                    <div className="flex justify-between items-center mb-3"><p className="text-xs font-bold uppercase">{status}</p><Badge variant="outline" className="text-[9px]">{items.length}</Badge></div>
                    <div className="space-y-2 max-h-96 overflow-y-auto">{items.map(o=>(
                      <div key={o.id} className="bg-white rounded-lg p-3 shadow-sm">
                        <p className="font-medium text-xs">{o.customer_name}</p>
                        <p className="text-[10px] text-[#59615D]">{o.customer_phone} | Rs.{o.total_amount}</p>
                        <p className="text-[9px] text-[#A66E4E]">{o.created_at?.slice(0,10)} | {o.payment_type?.toUpperCase()}</p>
                        <div className="flex gap-1 mt-2">
                          {status==="confirmed"&&<Button size="sm" className="rounded-full text-[9px] bg-purple-600 text-white h-6" onClick={()=>markShipped(o.id)}><Truck className="w-3 h-3 mr-1"/>Ship</Button>}
                          {status==="shipped"&&<Button size="sm" className="rounded-full text-[9px] bg-green-600 text-white h-6" onClick={()=>markDelivered(o.id)}><Check className="w-3 h-3 mr-1"/>Deliver</Button>}
                        </div>
                      </div>
                    ))}</div>
                  </div>
                );
              })}
            </div>
          </TabsContent>

          {/* LIST */}
          <TabsContent value="list">
            <div className="bg-white rounded-xl border border-[#E5E3DB] p-5">
              {filtered.length===0?<p className="text-center py-8 text-[#59615D] text-sm">No orders</p>:
              <div className="overflow-x-auto"><table className="w-full text-xs"><thead><tr className="border-b bg-[#F9F8F6]">{["Order","Customer","Phone","Amount","Type","Date","Status","Actions"].map(h=><th key={h} className="p-2 text-left text-[9px] uppercase text-[#59615D]">{h}</th>)}</tr></thead>
              <tbody>{filtered.map(o=>(
                <tr key={o.id} className="border-b border-[#E5E3DB] hover:bg-[#F9F8F6]"><td className="p-2">{o.id}</td><td className="p-2 font-medium">{o.customer_name}</td><td className="p-2">{o.customer_phone}</td><td className="p-2">Rs.{o.total_amount}</td><td className="p-2"><Badge variant="outline" className="text-[8px]">{o.payment_type}</Badge></td><td className="p-2">{o.created_at?.slice(0,10)}</td><td className="p-2"><Badge className={`text-[8px] ${o.status==="delivered"?"bg-green-100 text-green-800":o.status==="shipped"?"bg-purple-100 text-purple-800":o.status==="confirmed"?"bg-blue-100 text-blue-800":"bg-yellow-100 text-yellow-800"}`}>{o.status}</Badge></td>
                <td className="p-2"><div className="flex gap-1">{o.status==="confirmed"&&<Button size="sm" className="rounded-full text-[9px] bg-purple-600 text-white h-5 px-2" onClick={()=>markShipped(o.id)}>Ship</Button>}{o.status==="shipped"&&<Button size="sm" className="rounded-full text-[9px] bg-green-600 text-white h-5 px-2" onClick={()=>markDelivered(o.id)}>Deliver</Button>}</div></td></tr>
              ))}</tbody></table></div>}
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}
