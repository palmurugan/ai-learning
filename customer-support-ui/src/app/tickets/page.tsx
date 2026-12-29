import Link from "next/link";

import { TicketList } from "@/components/tickets/ticket-list";
import { buttonVariants } from "@/components/ui/button";

export const metadata = { title: "Tickets" };

export default function TicketsPage() {
  return (
    <div className="grid gap-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold tracking-tight">Tickets</h1>
        <Link href="/tickets/new" className={buttonVariants()}>
          New ticket
        </Link>
      </div>
      <TicketList />
    </div>
  );
}
