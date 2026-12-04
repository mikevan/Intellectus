#include "hierarchy.hpp"
#include <sstream>
#include <algorithm>
#include <stdexcept>
#include <iostream>
using namespace nsr;
int main(){
    unsigned checks=0;
    auto check=[&](bool v){if(!v)throw std::runtime_error("hierarchy check failed");++checks;};
    auto fails=[&](auto f){bool caught=false;try{f();}catch(const std::runtime_error&){caught=true;}check(caught);};
    Hierarchy h{
      {"observed","primitive","flow-a","flow-b","relationship","capability","mission","description","scope","different scope","counterexample"},
      {{Level::Evidence,Qualification::Verified,0,7,8},
       {Level::Primitive,Qualification::Hypothesized,1,7,8},
       {Level::Flow,Qualification::Verified,2,7,8},
       {Level::Flow,Qualification::Hypothesized,3,7,8},
       {Level::Relationship,Qualification::Hypothesized,4,7,8,RelationKind::Enables},
       {Level::Capability,Qualification::Hypothesized,5,7,8},
       {Level::Mission,Qualification::Hypothesized,6,7,8}},
      {{0,2,LinkKind::EvidenceFor},{1,2,LinkKind::Composition},
       {2,4,LinkKind::RelationSource},{3,4,LinkKind::RelationTarget},
       {2,5,LinkKind::Composition},{3,5,LinkKind::Composition},{4,5,LinkKind::Composition},
       {5,6,LinkKind::Composition}}
    };
    h.validate();
    check(h.dependencies(6)==std::vector<Id>({0,1,2,3,4,5}));
    check(h.dependents(0)==std::vector<Id>({2,4,5,6}));
    check(h.nodes[5].qualification==Qualification::Hypothesized&&h.nodes[6].qualification==Qualification::Hypothesized);
    std::stringstream binary;encode_hierarchy(h,binary);auto bytes=binary.str();binary.seekg(0);
    auto decoded=decode_hierarchy(binary);std::ostringstream again;encode_hierarchy(decoded,again);check(again.str()==bytes);
    auto unclassified=h;unclassified.nodes[4].relation=RelationKind::Unclassified;unclassified.validate();check(unclassified.dependencies(6)==h.dependencies(6));
    auto promoted=h;promoted.nodes[5].qualification=Qualification::Verified;fails([&]{promoted.validate();});
    auto scope=h;scope.nodes[2].scope=9;fails([&]{scope.validate();});
    auto contradicted=h;contradicted.nodes.push_back({Level::Evidence,Qualification::Verified,10,7,8});
    contradicted.links.push_back({7,2,LinkKind::EvidenceAgainst});fails([&]{contradicted.validate();});
    contradicted.nodes[2].qualification=Qualification::Contradicted;contradicted.validate();check(contradicted.dependencies(6).size()==7);
    auto ungrounded=h;ungrounded.nodes[3].qualification=Qualification::Contradicted;fails([&]{ungrounded.validate();});
    auto cycle=h;cycle.links.push_back({6,5,LinkKind::Composition});fails([&]{cycle.validate();});
    auto no_endpoint=h;no_endpoint.links.erase(no_endpoint.links.begin()+3);fails([&]{no_endpoint.validate();});
    auto duplicate=h;duplicate.links.push_back(duplicate.links[0]);fails([&]{duplicate.validate();});
    auto no_mission=h;no_mission.links.pop_back();fails([&]{no_mission.validate();});
    auto invalid=h;invalid.nodes[5].level=static_cast<Level>(255);fails([&]{invalid.validate();});
    std::istringstream truncated(bytes.substr(0,bytes.size()-1));fails([&]{decode_hierarchy(truncated);});
    std::istringstream trailing(bytes+"x");fails([&]{decode_hierarchy(trailing);});
    std::cout<<"Hierarchical semantic graph: "<<checks<<" checks passed; fixture "<<bytes.size()<<" bytes\n";
}
