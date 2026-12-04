// Narrow engineering harness: compile graph once, then predict a sequence.
// The graph is binary; line-based inputs/outputs are only test instrumentation.
#include "engine.hpp"
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <algorithm>
using namespace nsr;
int main(int argc,char** argv) {
    try {
        if(argc!=2)throw std::runtime_error("usage: nsr-predict graph.nsr");
        std::ifstream file(argv[1],std::ios::binary);
        if(!file)throw std::runtime_error("cannot open graph");
        const auto g=decode(file);
        auto symbol=[&](const std::string& s)->Id{
            auto i=std::find(g.symbols.begin(),g.symbols.end(),s);
            if(i==g.symbols.end())throw std::runtime_error("unknown symbol");
            return static_cast<Id>(i-g.symbols.begin());
        };
        auto read_fields=[&](std::istringstream& in) {
            State values;std::string name;
            while(in>>name){
                std::int64_t val;if(!(in>>val)||!values.emplace(symbol(name),val).second)
                    throw std::runtime_error("invalid or duplicate field");
            }
            return values;
        };
        Epoch state;
        std::string line;
        while(std::getline(std::cin,line)){
            std::istringstream in(line);std::string command;
            if(!(in>>command))continue;
            if(command=="BASE"){
                state={0,read_fields(in)};
            }else{
                Id name=symbol(command);
                auto f=std::find_if(g.flows.begin(),g.flows.end(),[&](const Flow& f){return f.name==name;});
                if(f==g.flows.end())throw std::runtime_error("unknown flow");
                auto r=predict(g,static_cast<Id>(f-g.flows.begin()),state,read_fields(in));
                state=std::move(r.after);
                std::cout<<(r.accepted?"accept":"reject")<<" "<<state.sequence;
                for(const auto& p:state.fields)std::cout<<" "<<g.symbols[p.first]<<" "<<p.second;
                std::cout<<"\n";
            }
        }
    }catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}
