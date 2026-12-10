const field = "w-full rounded-md border bg-transparent px-3 py-2";

export type FieldErrors = { title?: string; body?: string };

export function NoteFields({
  errors,
  defaultTitle,
  defaultBody,
}: {
  errors: FieldErrors;
  defaultTitle?: string;
  defaultBody?: string;
}) {
  return (
    <>
      <label className="flex flex-col gap-1">
        Title
        <input
          name="title"
          defaultValue={defaultTitle}
          className={field}
          aria-invalid={Boolean(errors.title)}
          aria-describedby={errors.title ? "title-error" : undefined}
        />
      </label>
      {errors.title && (
        <p id="title-error" role="alert" className="text-danger text-sm">
          {errors.title}
        </p>
      )}
      <label className="flex flex-col gap-1">
        Text
        <textarea
          name="body"
          rows={5}
          defaultValue={defaultBody}
          className={field}
          aria-invalid={Boolean(errors.body)}
          aria-describedby={errors.body ? "body-error" : undefined}
        />
      </label>
      {errors.body && (
        <p id="body-error" role="alert" className="text-danger text-sm">
          {errors.body}
        </p>
      )}
    </>
  );
}
