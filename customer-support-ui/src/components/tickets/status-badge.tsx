import { Badge } from "@/components/ui/badge";
import type { TicketStatus } from "@/types/ticket";

export function StatusBadge({ status }: { status: TicketStatus }) {
  return status === "resolved" ? (
    <Badge className="bg-emerald-600 text-white hover:bg-emerald-600">
      Resolved
    </Badge>
  ) : (
    <Badge variant="secondary">Open</Badge>
  );
}
