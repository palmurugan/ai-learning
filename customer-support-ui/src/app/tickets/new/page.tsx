import { TicketForm } from "@/components/tickets/ticket-form";

export const metadata = { title: "New ticket" };

export default function NewTicketPage() {
  return (
    <div className="grid gap-6">
      <h1 className="text-2xl font-semibold tracking-tight">New ticket</h1>
      <TicketForm />
    </div>
  );
}
