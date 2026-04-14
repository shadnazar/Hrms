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
import { LogOut, ShoppingBag, IndianRupee, Package, MapPin, Plus, X, Loader2, TrendingUp } from "lucide-react";

const API = "/api";

export default function AgentPortal() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const [stats, setStats] = useState({});
  const [products, setProducts] = useState([]);
  const [orders, setOrders] = useState([]);
  const [commission, setCommission] = useState({ total_earned: 0, total_pending: 0, total_paid: 0 });
  const [loading, setLoading] = useState(true);
  const [showOrder, setShowOrder] = useState(false);
  const [orderForm, setOrderForm] = useState({ customer_name: "", customer_phone: "", customer_address: "", items: [], payment_type: "cod" });

  const fetchData = useCallback(async () => {
    try {
      const [s, p, o, c] = await Promise.all([
        axios.get(`${API}/dashboard/stats`), axios.get(`${API}/products`),
        axios.get(`${API}/orders`), axios.get(`${API}/commissions/my`)
      ]);
      setStats(s.data.stats); setProducts(p.data.products);
      setOrders(o.data.orders); setCommission(c.data.summary);
    } catch (err) { console.error(err); }
    setLoading(false);
  }, []);

  useEffect(() => { fetchData(); }, [fetchData]);

  const addItem = (product) => {
    const existing = orderForm.items.find(i => i.product_id === product.id);
    if (existing) {
      setOrderForm(f => ({ ...f, items: f.items.map(i => i.product_id === product.id ? { ...i, quantity: i.quantity + 1 } : i) }));
    } else {
      setOrderForm(f => ({ ...f, items: [...f.items, { product_id: product.id, product_name: product.name, price: product.price, quantity: 1 }] }));
    }
  };

  const removeItem = (pid) => setOrderForm(f => ({ ...f, items: f.items.filter(i => i.product_id !== pid) }));

  const handleCreateOrder = async () => {
    if (!orderForm.customer_name || orderForm.items.length === 0) return toast.error("Fill details and add items");
    const total = orderForm.items.reduce((s, i) => s + i.price * i.quantity, 0);
    try {
      await axios.post(`${API}/orders`, { ...orderForm, total_amount: total });
      toast.success("Order created! Sent for approval.");
      setShowOrder(false);
      setOrderForm({ customer_name: "", customer_phone: "", customer_address: "", items: [], payment_type: "cod" });
      fetchData();
    } catch (err) { toast.error("Failed"); }
  };

  const logout = () => { localStorage.clear(); navigate("/login"); };

  if (loading) return <div className="min-h-screen flex items-center justify-center bg-[#F9F8F6]"><Loader2 className="w-8 h-8 animate-spin text-[#3B5249]" /></div>;

  return (
    <div className="min-h-screen bg-[#F9F8F6]" data-testid="agent-portal">
      {/* Header */}
      <div className="bg-[#3B5249] text-white px-6 py-6">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div>
            <p className="text-xs uppercase tracking-[0.2em] text-white/70">Field Agent</p>
            <h2 className="font-heading text-2xl font-medium">{user.name || "Agent"}</h2>
            <div className="flex items-center gap-1 mt-1 text-white/80 text-sm">
              <MapPin className="w-3.5 h-3.5" />{user.area}, {user.district}
            </div>
          </div>
          <Button variant="ghost" onClick={logout} className="text-white hover:bg-white/20 rounded-full" data-testid="logout-btn">
            <LogOut className="w-5 h-5" />
          </Button>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-6 py-6">
        {/* Stats */}
        <div className="grid grid-cols-3 gap-4 mb-8">
          <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5 hover:shadow-md transition-all" data-testid="stat-total-sales">
            <IndianRupee className="w-5 h-5 text-[#3B5249] mb-2" />
            <p className="font-heading text-2xl font-semibold text-[#2C3531]">Rs.{stats.total_sales || 0}</p>
            <p className="text-xs text-[#59615D] uppercase tracking-wider">Total Sales</p>
          </div>
          <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5 hover:shadow-md transition-all" data-testid="stat-commission">
            <TrendingUp className="w-5 h-5 text-[#6B8E6B] mb-2" />
            <p className="font-heading text-2xl font-semibold text-[#2C3531]">Rs.{stats.total_commission || 0}</p>
            <p className="text-xs text-[#59615D] uppercase tracking-wider">Commission</p>
          </div>
          <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5 hover:shadow-md transition-all" data-testid="stat-orders">
            <ShoppingBag className="w-5 h-5 text-[#A66E4E] mb-2" />
            <p className="font-heading text-2xl font-semibold text-[#2C3531]">{stats.total_orders || 0}</p>
            <p className="text-xs text-[#59615D] uppercase tracking-wider">Total Orders</p>
          </div>
        </div>

        {/* Commission Detail */}
        <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5 mb-8">
          <h3 className="font-heading text-lg font-medium mb-3">Commission Breakdown</h3>
          <div className="grid grid-cols-3 gap-4">
            <div className="bg-[#F9F8F6] rounded-xl p-3 text-center">
              <p className="text-xs text-[#59615D] uppercase">Pending</p>
              <p className="font-heading text-xl font-semibold text-[#D4A373]">Rs.{commission.total_pending}</p>
            </div>
            <div className="bg-[#F9F8F6] rounded-xl p-3 text-center">
              <p className="text-xs text-[#59615D] uppercase">Approved</p>
              <p className="font-heading text-xl font-semibold text-[#3B5249]">Rs.{commission.total_approved}</p>
            </div>
            <div className="bg-[#F9F8F6] rounded-xl p-3 text-center">
              <p className="text-xs text-[#59615D] uppercase">Paid</p>
              <p className="font-heading text-xl font-semibold text-[#6B8E6B]">Rs.{commission.total_paid}</p>
            </div>
          </div>
        </div>

        {/* Create Order Button */}
        <Button className="w-full rounded-2xl h-14 bg-[#3B5249] hover:bg-[#4F6B60] text-white text-base mb-8" onClick={() => setShowOrder(true)} data-testid="create-order-btn">
          <Plus className="w-5 h-5 mr-2" />Create Home Visit Order
        </Button>

        {/* Product Inventory */}
        <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5 mb-8">
          <h3 className="font-heading text-lg font-medium mb-4">Product Catalog</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {products.map(p => (
              <div key={p.id} className="border border-[#E5E3DB] rounded-xl p-4" data-testid={`product-${p.id}`}>
                <div className="flex items-start justify-between">
                  <div>
                    <p className="font-medium text-sm">{p.name}</p>
                    <Badge variant="outline" className="text-[10px] mt-1">{p.category}</Badge>
                  </div>
                  <p className="font-heading font-semibold text-[#3B5249]">Rs.{p.price}</p>
                </div>
                <p className="text-xs text-[#59615D] mt-2">Stock: <span className={`font-medium ${p.stock < 20 ? "text-red-600" : "text-[#6B8E6B]"}`}>{p.stock} units</span></p>
              </div>
            ))}
          </div>
        </div>

        {/* Recent Orders */}
        <div className="bg-white rounded-2xl border border-[#E5E3DB] p-5">
          <h3 className="font-heading text-lg font-medium mb-4">My Orders</h3>
          {orders.length === 0 ? (
            <div className="text-center py-8 text-[#59615D]"><ShoppingBag className="w-8 h-8 mx-auto mb-2 opacity-30" /><p className="text-sm">No orders yet</p></div>
          ) : (
            <div className="space-y-3">
              {orders.map(o => (
                <div key={o.id} className="border border-[#E5E3DB] rounded-xl p-4 flex items-center justify-between" data-testid={`order-${o.id}`}>
                  <div>
                    <p className="font-heading font-medium text-sm">{o.id}</p>
                    <p className="text-xs text-[#59615D]">{o.customer_name} | {new Date(o.created_at).toLocaleDateString()}</p>
                  </div>
                  <div className="text-right">
                    <p className="font-heading font-semibold text-[#3B5249]">Rs.{o.total_amount}</p>
                    <Badge className={`text-[10px] ${o.status === "confirmed" ? "bg-green-100 text-green-800" : o.status === "rejected" ? "bg-red-100 text-red-800" : "bg-yellow-100 text-yellow-800"}`}>{o.status?.toUpperCase()}</Badge>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Create Order Dialog */}
      <Dialog open={showOrder} onOpenChange={setShowOrder}>
        <DialogContent className="rounded-2xl max-h-[85vh] overflow-y-auto" data-testid="create-order-dialog">
          <DialogHeader><DialogTitle className="font-heading">Home Visit Order</DialogTitle></DialogHeader>
          <div className="space-y-4">
            <div><Label className="text-xs">Customer Name</Label><Input value={orderForm.customer_name} onChange={e => setOrderForm(f => ({ ...f, customer_name: e.target.value }))} className="rounded-xl" data-testid="order-name-input" /></div>
            <div><Label className="text-xs">Phone</Label><Input value={orderForm.customer_phone} onChange={e => setOrderForm(f => ({ ...f, customer_phone: e.target.value }))} className="rounded-xl" data-testid="order-phone-input" /></div>
            <div><Label className="text-xs">Delivery Address</Label><Textarea value={orderForm.customer_address} onChange={e => setOrderForm(f => ({ ...f, customer_address: e.target.value }))} className="rounded-xl" data-testid="order-address-input" /></div>
            <div>
              <Label className="text-xs">Add Products</Label>
              <div className="space-y-2 mt-2 max-h-48 overflow-y-auto">
                {products.map(p => (
                  <div key={p.id} className="flex items-center justify-between bg-[#F9F8F6] rounded-xl p-2.5">
                    <div><p className="text-sm font-medium">{p.name}</p><p className="text-xs text-[#59615D]">Rs.{p.price} | Stock: {p.stock}</p></div>
                    <Button size="sm" variant="outline" className="rounded-full text-xs" onClick={() => addItem(p)} data-testid={`add-product-${p.id}`}><Plus className="w-3 h-3" /></Button>
                  </div>
                ))}
              </div>
            </div>
            {orderForm.items.length > 0 && (
              <div className="border border-[#E5E3DB] rounded-xl p-3 space-y-2">
                <p className="text-xs font-medium uppercase tracking-wider text-[#59615D]">Order Items</p>
                {orderForm.items.map(i => (
                  <div key={i.product_id} className="flex items-center justify-between text-sm">
                    <span>{i.product_name} x{i.quantity}</span>
                    <div className="flex items-center gap-2">
                      <span className="font-medium">Rs.{i.price * i.quantity}</span>
                      <button onClick={() => removeItem(i.product_id)} className="text-red-400 hover:text-red-600"><X className="w-3 h-3" /></button>
                    </div>
                  </div>
                ))}
                <div className="border-t border-[#E5E3DB] pt-2 flex justify-between font-heading font-semibold">
                  <span>Total</span><span data-testid="order-total">Rs.{orderForm.items.reduce((s, i) => s + i.price * i.quantity, 0)}</span>
                </div>
              </div>
            )}
            <div><Label className="text-xs">Payment Type</Label>
              <Select value={orderForm.payment_type} onValueChange={v => setOrderForm(f => ({ ...f, payment_type: v }))}>
                <SelectTrigger className="rounded-xl" data-testid="order-payment-select"><SelectValue /></SelectTrigger>
                <SelectContent><SelectItem value="cod">Cash on Delivery</SelectItem><SelectItem value="online">Online Payment</SelectItem><SelectItem value="upi">UPI</SelectItem></SelectContent>
              </Select>
            </div>
            <Button onClick={handleCreateOrder} className="w-full rounded-full bg-[#3B5249] hover:bg-[#4F6B60] text-white" data-testid="submit-order-btn">Submit Order</Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
