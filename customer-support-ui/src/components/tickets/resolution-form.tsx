"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { Loader2 } from "lucide-react";
import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import type { z } from "zod";

import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { useResolveTicket } from "@/hooks/use-tickets";
import { resolutionUpdateSchema } from "@/lib/schemas";
import { Field } from "./field";

type FormValues = z.infer<typeof resolutionUpdateSchema>;

/** `prefill` is an object so choosing the same suggestion twice still re-applies it. */
export function ResolutionForm({
  ticketId,
  prefill,
}: {
  ticketId: string;
  prefill?: { text: string } | null;
}) {
  const resolveTicket = useResolveTicket(ticketId);
  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(resolutionUpdateSchema),
    defaultValues: { resolution: "" },
  });

  useEffect(() => {
    if (prefill) setValue("resolution", prefill.text, { shouldValidate: true });
  }, [prefill, setValue]);

  const onSubmit = handleSubmit((values) =>
    resolveTicket.mutate(values, {
      onSuccess: () => toast.success("Ticket resolved"),
      onError: (error) => toast.error(error.message),
    }),
  );

  return (
    <form onSubmit={onSubmit} className="grid gap-2" noValidate>
      <Field
        id="resolution"
        label="Resolution"
        error={errors.resolution?.message}
      >
        <Textarea
          id="resolution"
          rows={6}
          aria-invalid={!!errors.resolution}
          {...register("resolution")}
        />
      </Field>
      <div>
        <Button type="submit" disabled={resolveTicket.isPending}>
          {resolveTicket.isPending && <Loader2 className="animate-spin" />}
          Resolve ticket
        </Button>
      </div>
    </form>
  );
}
