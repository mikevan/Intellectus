// Native NST1 interval queries. No quadratic edge table is stored.
#include <cstdint>
#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <stdexcept>
#include <set>
#include <cstring>
#include <algorithm>
#include <sstream>
using Id=std::uint32_t;
constexpr Id none=UINT32_MAX;
void need(bool v,const char* m){if(!v)throw std::runtime_error(m);}
std::uint64_t readn(std::istream& in,unsigned n){
    std::uint64_t v=0;for(unsigned i=0;i<n;++i){int c=in.get();need(c!=EOF,"truncated graph");v|=std::uint64_t(static_cast<unsigned char>(c))<<(8*i);}return v;
}
Id u32(std::istream& in){return static_cast<Id>(readn(in,4));}
struct Span{
    Id id,type,definition,flow,parent,resource,start_seq,end_seq;
    std::uint64_t start,end;
    Id thread_start,thread_end,kind,before,after;
};
int main(int argc,char** argv){
 try{
    need(argc==2||argc==3,"usage: temporal-inspect FILE.nst [CLAIMS.tsv]");
    std::ifstream in(argv[1],std::ios::binary);char m[4];in.read(m,4);need(bool(in)&&(std::memcmp(m,"NST1",4)==0||std::memcmp(m,"NST2",4)==0),"bad magic");
    bool v2=std::memcmp(m,"NST2",4)==0;
    Id ns=u32(in),nn=u32(in),run=u32(in),hash=u32(in);auto pid=readn(in,8),base=readn(in,8),wall=readn(in,8);
    need(ns<=100000&&nn<=100000&&run<ns&&hash<ns,"record limit");
    std::vector<std::string> symbols;std::set<std::string> unique;std::size_t total=0;
    for(Id i=0;i<ns;++i){Id n=u32(in);total+=n;need(n&&n<=1048576&&total<=16777216,"symbol limit");std::string s(n,'\0');in.read(s.data(),n);need(bool(in)&&unique.insert(s).second,"invalid symbol");symbols.push_back(std::move(s));}
    std::vector<Span> spans;
    for(Id i=0;i<nn;++i){Span s{};s.id=u32(in);s.type=u32(in);s.definition=u32(in);s.flow=u32(in);s.parent=u32(in);s.resource=u32(in);s.start_seq=u32(in);s.end_seq=u32(in);s.start=readn(in,8);s.end=readn(in,8);s.thread_start=u32(in);s.thread_end=u32(in);s.kind=static_cast<Id>(readn(in,1));s.before=u32(in);s.after=u32(in);spans.push_back(s);}
    need(in.peek()==EOF&&!in.bad(),"trailing graph bytes");
    auto opt=[&](Id s){return s==none||s<ns;};
    std::set<Id> ids,seq;
    std::vector<std::pair<Id,std::uint64_t>> clocks;
    for(Id i=0;i<nn;++i){
        auto& s=spans[i];need(s.id<ns&&ids.insert(s.id).second&&s.type<ns&&opt(s.definition)&&opt(s.resource)&&opt(s.before)&&opt(s.after),"invalid symbol reference");
        need(s.start<=s.end&&s.start_seq<s.end_seq&&s.start_seq>0&&s.end_seq<=2*nn&&seq.insert(s.start_seq).second&&seq.insert(s.end_seq).second&&s.kind<=(v2?2u:1u),"invalid span");
        clocks.emplace_back(s.start_seq,s.start);clocks.emplace_back(s.end_seq,s.end);
        need((s.flow==none)==(s.definition==none),"missing flow identity");
        if(s.flow!=none){need(s.flow<nn,"invalid flow reference");auto& r=spans[s.flow];need(r.flow==s.flow&&r.definition==s.definition&&r.start_seq<=s.start_seq,"invalid flow root");}
        if(s.parent!=none)need(s.parent<nn&&spans[s.parent].start_seq<s.start_seq,"invalid parent");
    }
    std::sort(clocks.begin(),clocks.end());for(std::size_t i=1;i<clocks.size();++i)need(clocks[i-1].second<=clocks[i].second,"nonmonotonic event order");
    std::cout<<"run="<<symbols[run]<<" trace_sha256="<<symbols[hash]<<" process="<<pid<<" origin_ns="<<base<<" wall_origin_ns="<<wall<<" activities="<<nn<<"\n";
    std::uint64_t overlap=0,same_type=0,same_resource=0,different_definition=0,parents=0,contained=0;
    std::vector<Id> order(nn);
    for(Id i=0;i<nn;++i){order[i]=i;auto& s=spans[i];if(s.parent!=none){++parents;auto& p=spans[s.parent];if(p.start<=s.start&&s.end<=p.end)++contained;}}
    std::sort(order.begin(),order.end(),[&](Id a,Id b){return spans[a].start<spans[b].start;});
    // Sweep: only compare intervals still overlapping, not every historical pair.
    std::vector<Id> active;
    for(auto i:order){
      auto& a=spans[i];active.erase(std::remove_if(active.begin(),active.end(),[&](Id j){return spans[j].end<=a.start;}),active.end());
      for(auto j:active){auto& b=spans[j];if(a.flow==none||b.flow==none||a.flow==b.flow||std::max(a.start,b.start)>=std::min(a.end,b.end))continue;
        ++overlap;
        if(a.type==b.type){++same_type;if(a.definition!=b.definition)++different_definition;if(a.resource!=none&&a.resource==b.resource)++same_resource;
          std::cout<<"same_activity_overlap "<<symbols[a.type]<<" flow="<<symbols[spans[a.flow].id]<<" flow="<<symbols[spans[b.flow].id]<<" same_resource="<<(a.resource!=none&&a.resource==b.resource)<<" different_definition="<<(a.definition!=b.definition)<<"\n";}
      }
      active.push_back(i);
    }
    std::cout<<"parent_links="<<parents<<" contained_intervals="<<contained<<" cross_flow_overlap_pairs="<<overlap<<" same_type_pairs="<<same_type<<" same_resource_same_type_pairs="<<same_resource<<" different_definition_same_type_pairs="<<different_definition<<"\n";
    std::vector<Id> roots;
    for(auto i:order)if(spans[i].flow==i)roots.push_back(i);
    if(argc==3){
      std::ifstream claims(argv[2]);need(bool(claims),"cannot read claims");
      std::string line;unsigned correct=0,count=0;
      auto root_at=[&](const std::string& raw)->const Span&{
        std::size_t end=0;auto x=std::stoull(raw,&end);need(end==raw.size()&&x<roots.size(),"invalid claim flow index");return spans[roots[x]];
      };
      while(std::getline(claims,line)){
        if(line.empty())continue;
        std::istringstream text(line);std::vector<std::string> f;std::string cell;
        while(std::getline(text,cell,'\t'))f.push_back(cell);
        need(f.size()>=3,"invalid claim");bool pass=false;
        if(f[0]=="FLOW"&&f.size()==3)pass=symbols[root_at(f[1]).definition]==f[2];
        else if(f[0]=="BEFORE"&&f.size()==3)pass=root_at(f[1]).end<=root_at(f[2]).start;
        else if(f[0]=="OUTCOME"&&f.size()==3)pass=(root_at(f[1]).kind==2?"observed-exit":root_at(f[1]).kind?"throw":"return")==f[2];
        else if(f[0]=="STATE"&&f.size()==4){
          const auto& r=root_at(f[1]);need(f[2]=="before"||f[2]=="after","invalid state side");
          auto ref=f[2]=="before"?r.before:r.after;pass=ref!=none&&symbols[ref]==f[3];
        }else throw std::runtime_error("unknown claim");
        ++count;correct+=pass;std::cout<<"claim "<<count<<" "<<(pass?"verified":"contradicted")<<" "<<line<<"\n";
      }
      std::cout<<"verified_claims="<<correct<<" total_claims="<<count<<"\n";
      if(correct!=count)return 2;
    }
    for(Id i=0;i<nn;++i){auto& s=spans[i];if(s.flow!=i)continue;
      std::cout<<"flow "<<symbols[s.definition]<<" id="<<symbols[s.id]<<" start_ns="<<s.start<<" end_ns="<<s.end<<" outcome="<<(s.kind==2?"observed-exit":s.kind?"throw":"return");
      if(s.before!=none)std::cout<<" before="<<symbols[s.before];if(s.after!=none)std::cout<<" after="<<symbols[s.after];std::cout<<"\n";
    }
 }catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}
