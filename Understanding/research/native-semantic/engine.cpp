#include "engine.hpp"
#include <array>
#include <istream>
#include <ostream>
#include <limits>
#include <stdexcept>
#include <set>
#include <cstring>

namespace nsr {
namespace {
constexpr std::uint32_t limit = 100000;
constexpr std::uint32_t max_symbol_bytes = 1024*1024;
constexpr std::uint64_t max_total_symbol_bytes = 16*1024*1024;
void require(bool ok, const char* detail) { if (!ok) throw std::runtime_error(detail); }
void put(std::ostream& s, std::uint64_t v, unsigned bytes) {
    for (unsigned i=0;i<bytes;++i) s.put(static_cast<char>((v>>(8*i))&0xff));
    require(bool(s),"binary write failed");
}
std::uint64_t get(std::istream& s,unsigned bytes) {
    std::uint64_t v=0;
    for(unsigned i=0;i<bytes;++i) {
        auto c=s.get(); require(c!=std::char_traits<char>::eof(),"truncated graph");
        v|=std::uint64_t(static_cast<unsigned char>(c))<<(8*i);
    }
    return v;
}
Id u32(std::istream& s){return static_cast<Id>(get(s,4));}
std::uint32_t count(std::istream& s){auto v=u32(s);require(v<=limit,"record limit");return v;}
std::int64_t signed64(std::uint64_t v) {
    if(v<=std::uint64_t(INT64_MAX)) return static_cast<std::int64_t>(v);
    return -1-static_cast<std::int64_t>(UINT64_MAX-v);
}
bool valid_pair(Primitive p, Op op) {
    switch(op) {
        case Op::Nop: return p!=Primitive::Decision && p!=Primitive::Outcome;
        case Op::AtLeast: case Op::Equal: return p==Primitive::Decision;
        case Op::Set: case Op::Add: case Op::Subtract: return p==Primitive::StateInteraction || p==Primitive::Transform;
        case Op::Accept: case Op::Reject: return p==Primitive::Outcome;
    }
    return false;
}
}
void Graph::validate() const {
    require(symbols.size()<=limit && nodes.size()<=limit && flows.size()<=limit && relations.size()<=limit,"record limit");
    std::uint64_t all=0;
    std::set<std::string> unique;
    for(const auto& s:symbols) {
        all+=s.size(); require(!s.empty() && s.size()<=max_symbol_bytes && all<=max_total_symbol_bytes,"symbol limit");
        require(unique.insert(s).second,"duplicate symbol");
    }
    auto sym=[&](Id i){return i<symbols.size();};
    auto node=[&](Id i){return i<nodes.size();};
    std::set<Id> names;
    for(const auto& f:flows) require(sym(f.name)&&node(f.entry)&&names.insert(f.name).second,"invalid flow");
    for(const auto& r:relations) require(r.from_flow<flows.size()&&r.to_flow<flows.size()&&sym(r.meaning)&&(r.evidence==none||sym(r.evidence)),"invalid relation");
    for(const auto& n:nodes) {
        require(static_cast<unsigned>(n.primitive)<=7 && valid_pair(n.primitive,n.op),"invalid primitive/op");
        require(n.evidence==none||sym(n.evidence),"invalid evidence reference");
        bool decision=n.op==Op::AtLeast||n.op==Op::Equal;
        bool outcome=n.op==Op::Accept||n.op==Op::Reject;
        bool field=decision||n.op==Op::Set||n.op==Op::Add||n.op==Op::Subtract;
        require(n.subject_source==Operand::State||(decision&&n.subject_source==Operand::Input),"invalid subject source");
        require(n.operand==Operand::Literal||n.operand==Operand::State||n.operand==Operand::Input,"invalid operand kind");
        require(n.operand==Operand::Literal?n.operand_ref==none:(field&&sym(n.operand_ref)&&n.value==0),"invalid operand reference");
        require(field||n.value==0,"unused literal");
        require(field?sym(n.subject):n.subject==none,"invalid state reference");
        require(outcome?n.next==none:node(n.next),"invalid next node");
        require(decision?node(n.otherwise):n.otherwise==none,"invalid alternative");
    }
}
void encode(const Graph& g,std::ostream& s) {
    g.validate(); s.write("NSR2",4);
    put(s,g.symbols.size(),4);put(s,g.nodes.size(),4);put(s,g.flows.size(),4);put(s,g.relations.size(),4);
    for(const auto& x:g.symbols){put(s,x.size(),4);s.write(x.data(),static_cast<std::streamsize>(x.size()));require(bool(s),"binary write failed");}
    for(const auto& n:g.nodes){put(s,static_cast<unsigned>(n.primitive),1);put(s,static_cast<unsigned>(n.op),1);put(s,n.subject,4);put(s,static_cast<std::uint64_t>(n.value),8);put(s,n.next,4);put(s,n.otherwise,4);put(s,n.evidence,4);put(s,static_cast<unsigned>(n.operand),1);put(s,n.operand_ref,4);put(s,static_cast<unsigned>(n.subject_source),1);}
    for(const auto& f:g.flows){put(s,f.name,4);put(s,f.entry,4);}
    for(const auto& r:g.relations){put(s,r.from_flow,4);put(s,r.to_flow,4);put(s,r.meaning,4);put(s,r.evidence,4);}
}
Graph decode(std::istream& s) {
    char magic[4];s.read(magic,4);require(bool(s)&&(std::memcmp(magic,"NSR1",4)==0||std::memcmp(magic,"NSR2",4)==0),"unknown graph format");
    bool v2=std::memcmp(magic,"NSR2",4)==0;
    auto ns=count(s),nn=count(s),nf=count(s),nr=count(s);
    Graph g;std::uint64_t all=0;
    for(Id i=0;i<ns;++i){auto n=u32(s);all+=n;require(n<=max_symbol_bytes&&all<=max_total_symbol_bytes,"symbol limit");std::string x(n,'\0');s.read(x.data(),n);require(bool(s),"truncated symbol");g.symbols.push_back(std::move(x));}
    for(Id i=0;i<nn;++i){Node n{};n.primitive=static_cast<Primitive>(get(s,1));n.op=static_cast<Op>(get(s,1));n.subject=u32(s);n.value=signed64(get(s,8));n.next=u32(s);n.otherwise=u32(s);n.evidence=u32(s);if(v2){n.operand=static_cast<Operand>(get(s,1));n.operand_ref=u32(s);n.subject_source=static_cast<Operand>(get(s,1));}else require(static_cast<unsigned>(n.op)<=static_cast<unsigned>(Op::Reject),"invalid NSR1 opcode");g.nodes.push_back(n);}
    for(Id i=0;i<nf;++i)g.flows.push_back({u32(s),u32(s)});
    for(Id i=0;i<nr;++i)g.relations.push_back({u32(s),u32(s),u32(s),u32(s)});
    require(s.peek()==std::char_traits<char>::eof()&&!s.bad(),"trailing graph data");
    g.validate();return g;
}
Result predict(const Graph& g,Id flow,const Epoch& before,const State& inputs) {
    g.validate();require(flow<g.flows.size(),"unknown flow");
    for(const auto& f:before.fields) require(f.first<g.symbols.size(),"invalid state field");
    for(const auto& f:inputs) require(f.first<g.symbols.size(),"invalid input field");
    Epoch working=before;std::vector<Id> trace;std::set<Id> seen;
    Id current=g.flows[flow].entry;
    while(true) {
        require(seen.insert(current).second,"cycles unsupported in v0");
        const auto& n=g.nodes[current];trace.push_back(current);
        if(n.primitive==Primitive::Iteration||n.primitive==Primitive::ResourceLifecycle||n.primitive==Primitive::ExternalEffect)
            throw std::runtime_error("primitive stored but not executable in v0");
        auto lookup=[&](Operand source,Id ref)->std::int64_t {
            const auto& values=source==Operand::Input?inputs:working.fields;
            auto it=values.find(ref);require(it!=values.end(),"unknown operand value");return it->second;
        };
        auto field=[&](){return lookup(n.subject_source,n.subject);};
        auto rhs=[&](){return n.operand==Operand::Literal?n.value:lookup(n.operand,n.operand_ref);};
        switch(n.op) {
            case Op::Nop:current=n.next;break;
            case Op::AtLeast:current=field()>=rhs()?n.next:n.otherwise;break;
            case Op::Equal:current=field()==rhs()?n.next:n.otherwise;break;
            case Op::Set:working.fields[n.subject]=rhs();current=n.next;break;
            case Op::Add:{auto v=field(),r=rhs();require(!(r>0&&v>INT64_MAX-r)&&!(r<0&&v<INT64_MIN-r),"state arithmetic overflow");working.fields[n.subject]=v+r;current=n.next;break;}
            case Op::Subtract:{auto v=field(),r=rhs();require(!(r>0&&v<INT64_MIN+r)&&!(r<0&&v>INT64_MAX+r),"state arithmetic overflow");working.fields[n.subject]=v-r;current=n.next;break;}
            case Op::Accept:require(before.sequence<UINT64_MAX,"epoch overflow");working.sequence=before.sequence+1;return {true,std::move(working),std::move(trace)};
            case Op::Reject:return {false,before,std::move(trace)};
        }
    }
}
}
