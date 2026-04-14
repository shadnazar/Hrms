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
import { LogOut, ShoppingBag, Users, MapPin, IndianRupee, Package, Check, X, Plus, Loader2, UserCheck, ClipboardList } from "lucide-react";

const API = "/api";

export default function ManagerDashboard() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [stats, setStats] = useState({});
  const [orders, setOrders] = useState([]);
  const [products, setProducts] = useState([]);
  const [regions, setRegions] = useState([]);
  const [commissions, setCommissions] = useState([]);
  const [telecallers, setTelecallers] = useState([]);
  const [agents, setAgents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddProduct, setShowAddProduct] = useState(false);
  const [showAddRegion, setShowAddRegion] = useState(false);
  const [productForm, setProductForm] = useState({ name: "", category: "sunscreen", price: 0, description: "", stock: 0 });
  const [regionForm, setRegionForm] = useState({ name: "", district: "", pincode: "", areas: "" });

  const fetchData = useCallback(async () => {
    try {
      const [s, o, p, r, c, t, a] = await Promise.all([
        axios.get(`${API}/dashboard/stats`), axios.get(`${API}/orders`),
        axios.get(`${API}/products`), axios.get(`${API}/regions`),
        axios.get(`${API}/commissions/all`), axios.get(`${API}/telecallers`), axios.get(`${API}/agents`)
      ]);
      setStats(s.data.stats); setOrders(o.data.orders); setProducts(p.data.products);
      setRegions(r.data.regions); setCommissions(c.data.commissions);
      setTelecallers(t.data.telecallers); setAgents(a.data.agents);
    } catch (err) { console.error(err); }
    setLoading(false);
  }, []);

  useEffect(() => { fetchData(); }, [fetchData]);

  const approveOrder = async (id) => {
    try {
      await axios.put(`${API}/orders/${id}/approve`);
      toast.success("Order approved! Commission calculated.");
      fetchData();
    } catch (err) { toast.error(err.response?.data?.detail || "Failed"); }
  };

  const rejectOrder = async (id) => {
    try {
      await axios.put(`${API}/orders/${id}/reject`, { reason: "Rejected by manager" });
      toast.success("Order rejected");
      fetchData();
    } catch (err) { toast.error("Failed to reject"); }
  };

  const handleAddProduct = async () => {
    if (!productForm.name || !productForm.price) return toast.error("Name and price required");
    try {
      await axios.post(`${API}/products`, { ...productForm, price: Number(productForm.price), stock: Number(productForm.stock) });
      toast.success("Product added");
      setShowAddProduct(false);
      setProductForm({ name: "", category: "sunscreen", price: 0, description: "", stock: 0 });
      fetchData();
    } catch (err) { toast.error("Failed"); }
  };

  const handleAddRegion = async () => {
    if (!regionForm.name) return toast.error("Name required");
    try {
      await axios.post(`${API}/regions`, { ...regionForm, state: "Kerala", areas: regionForm.areas.split(",").map(a => a.trim()).filter(Boolean) });
      toast.success("Region added");
      setShowAddRegion(false);
      setRegionForm({ name: "", district: "", pincode: "", areas: "" });
      fetchData();
    } catch (err) { toast.error("Failed"); }
  };

  const markPaid = async (id) => {
    try {
      await axios.put(`${API}/commissions/${id}/pay`, { paid_via: "bank_transfer" });
      toast.success("Commission marked as paid");
      fetchData();
    } catch (err) { toast.error("Failed"); }
  };

  const logout = () => { localStorage.clear(); navigate("/login"); };

  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  const pendingOrders = orders.filter(o => o.status === "pending");

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="manager-dashboard">
      {/* Header */}
      <div className="sticky top-0 z-40 backdrop-blur-xl bg-[#F9F8F6]/80 border-b border-[#E5E3DB]">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div>
            <h1 className="font-heading text-2xl font-medium text-[#2C3531]">Celesta <span className="text-[#3B5249] font-semibold">Glow</span></h1>
            <p className="text-xs text-[#59615D] uppercase tracking-[0.15em]">Manager Dashboard - {user.name}</p>
          </div>
          <Button variant="outline" onClick={logout} className="rounded-full border-[#E5E3DB] text-[#59615D] hover:bg-[#F9F8F6]" data-testid="logout-btn">
            <LogOut className="w-4 h-4 mr-2" />Logout
          </Button>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-6 py-6">
        {/* Stats */}
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-8">
          {[
            { label: "Total Orders", value: stats.total_orders || 0, icon: ShoppingBag, color: "#3B5249" },
            { label: "Pending", value: stats.pending_orders || 0, icon: ClipboardList, color: "#D4A373" },
            { label: "Active Agents", value: stats.active_agents || 0, icon: UserCheck, color: "#6B8E6B" },
            { label: "Total Leads", value: stats.total_leads || 0, icon: Users, color: "#A66E4E" },
            { label: "Revenue", value: `${stats.total_revenue || 0}`, icon: IndianRupee, color: "#3B5249" }
          ].map((s, i) => (
            <div key={i} className="bg-white rounded-2xl border border-[#E5E3DB] p-5 hover:shadow-md transition-all duration-300 hover:-translate-y-1" data-testid={`stat-${s.label.toLowerCase().replace(/\s/g, '-')}`}>
              <s.icon className="w-5 h-5 mb-3" style={{ color: s.color }} />
              <p className="font-heading text-2xl font-semibold text-[#2C3531]">{s.label === "Revenue" ? `Rs.${s.value}` : s.value}</p>
              <p className="text-xs text-[#59615D] uppercase tracking-wider mt-1">{s.label}</p>
            </div>
          ))}
        </div>

        {/* Tabs */}
        <Tabs defaultValue="orders" className="space-y-6">
          <TabsList className="bg-white border border-[#E5E3DB] rounded-full p-1 h-auto">
            {[
              { v: "orders", l: "Orders", icon: ShoppingBag },
              { v: "products", l: "Products", icon: Package },
              { v: "regions", l: "Regions", icon: MapPin },
              { v: "commissions", l: "Commissions", icon: IndianRupee },
              { v: "team", l: "Team", icon: Users }
            ].map(t => (
              <TabsTrigger key={t.v} value={t.v} className="rounded-full text-xs data-[state=active]:bg-[#3B5249] data-[state=active]:text-white px-4" data-testid={`tab-${t.v}`}>
                <t.icon className="w-3.5 h-3.5 mr-1.5" />{t.l}
              </TabsTrigger>
            ))}
          </TabsList>

          {/* Orders Tab */}
          <TabsContent value="orders" className="animate-fade-in">
            <div className="bg-white rounded-2xl border border-[#E5E3DB] overflow-hidden">
              <div className="p-5 border-b border-[#E5E3DB]">
                <h3 className="font-heading text-lg font-medium">Pending Orders ({pendingOrders.length})</h3>
              </div>
              {pendingOrders.length === 0 ? (
                <div className="p-10 text-center text-[#59615D]"><ShoppingBag className="w-10 h-10 mx-auto mb-3 opacity-30" /><p>No pending orders</p></div>
              ) : (
                <div className="divide-y divide-[#E5E3DB]">
                  {pendingOrders.map(order => (
                    <div key={order.id} className="p-5 hover:bg-[#F9F8F6]/50 transition-colors" data-testid={`order-${order.id}`}>
                      <div className="flex items-start justify-between">
                        <div>
                          <p className="font-heading font-medium">{order.id}</p>
                          <p className="text-sm text-[#59615D]">{order.customer_name} | {order.customer_phone}</p>
                          <p className="text-xs text-[#59615D] mt-1">{order.customer_address}</p>
                          <div className="mt-2 space-y-0.5">
                            {order.items?.map((item, i) => (
                              <p key={i} className="text-xs text-[#59615D]">{item.product_name} x{item.quantity} = Rs.{item.price * item.quantity}</p>
                            ))}
                          </div>
                          <p className="font-heading font-semibold text-[#3B5249] mt-2">Total: Rs.{order.total_amount}</p>
                          <div className="flex gap-2 mt-1">
                            <Badge variant="outline" className="text-[10px]">{order.payment_type?.toUpperCase()}</Badge>
                            <Badge variant="outline" className="text-[10px]">By: {order.created_by_name || order.created_by_role}</Badge>
                          </div>
                        </div>
                        <div className="flex gap-2">
                          <Button size="sm" className="rounded-full bg-[#6B8E6B] hover:bg-[#5a7a5a] text-white" onClick={() => approveOrder(order.id)} data-testid={`approve-${order.id}`}>
                            <Check className="w-4 h-4 mr-1" />Approve
                          </Button>
                          <Button size="sm" variant="outline" className="rounded-full border-red-200 text-red-600 hover:bg-red-50" onClick={() => rejectOrder(order.id)} data-testid={`reject-${order.id}`}>
                            <X className="w-4 h-4 mr-1" />Reject
                          </Button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </TabsContent>

          {/* Products Tab */}
          <TabsContent value="products" className="animate-fade-in">
            <div className="bg-white rounded-2xl border border-[#E5E3DB] overflow-hidden">
              <div className="p-5 border-b border-[#E5E3DB] flex items-center justify-between">
                <h3 className="font-heading text-lg font-medium">Products ({products.length})</h3>
                <Button size="sm" className="rounded-full bg-[#3B5249] hover:bg-[#4F6B60] text-white" onClick={() => setShowAddProduct(true)} data-testid="add-product-btn">
                  <Plus className="w-4 h-4 mr-1" />Add Product
                </Button>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 p-5">
                {products.map(p => (
                  <div key={p.id} className="border border-[#E5E3DB] rounded-xl p-4 hover:shadow-sm transition-all" data-testid={`product-${p.id}`}>
                    <div className="flex items-start justify-between">
                      <div>
                        <p className="font-heading font-medium text-[#2C3531]">{p.name}</p>
                        <Badge variant="outline" className="text-[10px] mt-1">{p.category}</Badge>
                      </div>
                      <p className="font-heading text-lg font-semibold text-[#3B5249]">Rs.{p.price}</p>
                    </div>
                    <p className="text-xs text-[#59615D] mt-2">{p.description}</p>
                    <p className="text-xs mt-2">Stock: <span className={`font-medium ${p.stock < 20 ? "text-red-600" : "text-[#6B8E6B]"}`}>{p.stock}</span></p>
                  </div>
                ))}
              </div>
            </div>
          </TabsContent>

          {/* Regions Tab */}
          <TabsContent value="regions" className="animate-fade-in">
            <div className="bg-white rounded-2xl border border-[#E5E3DB] overflow-hidden">
              <div className="p-5 border-b border-[#E5E3DB] flex items-center justify-between">
                <h3 className="font-heading text-lg font-medium">Regions ({regions.length})</h3>
                <Button size="sm" className="rounded-full bg-[#3B5249] hover:bg-[#4F6B60] text-white" onClick={() => setShowAddRegion(true)} data-testid="add-region-btn">
                  <Plus className="w-4 h-4 mr-1" />Add Region
                </Button>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 p-5">
                {regions.map(r => (
                  <div key={r.id} className="border border-[#E5E3DB] rounded-xl p-4" data-testid={`region-${r.id}`}>
                    <div className="flex items-center gap-2 mb-2">
                      <MapPin className="w-4 h-4 text-[#A66E4E]" />
                      <p className="font-heading font-medium">{r.name}</p>
                    </div>
                    <p className="text-sm text-[#59615D]">{r.district}, {r.state} - {r.pincode}</p>
                    <div className="flex flex-wrap gap-1 mt-2">
                      {r.areas?.map((a, i) => <Badge key={i} variant="outline" className="text-[10px]">{a}</Badge>)}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </TabsContent>

          {/* Commissions Tab */}
          <TabsContent value="commissions" className="animate-fade-in">
            <div className="bg-white rounded-2xl border border-[#E5E3DB] overflow-hidden">
              <div className="p-5 border-b border-[#E5E3DB]">
                <h3 className="font-heading text-lg font-medium">Commission Payouts</h3>
              </div>
              {commissions.length === 0 ? (
                <div className="p-10 text-center text-[#59615D]"><IndianRupee className="w-10 h-10 mx-auto mb-3 opacity-30" /><p>No commissions yet</p></div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead><tr className="border-b border-[#E5E3DB] bg-[#F9F8F6]">
                      <th className="text-left p-4 text-xs uppercase tracking-wider text-[#59615D]">Date</th>
                      <th className="text-left p-4 text-xs uppercase tracking-wider text-[#59615D]">User</th>
                      <th className="text-left p-4 text-xs uppercase tracking-wider text-[#59615D]">Order</th>
                      <th className="text-left p-4 text-xs uppercase tracking-wider text-[#59615D]">Amount</th>
                      <th className="text-left p-4 text-xs uppercase tracking-wider text-[#59615D]">Commission</th>
                      <th className="text-left p-4 text-xs uppercase tracking-wider text-[#59615D]">Status</th>
                      <th className="text-left p-4 text-xs uppercase tracking-wider text-[#59615D]">Action</th>
                    </tr></thead>
                    <tbody className="divide-y divide-[#E5E3DB]">
                      {commissions.map(c => (
                        <tr key={c.id} className="hover:bg-[#F9F8F6]/50" data-testid={`commission-${c.id}`}>
                          <td className="p-4 text-sm">{new Date(c.created_at).toLocaleDateString()}</td>
                          <td className="p-4 text-sm">{c.user_name} <Badge variant="outline" className="text-[10px] ml-1">{c.user_role}</Badge></td>
                          <td className="p-4 text-sm font-mono text-xs">{c.order_id}</td>
                          <td className="p-4 text-sm">Rs.{c.order_amount}</td>
                          <td className="p-4 text-sm font-semibold text-[#3B5249]">Rs.{c.commission_amount}</td>
                          <td className="p-4"><Badge className={`text-[10px] ${c.status === "paid" ? "bg-green-100 text-green-800" : c.status === "approved" ? "bg-blue-100 text-blue-800" : "bg-yellow-100 text-yellow-800"}`}>{c.status.toUpperCase()}</Badge></td>
                          <td className="p-4">
                            {c.status === "pending" && (
                              <Button size="sm" className="rounded-full text-xs bg-[#6B8E6B] hover:bg-[#5a7a5a] text-white" onClick={() => markPaid(c.id)} data-testid={`pay-commission-${c.id}`}>
                                Mark Paid
                              </Button>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </TabsContent>

          {/* Team Tab */}
          <TabsContent value="team" className="animate-fade-in space-y-6">
            <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
              <h3 className="font-heading text-lg font-medium mb-4">Telecallers ({telecallers.length})</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                {telecallers.map(tc => (
                  <div key={tc.id} className="border border-[#E5E3DB] rounded-xl p-4" data-testid={`telecaller-${tc.id}`}>
                    <p className="font-heading font-medium">{tc.name}</p>
                    <p className="text-xs text-[#59615D]">{tc.email}</p>
                    <div className="flex gap-3 mt-2 text-xs text-[#59615D]">
                      <span>Calls: {tc.total_calls || 0}</span>
                      <span>Conversions: {tc.conversions || 0}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
              <h3 className="font-heading text-lg font-medium mb-4">Field Agents ({agents.length})</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                {agents.map(a => (
                  <div key={a.id} className="border border-[#E5E3DB] rounded-xl p-4" data-testid={`agent-${a.id}`}>
                    <p className="font-heading font-medium">{a.name}</p>
                    <p className="text-xs text-[#59615D]">{a.email}</p>
                    <p className="text-xs text-[#A66E4E] mt-1">{a.area}, {a.district}</p>
                    <p className="text-xs mt-1">Sales: Rs.{a.total_sales || 0} | Commission: Rs.{a.commission_earned || 0}</p>
                  </div>
                ))}
              </div>
            </div>
          </TabsContent>
        </Tabs>
      </div>

      {/* Add Product Dialog */}
      <Dialog open={showAddProduct} onOpenChange={setShowAddProduct}>
        <DialogContent className="rounded-2xl" data-testid="add-product-dialog">
          <DialogHeader><DialogTitle className="font-heading">Add Product</DialogTitle></DialogHeader>
          <div className="space-y-4">
            <div><Label className="text-xs">Name</Label><Input value={productForm.name} onChange={e => setProductForm(f => ({ ...f, name: e.target.value }))} className="rounded-xl" data-testid="product-name-input" /></div>
            <div><Label className="text-xs">Category</Label>
              <Select value={productForm.category} onValueChange={v => setProductForm(f => ({ ...f, category: v }))}>
                <SelectTrigger className="rounded-xl" data-testid="product-category-select"><SelectValue /></SelectTrigger>
                <SelectContent><SelectItem value="sunscreen">Sunscreen</SelectItem><SelectItem value="facewash">Face Wash</SelectItem><SelectItem value="bodylotion">Body Lotion</SelectItem></SelectContent>
              </Select>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div><Label className="text-xs">Price (Rs.)</Label><Input type="number" value={productForm.price} onChange={e => setProductForm(f => ({ ...f, price: e.target.value }))} className="rounded-xl" data-testid="product-price-input" /></div>
              <div><Label className="text-xs">Stock</Label><Input type="number" value={productForm.stock} onChange={e => setProductForm(f => ({ ...f, stock: e.target.value }))} className="rounded-xl" data-testid="product-stock-input" /></div>
            </div>
            <div><Label className="text-xs">Description</Label><Textarea value={productForm.description} onChange={e => setProductForm(f => ({ ...f, description: e.target.value }))} className="rounded-xl" data-testid="product-desc-input" /></div>
            <Button onClick={handleAddProduct} className="w-full rounded-full bg-[#3B5249] hover:bg-[#4F6B60] text-white" data-testid="submit-product-btn">Add Product</Button>
          </div>
        </DialogContent>
      </Dialog>

      {/* Add Region Dialog */}
      <Dialog open={showAddRegion} onOpenChange={setShowAddRegion}>
        <DialogContent className="rounded-2xl" data-testid="add-region-dialog">
          <DialogHeader><DialogTitle className="font-heading">Add Region</DialogTitle></DialogHeader>
          <div className="space-y-4">
            <div><Label className="text-xs">Region Name</Label><Input value={regionForm.name} onChange={e => setRegionForm(f => ({ ...f, name: e.target.value }))} className="rounded-xl" data-testid="region-name-input" /></div>
            <div><Label className="text-xs">District</Label><Input value={regionForm.district} onChange={e => setRegionForm(f => ({ ...f, district: e.target.value }))} className="rounded-xl" data-testid="region-district-input" /></div>
            <div><Label className="text-xs">Pincode</Label><Input value={regionForm.pincode} onChange={e => setRegionForm(f => ({ ...f, pincode: e.target.value }))} className="rounded-xl" data-testid="region-pincode-input" /></div>
            <div><Label className="text-xs">Areas (comma separated)</Label><Input value={regionForm.areas} onChange={e => setRegionForm(f => ({ ...f, areas: e.target.value }))} placeholder="Area1, Area2, Area3" className="rounded-xl" data-testid="region-areas-input" /></div>
            <Button onClick={handleAddRegion} className="w-full rounded-full bg-[#3B5249] hover:bg-[#4F6B60] text-white" data-testid="submit-region-btn">Add Region</Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
