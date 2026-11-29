# Hello World interprocedural pilot

Extend the successful joined-evidence handoff to hello_many. Exercise an empty list, one explicit name, and two names. Independently trace the actual caller and callee. Check the call site, arguments, default binding, and return. Record path decision counts separately from function-level MBCC.

Send three packets in the same conversation. The first contains the verified caller paths and function metrics. The second identifies the functions and parameters. The third joins each invocation to the verified path and any observed call to hello. Expect ACK before the final marker. The final explanation must state that zero names call hello without an argument and use its default, one name calls hello with that name, and multiple names are handled directly without calling hello. Both call outcomes must flow back to the caller as returned strings. A claim that the default triggers hello's fallback assignment fails.
