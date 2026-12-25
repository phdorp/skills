/** One line per record, the columns being the record's own fields. */
export function toCsv(records: readonly object[]): string {
  if (records.length === 0) return "";
  const names = Object.keys(records[0]);
  const rows = records.map((record) =>
    names.map((name) => String((record as Record<string, unknown>)[name])).join(","),
  );
  return [names.join(","), ...rows].join("\n");
}
