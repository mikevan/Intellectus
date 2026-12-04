#pragma once
#include "engine.hpp"
#include <iosfwd>
namespace nsr {
enum class Level : std::uint8_t { Evidence, Primitive, Flow, Relationship, Capability, Mission };
enum class Qualification : std::uint8_t { Hypothesized, Verified, Contradicted };
enum class RelationKind : std::uint8_t { None, Enables, Requires, Modifies, Prevents, Observes, Restores, Verifies, Unclassified };
enum class LinkKind : std::uint8_t { Composition, EvidenceFor, EvidenceAgainst, RelationSource, RelationTarget };
struct KnowledgeNode {
    Level level;
    Qualification qualification;
    Id name;
    Id description;
    Id scope;
    RelationKind relation = RelationKind::None;
};
struct KnowledgeLink { Id lower; Id higher; LinkKind kind; };
struct Hierarchy {
    std::vector<std::string> symbols;
    std::vector<KnowledgeNode> nodes;
    std::vector<KnowledgeLink> links;
    void validate() const;
    // Traversal includes all lower-level nodes, not only verified ones.
    std::vector<Id> dependencies(Id node) const;
    std::vector<Id> dependents(Id node) const;
};
void encode_hierarchy(const Hierarchy&, std::ostream&);
Hierarchy decode_hierarchy(std::istream&);
}
