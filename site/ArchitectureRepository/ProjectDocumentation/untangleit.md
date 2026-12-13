# UntangleIt

UntangleIt identifies complex methods and guides a developer through a smaller implementation. It compares measurements and behavioral observations before and after an edit.

## Review a refactoring

When replacing a nested decision with a simpler expression, compare both the complexity measures and the outcomes on either side of each boundary. A one-unit shift can change the result while leaving the complexity score unchanged.

The developer reviews the evidence. Agreement on observed cases leaves untested behavior open.

## Source and examples

- [Verification code](https://github.com/mikevan/Intellectus/blob/main/UntangleIt/src/verification.ts)
- [UntangleIt source directory](https://github.com/mikevan/Intellectus/tree/main/UntangleIt)
- [Inspect a boundary control](rt-1.md)
- [Developer guide](developer-guide.md)
