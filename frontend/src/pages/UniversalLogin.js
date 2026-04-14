import { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Loader2, Eye, EyeOff, KeyRound, ArrowLeft } from "lucide-react";

const API = "/api";
const BG_IMAGE = "https://images.unsplash.com/photo-1672919122361-4b9151167439?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzR8MHwxfHNlYXJjaHwxfHxrZXJhbGElMjBuYXR1cmUlMjBhZXN0aGV0aWN8ZW58MHx8fHwxNzc2MTY1MDk3fDA&ixlib=rb-4.1.0&q=85";

const ROLE_ROUTES = { admin: "/dashboard", telecaller: "/telecaller", manager: "/manager", agent: "/agent" };

export default function UniversalLogin() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [showReset, setShowReset] = useState(false);
  const [resetEmail, setResetEmail] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [resetLoading, setResetLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    if (!email || !password) return toast.error("Please enter email and password");
    setLoading(true);
    try {
      const { data } = await axios.post(`${API}/auth/login`, { email, password });
      localStorage.setItem("token", data.token);
      localStorage.setItem("user", JSON.stringify(data.user));
      toast.success(`Welcome, ${data.user.name || data.user.email}!`);
      navigate(ROLE_ROUTES[data.user.role] || "/login");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Login failed");
    } finally {
      setLoading(false);
    }
  };

  const handleReset = async (e) => {
    e.preventDefault();
    if (!resetEmail || !newPassword) return toast.error("Please fill all fields");
    setResetLoading(true);
    try {
      await axios.post(`${API}/auth/reset-password`, { email: resetEmail, new_password: newPassword });
      toast.success("Password reset successful! Please login.");
      setShowReset(false);
      setResetEmail("");
      setNewPassword("");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Reset failed");
    } finally {
      setResetLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center relative overflow-hidden" data-testid="login-page">
      <div className="absolute inset-0 bg-cover bg-center" style={{ backgroundImage: `url(${BG_IMAGE})` }} />
      <div className="absolute inset-0 bg-black/50" />
      <div className="relative z-10 w-full max-w-md mx-4 animate-fade-in">
        <div className="backdrop-blur-xl bg-white/75 rounded-2xl border border-white/30 p-8 shadow-2xl">
          <div className="text-center mb-8">
            <h1 className="font-heading text-3xl sm:text-4xl font-light tracking-tight text-[#2C3531]">
              Celesta <span className="font-semibold text-[#3B5249]">Glow</span>
            </h1>
            <p className="text-sm text-[#59615D] mt-2 uppercase tracking-[0.2em]">CRM Platform</p>
          </div>

          {!showReset ? (
            <form onSubmit={handleLogin} className="space-y-5">
              <div className="space-y-2">
                <Label htmlFor="email" className="text-[#2C3531] text-sm font-medium">Email</Label>
                <Input
                  id="email" type="email" value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@celestaglow.com"
                  className="rounded-xl border-[#E5E3DB] focus:ring-[#3B5249] bg-white/80"
                  data-testid="login-email-input"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="password" className="text-[#2C3531] text-sm font-medium">Password</Label>
                <div className="relative">
                  <Input
                    id="password" type={showPassword ? "text" : "password"} value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Enter password"
                    className="rounded-xl border-[#E5E3DB] focus:ring-[#3B5249] bg-white/80 pr-10"
                    data-testid="login-password-input"
                  />
                  <button type="button" onClick={() => setShowPassword(!showPassword)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-[#59615D] hover:text-[#3B5249]"
                    data-testid="toggle-password-visibility">
                    {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
              </div>
              <Button type="submit" disabled={loading}
                className="w-full rounded-full bg-[#3B5249] hover:bg-[#4F6B60] text-white h-11 transition-all duration-300"
                data-testid="login-submit-btn">
                {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : "Sign In"}
              </Button>
              <button type="button" onClick={() => setShowReset(true)}
                className="w-full text-center text-sm text-[#A66E4E] hover:text-[#3B5249] transition-colors"
                data-testid="forgot-password-link">
                <KeyRound className="w-3.5 h-3.5 inline mr-1" />Forgot Password?
              </button>
            </form>
          ) : (
            <form onSubmit={handleReset} className="space-y-5 animate-fade-in">
              <h3 className="font-heading text-xl font-medium text-[#2C3531]">Reset Password</h3>
              <div className="space-y-2">
                <Label className="text-[#2C3531] text-sm">Email Address</Label>
                <Input type="email" value={resetEmail} onChange={(e) => setResetEmail(e.target.value)}
                  placeholder="your@email.com" className="rounded-xl border-[#E5E3DB] bg-white/80"
                  data-testid="reset-email-input" />
              </div>
              <div className="space-y-2">
                <Label className="text-[#2C3531] text-sm">New Password</Label>
                <Input type="password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)}
                  placeholder="New password" className="rounded-xl border-[#E5E3DB] bg-white/80"
                  data-testid="reset-password-input" />
              </div>
              <Button type="submit" disabled={resetLoading}
                className="w-full rounded-full bg-[#A66E4E] hover:bg-[#B88262] text-white h-11"
                data-testid="reset-submit-btn">
                {resetLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : "Reset Password"}
              </Button>
              <button type="button" onClick={() => setShowReset(false)}
                className="w-full text-center text-sm text-[#59615D] hover:text-[#3B5249]"
                data-testid="back-to-login-btn">
                <ArrowLeft className="w-3.5 h-3.5 inline mr-1" />Back to Login
              </button>
            </form>
          )}
        </div>
      </div>
    </div>
  );
}
