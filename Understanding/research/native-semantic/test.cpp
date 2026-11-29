#include "engine.hpp"
#include <sstream>
#include <iostream>
#include <stdexcept>
using namespace nsr;
int main() {
    unsigned checks=0;
    auto check=[&](bool v){if(!v)throw std::runtime_error("check failed");++checks;};
    auto throws=[&](auto f){bool caught=false;try{f();}catch(const std::runtime_error&){caught=true;}check(caught);};
    // Synthetic bounded arithmetic fixture, not acquired MVS knowledge.
    Graph g{
        {"balance","reserved","reserve-two","release-two","enables","synthetic fixture"},
        {
          {Primitive::Trigger,Op::Nop,none,0,1,none,5},
          {Primitive::Decision,Op::AtLeast,0,2,2,5,5},
          {Primitive::StateInteraction,Op::Add,0,-2,3,none,5},
          {Primitive::StateInteraction,Op::Add,1,2,4,none,5},
          {Primitive::Outcome,Op::Accept},
          {Primitive::Outcome,Op::Reject},
          {Primitive::Trigger,Op::Nop,none,0,7},
          {Primitive::Decision,Op::AtLeast,1,2,8,5},
          {Primitive::StateInteraction,Op::Add,1,-2,9},
          {Primitive::StateInteraction,Op::Add,0,2,4}
        }, {{2,0},{3,6}}, {{0,1,4,5}}
    };
    std::stringstream buf(std::ios::in|std::ios::out|std::ios::binary);
    encode(g,buf);const auto bytes=buf.str();buf.seekg(0);auto copy=decode(buf);
    std::ostringstream again;encode(copy,again);check(bytes==again.str());
    check(copy.relations.size()==1&&copy.relations[0].evidence==5);
    Epoch before{0,{{0,3},{1,0}}};
    auto rejected=predict(copy,1,before);check(!rejected.accepted&&rejected.after.fields==before.fields&&rejected.after.sequence==0);
    auto reserved=predict(copy,0,before);check(reserved.accepted&&reserved.after.fields.at(0)==1&&reserved.after.fields.at(1)==2&&reserved.after.sequence==1);
    check(before.fields.at(0)==3&&reserved.visited.size()==5);
    auto second=predict(copy,0,reserved.after);check(!second.accepted&&second.after.fields==reserved.after.fields&&second.after.sequence==1);
    auto released=predict(copy,1,reserved.after);check(released.accepted&&released.after.fields==before.fields&&released.after.sequence==2);
    auto missing=before;missing.fields.erase(0);throws([&]{predict(copy,0,missing);});
    auto overflow=before;overflow.fields[1]=INT64_MAX;throws([&]{predict(copy,0,overflow);});
    auto broken=copy;broken.nodes[0].next=999;throws([&]{broken.validate();});
    auto loop=copy;loop.nodes[0].next=0;throws([&]{predict(loop,0,before);});
    auto unsupported=copy;unsupported.nodes[0].primitive=Primitive::ExternalEffect;throws([&]{predict(unsupported,0,before);});
    // A rejection after a tentative write must roll back the entire modeled state.
    auto rollback=copy;rollback.nodes[3].next=5;
    auto refused=predict(rollback,0,before);check(!refused.accepted&&refused.after.fields==before.fields);
    auto duplicate=copy;duplicate.symbols.push_back(duplicate.symbols[0]);throws([&]{duplicate.validate();});
    auto bad_primitive=copy;bad_primitive.nodes[0].primitive=static_cast<Primitive>(255);throws([&]{bad_primitive.validate();});
    auto max_epoch=before;max_epoch.sequence=UINT64_MAX;throws([&]{predict(copy,0,max_epoch);});
    // Preserve all candidate tags, including non-executable placeholders.
    auto tags=copy;
    for(auto p:{Primitive::Transform,Primitive::Iteration,Primitive::ResourceLifecycle,Primitive::ExternalEffect})
        tags.nodes.push_back({p,Op::Nop,none,0,4});
    std::stringstream all_tags;encode(tags,all_tags);all_tags.seekg(0);auto decoded_tags=decode(all_tags);
    check(decoded_tags.nodes.size()==tags.nodes.size()&&decoded_tags.nodes.back().primitive==Primitive::ExternalEffect);
    std::istringstream truncated(bytes.substr(0,bytes.size()-1));throws([&]{decode(truncated);});
    std::istringstream extra(bytes+"x");throws([&]{decode(extra);});
    std::cout<<"Native semantic foundation: "<<checks<<" checks passed; fixture binary "<<bytes.size()<<" bytes\n";
}
