/**
 * Indian Rupee Number Formatter
 * 1500 -> ₹1,500
 * 100000 -> ₹1,00,000
 */
export function formatINR(amount: number | string | undefined | null): string {
  if (amount === undefined || amount === null || isNaN(Number(amount))) {
    return '₹0';
  }
  const num = Number(amount);
  const isNegative = num < 0;
  const absNum = Math.abs(num);

  const parts = absNum.toFixed(2).split('.');
  const intPart = parts[0];
  const fracPart = parts[1];

  let formattedInt = '';
  if (intPart.length <= 3) {
    formattedInt = intPart;
  } else {
    const lastThree = intPart.slice(-3);
    const rest = intPart.slice(0, -3);
    const groups: string[] = [];
    let r = rest;
    while (r.length > 2) {
      groups.push(r.slice(-2));
      r = r.slice(0, -2);
    }
    if (r.length > 0) {
      groups.push(r);
    }
    groups.reverse();
    formattedInt = groups.join(',') + ',' + lastThree;
  }

  const result = fracPart === '00' ? `₹${formattedInt}` : `₹${formattedInt}.${fracPart}`;
  return isNegative ? `-${result}` : result;
}

export function formatDateTime(isoString?: string): string {
  if (!isoString) return 'Today';
  try {
    const d = new Date(isoString);
    if (isNaN(d.getTime())) return isoString;
    return d.toLocaleDateString('en-IN', {
      day: 'numeric',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit',
      hour12: true
    });
  } catch {
    return isoString;
  }
}
