#pragma once
#include <cstdint>
#include <map>
#include <string>
#include <vector>
#include <iosfwd>

namespace nsr {
// Identity and ordering are model independent. References index the symbol table.
using Id = std::uint32_t;
constexpr Id none = UINT32_MAX;
enum class Primitive : std::uint8_t {
    Trigger, Transform, Decision, StateInteraction, Iteration,
    ResourceLifecycle, ExternalEffect, Outcome
};
enum class Op : std::uint8_t { Nop, AtLeast, Equal, Set, Add, Accept, Reject, Subtract };
enum class Operand : std::uint8_t { Literal, State, Input };
struct Node {
    Primitive primitive;
    Op op;
    Id subject = none;         // state field symbol, when used
    std::int64_t value = 0;
    Id next = none;
    Id otherwise = none;
    Id evidence = none;        // symbol identifying a source/evidence reference
    Operand operand = Operand::Literal;
    Id operand_ref = none;
    Operand subject_source = Operand::State; // Input is allowed for decisions only
};
struct Flow { Id name; Id entry; };
struct Relation { Id from_flow; Id to_flow; Id meaning; Id evidence; };
struct Graph {
    std::vector<std::string> symbols;
    std::vector<Node> nodes;
    std::vector<Flow> flows;
    std::vector<Relation> relations;
    void validate() const;
};
using State = std::map<Id, std::int64_t>;
struct Epoch { std::uint64_t sequence = 0; State fields; };
struct Result {
    bool accepted;
    Epoch after;
    std::vector<Id> visited;
};
void encode(const Graph&, std::ostream&);
Graph decode(std::istream&);
Result predict(const Graph&, Id flow, const Epoch& before, const State& inputs = {});
}
