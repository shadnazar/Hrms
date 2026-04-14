import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { LogOut, Users, ShoppingBag, IndianRupee, Phone, UserCheck, Briefcase, MapPin, Loader2, TrendingUp, BarChart3 } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from "recharts";

const API = "/api";
const COLORS = ["#3B5249", "#A66E4E", "#6B8E6B", "#D4A373", "#B75D69"];
const STATUS_COLORS = { new: "bg-blue-100 text-blue-800", interested: "bg-green-100 text-green-800", not_interested: "bg-red-100 text-red-800", follow_up: "bg-yellow-100 text-yellow-800", order_created: "bg-purple-100 text-purple-800", converted: "bg-emerald-100 text-emerald-800", pending: "bg-yellow-100 text-yellow-800", confirmed: "bg-green-100 text-green-800", rejected: "bg-red-100 text-red-800" };

export default function AdminCRMPanel() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [stats, setStats] = useState({});
  const [leads, setLeads] = useState([]);
  const [orders, setOrders] = useState([]);
  const [telecallers, setTelecallers] = useState([]);
  const [managers, setManagers] = useState([]);
  const [agents, setAgents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState("");

  const fetchData = useCallback(async () => {
    try {
      const [s, l, o, t, m, a] = await Promise.all([
        axios.get(`${API}/dashboard/stats`), axios.get(`${API}/leads`),
        axios.get(`${API}/orders`), axios.get(`${API}/telecallers`),
        axios.get(`${API}/managers`), axios.get(`${API}/agents`)
      ]);
      setStats(s.data.stats); setLeads(l.data.leads); setOrders(o.data.orders);
      setTelecallers(t.data.telecallers); setManagers(m.data.managers); setAgents(a.data.agents);
    } catch (err) { console.error(err); }
    setLoading(false);
  }, []);

  useEffect(() => { fetchData(); }, [fetchData]);

  const logout = () => { localStorage.clear(); navigate("/login"); };

  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  // Chart data
  const leadStatusData = ["new", "interested", "not_interested", "follow_up", "converted"].map(s => ({
    name: s.replace("_", " "), value: leads.filter(l => l.status === s).length
  })).filter(d => d.value > 0);

  const orderStatusData = ["pending", "confirmed", "rejected"].map(s => ({
    name: s, value: orders.filter(o => o.status === s).length
  })).filter(d => d.value > 0);

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="admin-crm-panel">
      {/* Header */}
      <div className="sticky top-0 z-40 backdrop-blur-xl bg-[#F9F8F6]/80 border-b border-[#E5E3DB]">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div>
            <h1 className="font-heading text-2xl font-medium text-[#2C3531]">Celesta <span className="text-[#3B5249] font-semibold">Glow</span></h1>
            <p className="text-xs text-[#59615D] uppercase tracking-[0.15em]">CRM Admin Panel</p>
          </div>
          <Button variant="outline" onClick={logout} className="rounded-full border-[#E5E3DB] text-[#59615D]" data-testid="logout-btn">
            <LogOut className="w-4 h-4 mr-2" />Logout
          </Button>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-6 py-6">
        {/* Stats Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-4 mb-8">
          {[
            { label: "Total Leads", value: stats.total_leads || 0, icon: Phone, color: "#3B5249" },
            { label: "Total Orders", value: stats.total_orders || 0, icon: ShoppingBag, color: "#A66E4E" },
            { label: "Revenue", value: `Rs.${stats.total_revenue || 0}`, icon: IndianRupee, color: "#6B8E6B" },
            { label: "Pending", value: stats.pending_orders || 0, icon: BarChart3, color: "#D4A373" },
            { label: "Telecallers", value: stats.telecaller_count || 0, icon: Users, color: "#3B5249" },
            { label: "Managers", value: stats.manager_count || 0, icon: Briefcase, color: "#A66E4E" },
            { label: "Agents", value: stats.agent_count || 0, icon: UserCheck, color: "#6B8E6B" }
          ].map((s, i) => (
            <div key={i} className="bg-white rounded-2xl border border-[#E5E3DB] p-4 hover:shadow-md transition-all duration-300 hover:-translate-y-1" data-testid={`admin-stat-${i}`}>
              <s.icon className="w-4 h-4 mb-2" style={{ color: s.color }} />
              <p className="font-heading text-xl font-semibold text-[#2C3531]">{s.value}</p>
              <p className="text-[10px] text-[#59615D] uppercase tracking-wider">{s.label}</p>
            </div>
          ))}
        </div>

        {/* Charts */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
          <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
            <h3 className="font-heading text-base font-medium mb-4">Lead Status Distribution</h3>
            {leadStatusData.length > 0 ? (
              <ResponsiveContainer width="100%" height={220}>
                <PieChart>
                  <Pie data={leadStatusData} cx="50%" cy="50%" innerRadius={50} outerRadius={80} dataKey="value" label={({ name, value }) => `${name}: ${value}`}>
                    {leadStatusData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : <div className="h-[220px] flex items-center justify-center text-[#59615D] text-sm">No lead data yet</div>}
          </div>
          <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
            <h3 className="font-heading text-base font-medium mb-4">Order Status</h3>
            {orderStatusData.length > 0 ? (
              <ResponsiveContainer width="100%" height={220}>
                <BarChart data={orderStatusData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5E3DB" />
                  <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Bar dataKey="value" fill="#3B5249" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : <div className="h-[220px] flex items-center justify-center text-[#59615D] text-sm">No order data yet</div>}
          </div>
        </div>

        {/* Tabs */}
        <Tabs defaultValue="leads" className="space-y-6">
          <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1 h-auto">
            {[
              { v: "leads", l: "Leads", icon: Phone },
              { v: "orders", l: "Orders", icon: ShoppingBag },
              { v: "telecallers", l: "Telecallers", icon: Users },
              { v: "managers", l: "Managers", icon: Briefcase },
              { v: "agents", l: "Agents", icon: UserCheck }
            ].map(t => (
              <TabsTrigger key={t.v} value={t.v} className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-4" data-testid={`admin-tab-${t.v}`}>
                <t.icon className="w-3.5 h-3.5 mr-1.5" />{t.l}
              </TabsTrigger>
            ))}
          </TabsList>

          {/* Search */}
          <Input placeholder="Search..." value={searchTerm} onChange={e => setSearchTerm(e.target.value)}
            className="max-w-xs rounded-xl border-[#E5E3DB]" data-testid="admin-search-input" />

          {/* Leads */}
          <TabsContent value="leads" className="animate-fade-in">
            <div className="bg-white rounded-2xl border border-[#E5E3DB] overflow-hidden">
              <div className="p-5 border-b border-[#E5E3DB]"><h3 className="font-heading text-lg font-medium">All Leads ({leads.length})</h3></div>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead><tr className="border-b border-[#E5E3DB] bg-[#F9F8F6]">
                    {["Name", "Phone", "Source", "Status", "Assigned To", "Interest", "Created"].map(h => (
                      <th key={h} className="text-left p-4 text-xs uppercase tracking-wider text-[#59615D]">{h}</th>
                    ))}
                  </tr></thead>
                  <tbody className="divide-y divide-[#E5E3DB]">
                    {leads.filter(l => !searchTerm || l.name?.toLowerCase().includes(searchTerm.toLowerCase()) || l.phone_number?.includes(searchTerm)).map(l => (
                      <tr key={l.id} className="hover:bg-[#F9F8F6]/50" data-testid={`admin-lead-${l.id}`}>
                        <td className="p-4 text-sm font-medium">{l.name}</td>
                        <td className="p-4 text-sm">{l.phone_number}</td>
                        <td className="p-4"><Badge variant="outline" className="text-[10px]">{l.source}</Badge></td>
                        <td className="p-4"><Badge className={`text-[10px] ${STATUS_COLORS[l.status] || "bg-gray-100"}`}>{l.status?.replace("_", " ").toUpperCase()}</Badge></td>
                        <td className="p-4 text-sm">{l.assigned_to}</td>
                        <td className="p-4 text-sm">{l.product_interest}</td>
                        <td className="p-4 text-xs text-[#59615D]">{new Date(l.created_at).toLocaleDateString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </TabsContent>

          {/* Orders */}
          <TabsContent value="orders" className="animate-fade-in">
            <div className="bg-white rounded-2xl border border-[#E5E3DB] overflow-hidden">
              <div className="p-5 border-b border-[#E5E3DB]"><h3 className="font-heading text-lg font-medium">All Orders ({orders.length})</h3></div>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead><tr className="border-b border-[#E5E3DB] bg-[#F9F8F6]">
                    {["Order ID", "Customer", "Phone", "Items", "Total", "Payment", "Status", "Created By", "Date"].map(h => (
                      <th key={h} className="text-left p-4 text-xs uppercase tracking-wider text-[#59615D]">{h}</th>
                    ))}
                  </tr></thead>
                  <tbody className="divide-y divide-[#E5E3DB]">
                    {orders.filter(o => !searchTerm || o.customer_name?.toLowerCase().includes(searchTerm.toLowerCase()) || o.id?.includes(searchTerm)).map(o => (
                      <tr key={o.id} className="hover:bg-[#F9F8F6]/50" data-testid={`admin-order-${o.id}`}>
                        <td className="p-4 text-sm font-mono text-xs">{o.id}</td>
                        <td className="p-4 text-sm font-medium">{o.customer_name}</td>
                        <td className="p-4 text-sm">{o.customer_phone}</td>
                        <td className="p-4 text-sm">{o.items?.length || 0} items</td>
                        <td className="p-4 text-sm font-semibold text-[#3B5249]">Rs.{o.total_amount}</td>
                        <td className="p-4"><Badge variant="outline" className="text-[10px]">{o.payment_type?.toUpperCase()}</Badge></td>
                        <td className="p-4"><Badge className={`text-[10px] ${STATUS_COLORS[o.status] || "bg-gray-100"}`}>{o.status?.toUpperCase()}</Badge></td>
                        <td className="p-4 text-sm">{o.created_by_name} <span className="text-[10px] text-[#59615D]">({o.created_by_role})</span></td>
                        <td className="p-4 text-xs text-[#59615D]">{new Date(o.created_at).toLocaleDateString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </TabsContent>

          {/* Telecallers */}
          <TabsContent value="telecallers" className="animate-fade-in">
            <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
              <h3 className="font-heading text-lg font-medium mb-4">Telecallers ({telecallers.length})</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {telecallers.map(tc => (
                  <div key={tc.id} className="border border-[#E5E3DB] rounded-xl p-4 hover:shadow-sm transition-all" data-testid={`admin-tc-${tc.id}`}>
                    <p className="font-heading font-medium">{tc.name}</p>
                    <p className="text-xs text-[#59615D]">{tc.email}</p>
                    <div className="grid grid-cols-3 gap-2 mt-3 text-center">
                      <div className="bg-[#F9F8F6] rounded-lg p-2">
                        <p className="text-xs text-[#59615D]">Calls</p>
                        <p className="font-semibold">{tc.total_calls || 0}</p>
                      </div>
                      <div className="bg-[#F9F8F6] rounded-lg p-2">
                        <p className="text-xs text-[#59615D]">Converted</p>
                        <p className="font-semibold">{tc.conversions || 0}</p>
                      </div>
                      <div className="bg-[#F9F8F6] rounded-lg p-2">
                        <p className="text-xs text-[#59615D]">Commission</p>
                        <p className="font-semibold text-[#3B5249]">Rs.{tc.commission_earned || 0}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </TabsContent>

          {/* Managers */}
          <TabsContent value="managers" className="animate-fade-in">
            <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
              <h3 className="font-heading text-lg font-medium mb-4">Managers ({managers.length})</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {managers.map(m => (
                  <div key={m.id} className="border border-[#E5E3DB] rounded-xl p-4" data-testid={`admin-mgr-${m.id}`}>
                    <p className="font-heading font-medium">{m.name}</p>
                    <p className="text-xs text-[#59615D]">{m.email}</p>
                    <p className="text-xs text-[#A66E4E] mt-1">Region: {m.region_id}</p>
                    <p className="text-xs mt-1">Commission: Rs.{m.commission_earned || 0}</p>
                  </div>
                ))}
              </div>
            </div>
          </TabsContent>

          {/* Agents */}
          <TabsContent value="agents" className="animate-fade-in">
            <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
              <h3 className="font-heading text-lg font-medium mb-4">Field Agents ({agents.length})</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {agents.map(a => (
                  <div key={a.id} className="border border-[#E5E3DB] rounded-xl p-4" data-testid={`admin-agent-${a.id}`}>
                    <p className="font-heading font-medium">{a.name}</p>
                    <p className="text-xs text-[#59615D]">{a.email}</p>
                    <div className="flex items-center gap-1 mt-1 text-xs text-[#A66E4E]">
                      <MapPin className="w-3 h-3" />{a.area}, {a.district}
                    </div>
                    <div className="grid grid-cols-2 gap-2 mt-3 text-center">
                      <div className="bg-[#F9F8F6] rounded-lg p-2">
                        <p className="text-xs text-[#59615D]">Sales</p>
                        <p className="font-semibold text-sm">Rs.{a.total_sales || 0}</p>
                      </div>
                      <div className="bg-[#F9F8F6] rounded-lg p-2">
                        <p className="text-xs text-[#59615D]">Commission</p>
                        <p className="font-semibold text-sm text-[#3B5249]">Rs.{a.commission_earned || 0}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}
