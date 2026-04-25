import { useState, useEffect } from "react";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Clock, LogIn, LogOut as LogOutIcon } from "lucide-react";

const API = "/api";

export default function AttendanceCheckIn() {
  const [att, setAtt] = useState(null);
  const [loading, setLoading] = useState(false);

  const fetchToday = async () => {
    try {
      const { data } = await axios.get(`${API}/attendance/today`);
      setAtt(data.attendance);
    } catch {}
  };
  useEffect(() => { fetchToday(); }, []);

  const checkIn = async () => {
    setLoading(true);
    try {
      const { data } = await axios.post(`${API}/attendance/check-in`);
      setAtt(data.attendance);
      toast.success(data.message || "Checked in!");
    } catch { toast.error("Check-in failed"); }
    setLoading(false);
  };

  const checkOut = async () => {
    setLoading(true);
    try {
      const { data } = await axios.post(`${API}/attendance/check-out`);
      setAtt(data.attendance);
      toast.success("Checked out!");
    } catch (e) { toast.error(e.response?.data?.detail || "Check-out failed"); }
    setLoading(false);
  };

  if (!att) {
    return (
      <Button
        size="sm"
        onClick={checkIn}
        disabled={loading}
        data-testid="check-in-btn"
        className="rounded-full bg-[#6B8E6B] hover:bg-[#7BA17B] text-white text-[11px] h-8 px-3"
      >
        <LogIn className="w-3 h-3 mr-1" />Check In
      </Button>
    );
  }

  if (!att.logout_time) {
    return (
      <div className="flex items-center gap-2" data-testid="checked-in-status">
        <span className="text-[10px] text-[#6B8E6B] font-medium hidden sm:inline">
          <Clock className="w-3 h-3 inline mr-0.5" />In: {att.login_time}
        </span>
        <Button
          size="sm"
          variant="outline"
          onClick={checkOut}
          disabled={loading}
          data-testid="check-out-btn"
          className="rounded-full border-[#A66E4E] text-[#A66E4E] text-[11px] h-8 px-3"
        >
          <LogOutIcon className="w-3 h-3 mr-1" />Check Out
        </Button>
      </div>
    );
  }

  return (
    <div className="flex items-center gap-1 text-[10px] text-[#59615D]" data-testid="attendance-done">
      <Clock className="w-3 h-3" />
      <span className="hidden sm:inline">{att.login_time} - {att.logout_time} ({att.hours_worked}h)</span>
      <span className="sm:hidden">{att.hours_worked}h</span>
    </div>
  );
}
