export function showsHousing(search: string) {
  return new URLSearchParams(search).get("housing") !== "0";
}
