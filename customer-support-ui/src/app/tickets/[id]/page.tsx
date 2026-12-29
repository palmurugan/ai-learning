import { Suspense } from "react";

import { TicketDetail } from "@/components/tickets/ticket-detail";

async function TicketContent({ params }: Pick<PageProps<"/tickets/[id]">, "params">) {
  const { id } = await params;
  return <TicketDetail id={id} />;
}

export default function TicketPage(props: PageProps<"/tickets/[id]">) {
  return (
    <Suspense>
      <TicketContent params={props.params} />
    </Suspense>
  );
}
