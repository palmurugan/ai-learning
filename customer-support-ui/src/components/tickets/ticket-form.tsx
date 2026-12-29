"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { Loader2 } from "lucide-react";
import { useRouter } from "next/navigation";
import { useForm, useWatch } from "react-hook-form";
import { toast } from "sonner";
import type { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { useCreateTicket, useSimilarSearch } from "@/hooks/use-tickets";
import { ApiError } from "@/lib/api/client";
import { TITLE_MAX_LENGTH, ticketCreateSchema } from "@/lib/schemas";
import { Field } from "./field";
import { SimilarTicketList } from "./suggestion-card";

type FormValues = z.infer<typeof ticketCreateSchema>;

export function TicketForm() {
  const router = useRouter();
  const createTicket = useCreateTicket();
  const {
    register,
    handleSubmit,
    setError,
    reset,
    control,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(ticketCreateSchema),
    defaultValues: { title: "", description: "" },
  });

  const title = useWatch({ control, name: "title" });
  const description = useWatch({ control, name: "description" });
  const similar = useSimilarSearch(
    description.trim() ? `Title: ${title}\nDescription: ${description}` : "",
  );

  const onSubmit = handleSubmit((values) =>
    createTicket.mutate(values, {
      onSuccess: (ticket) => {
        // Cache Components keeps routes mounted via <Activity>; reset so revisiting /tickets/new starts blank.
        reset();
        toast.success("Ticket created");
        router.push(`/tickets/${ticket.id}`);
      },
      onError: (error) => {
        if (error instanceof ApiError) {
          for (const { field, message } of error.fieldErrors) {
            if (field === "title" || field === "description")
              setError(field, { message });
          }
        }
        toast.error(error.message);
      },
    }),
  );

  return (
    <form onSubmit={onSubmit} className="grid gap-2" noValidate>
      <Field
        id="title"
        label="Title"
        error={errors.title?.message}
        hint={`${title.length}/${TITLE_MAX_LENGTH}`}
      >
        <Input
          id="title"
          maxLength={TITLE_MAX_LENGTH}
          aria-invalid={!!errors.title}
          {...register("title")}
        />
      </Field>
      <Field
        id="description"
        label="Description"
        error={errors.description?.message}
      >
        <Textarea
          id="description"
          rows={8}
          aria-invalid={!!errors.description}
          {...register("description")}
        />
      </Field>
      {similar.data && similar.data.length > 0 && (
        <div className="grid gap-2 rounded-lg border p-3">
          <p className="text-sm font-medium">Similar resolved tickets</p>
          <SimilarTicketList matches={similar.data} />
        </div>
      )}
      <div>
        <Button type="submit" disabled={createTicket.isPending}>
          {createTicket.isPending && <Loader2 className="animate-spin" />}
          Create ticket
        </Button>
      </div>
    </form>
  );
}
