export const observed = (fields) => ({ status: 'observed', ...fields });
export const proposed = (fields) => ({ status: 'proposed', ...fields });
export const unresolved = (reason) => ({ status: 'unresolved', reason });
