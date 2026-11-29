export function greetGroup(primary: string, secondary: string, loud?: boolean): string {
    const normalize = (s: string) => {
        const trimmed = s.replace(/^[\t\n\r\f\v ]+|[\t\n\r\f\v ]+$/g, '');
        if (!trimmed) return '';
        const hasLetters = /[a-zA-Z]/.test(trimmed);
        if (!hasLetters) return trimmed;
        const isAllUpper = /^[^a-zA-Z]*[A-Z]+[^a-zA-Z]*$/.test(trimmed) && /[A-Z]/.test(trimmed);
        const isAllLower = /^[^a-zA-Z]*[a-z]+[^a-zA-Z]*$/.test(trimmed) && /[a-z]/.test(trimmed);
        if (isAllUpper || isAllLower) {
            return trimmed.replace(/[a-zA-Z]+/g, (match) => match.charAt(0).toUpperCase() + match.slice(1).toLowerCase());
        }
        return trimmed;
    };

    const addressee1 = normalize(primary);
    const addressee2 = normalize(secondary);
    const addressees = [addressee1, addressee2].filter(Boolean);

    let address = '';
    if (addressees.length === 0) {
        address = 'World';
    } else if (addressees.length === 1) {
        address = addressees[0];
    } else {
        address = `${addressees[0]} and ${addressees[1]}`;
    }

    let greeting = `Hello, ${address}!`;

    if (loud) {
        greeting = greeting.toUpperCase();
        greeting = greeting.replace(/!/g, '!!!');
    }

    return greeting;
}