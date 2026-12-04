#include "hierarchy.hpp"
#include <istream>
#include <ostream>
#include <stdexcept>
#include <set>
#include <tuple>
#include <cstring>
namespace nsr {
namespace {
constexpr Id limit=100000;
void check(bool ok,const char* msg){if(!ok)throw std::runtime_error(msg);}
void put(std::ostream& out,std::uint32_t n,unsigned size){
    for(unsigned i=0;i<size;++i)out.put(static_cast<char>((n>>(i*8))&255u));
    check(bool(out),"hierarchy write failed");
}
Id get(std::istream& in,unsigned size){
    Id n=0;for(unsigned i=0;i<size;++i){int c=in.get();check(c!=std::char_traits<char>::eof(),"truncated hierarchy");n|=Id(static_cast<unsigned char>(c))<<(i*8);}return n;
}
Id count(std::istream& in){Id n=get(in,4);check(n<=limit,"hierarchy record limit");return n;}
bool eligible(Level a,Level b){
    return (a==Level::Primitive&&b==Level::Flow)||
           ((a==Level::Flow||a==Level::Relationship)&&b==Level::Capability)||
           (a==Level::Capability&&b==Level::Mission);
}
std::vector<Id> traverse(const Hierarchy& h,Id node,bool downward){
    h.validate();check(node<h.nodes.size(),"unknown hierarchy node");
    std::vector<std::vector<Id>> adjacent(h.nodes.size());
    for(const auto& e:h.links) {
        if(downward)adjacent[e.higher].push_back(e.lower);
        else adjacent[e.lower].push_back(e.higher);
    }
    std::set<Id> result;
    std::vector<Id> pending{node};
    while(!pending.empty()){
        auto current=pending.back();pending.pop_back();
        for(auto n:adjacent[current])if(result.insert(n).second)pending.push_back(n);
    }
    return {result.begin(),result.end()};
}
}
void Hierarchy::validate() const{
    check(symbols.size()<=limit&&nodes.size()<=limit&&links.size()<=limit,"hierarchy record limit");
    std::set<std::string> unique;std::size_t total=0;
    for(const auto& s:symbols){total+=s.size();check(!s.empty()&&s.size()<=1024*1024&&total<=16*1024*1024&&unique.insert(s).second,"invalid hierarchy symbol");}
    std::set<Id> names;
    auto valid_symbol=[&](Id x){return x<symbols.size();};
    for(const auto& n:nodes){
        check(static_cast<unsigned>(n.level)<=5&&static_cast<unsigned>(n.qualification)<=2&&static_cast<unsigned>(n.relation)<=8,"invalid hierarchy tag");
        check(valid_symbol(n.name)&&valid_symbol(n.description)&&valid_symbol(n.scope)&&names.insert(n.name).second,"invalid hierarchy reference or duplicate name");
        check((n.level==Level::Relationship)==(n.relation!=RelationKind::None),"relationship tag mismatch");
    }
    std::vector<unsigned> source_count(nodes.size()),target_count(nodes.size()),support(nodes.size()),against(nodes.size()),members(nodes.size());
    std::set<std::tuple<Id,Id,LinkKind>> seen;
    for(const auto& l:links){
        check(l.lower<nodes.size()&&l.higher<nodes.size()&&static_cast<unsigned>(l.kind)<=4,"invalid hierarchy link");
        check(seen.emplace(l.lower,l.higher,l.kind).second,"duplicate hierarchy link");
        const auto& lo=nodes[l.lower];const auto& hi=nodes[l.higher];
        check(static_cast<unsigned>(lo.level)<static_cast<unsigned>(hi.level),"cycle or invalid hierarchy direction");
        switch(l.kind){
        case LinkKind::Composition:
            check(eligible(lo.level,hi.level),"invalid composition levels");++members[l.higher];break;
        case LinkKind::EvidenceFor:case LinkKind::EvidenceAgainst:
            check(lo.level==Level::Evidence&&hi.level!=Level::Evidence,"invalid evidence link");
            if(lo.qualification==Qualification::Verified&&lo.scope==hi.scope){
                if(l.kind==LinkKind::EvidenceFor)++support[l.higher];else ++against[l.higher];
            }
            break;
        case LinkKind::RelationSource:case LinkKind::RelationTarget:
            check(lo.level==Level::Flow&&hi.level==Level::Relationship,"invalid relation endpoint");
            if(l.kind==LinkKind::RelationSource)++source_count[l.higher];else ++target_count[l.higher];break;
        }
    }
    for(Id i=0;i<nodes.size();++i){
        const auto& n=nodes[i];
        if(n.level==Level::Relationship)check(source_count[i]==1&&target_count[i]==1,"relationship requires exactly two endpoint roles");
        if(n.level==Level::Capability||n.level==Level::Mission)check(members[i]>0,"abstraction has no constituent");
        if(n.level!=Level::Evidence){
            if(n.qualification==Qualification::Verified)check(support[i]>0&&against[i]==0,"verified claim lacks direct scoped evidence or is contradicted");
            if(n.qualification==Qualification::Contradicted)check(against[i]>0,"contradicted claim lacks direct scoped counterevidence");
        }
    }
}
std::vector<Id> Hierarchy::dependencies(Id node)const{return traverse(*this,node,true);}
std::vector<Id> Hierarchy::dependents(Id node)const{return traverse(*this,node,false);}
void encode_hierarchy(const Hierarchy& h,std::ostream& out){
    h.validate();out.write("NSH1",4);put(out,static_cast<Id>(h.symbols.size()),4);put(out,static_cast<Id>(h.nodes.size()),4);put(out,static_cast<Id>(h.links.size()),4);
    for(const auto& s:h.symbols){put(out,static_cast<Id>(s.size()),4);out.write(s.data(),static_cast<std::streamsize>(s.size()));check(bool(out),"symbol write failed");}
    for(const auto& n:h.nodes){put(out,static_cast<Id>(n.level),1);put(out,static_cast<Id>(n.qualification),1);put(out,n.name,4);put(out,n.description,4);put(out,n.scope,4);put(out,static_cast<Id>(n.relation),1);}
    for(const auto& l:h.links){put(out,l.lower,4);put(out,l.higher,4);put(out,static_cast<Id>(l.kind),1);}
}
Hierarchy decode_hierarchy(std::istream& in){
    char magic[4];in.read(magic,4);check(bool(in)&&std::memcmp(magic,"NSH1",4)==0,"unknown hierarchy format");
    auto ns=count(in),nn=count(in),nl=count(in);Hierarchy h;std::size_t total=0;
    for(Id i=0;i<ns;++i){Id len=get(in,4);total+=len;check(len&&len<=1024*1024&&total<=16*1024*1024,"hierarchy symbol limit");std::string s(len,'\0');in.read(s.data(),len);check(bool(in),"truncated hierarchy symbol");h.symbols.push_back(std::move(s));}
    for(Id i=0;i<nn;++i){KnowledgeNode n{};n.level=static_cast<Level>(get(in,1));n.qualification=static_cast<Qualification>(get(in,1));n.name=get(in,4);n.description=get(in,4);n.scope=get(in,4);n.relation=static_cast<RelationKind>(get(in,1));h.nodes.push_back(n);}
    for(Id i=0;i<nl;++i)h.links.push_back({get(in,4),get(in,4),static_cast<LinkKind>(get(in,1))});
    check(in.peek()==std::char_traits<char>::eof()&&!in.bad(),"trailing hierarchy data");
    h.validate();return h;
}
}
