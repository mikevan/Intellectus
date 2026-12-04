#include "hierarchy.hpp"
#include <fstream>
#include <iostream>
#include <stdexcept>
using namespace nsr;
int main(int argc,char** argv){
    try{
        if(argc!=2)throw std::runtime_error("usage: hierarchy-inspect FILE.nsh");
        std::ifstream file(argv[1],std::ios::binary);
        if(!file)throw std::runtime_error("cannot open hierarchy");
        auto h=decode_hierarchy(file);
        std::cout<<"nodes="<<h.nodes.size()<<" links="<<h.links.size()<<" symbols="<<h.symbols.size()<<"\n";
        for(Id i=0;i<h.nodes.size();++i){
            auto& n=h.nodes[i];
            if(n.level!=Level::Mission)continue;
            std::cout<<"mission="<<h.symbols[n.name]<<" qualification="<<static_cast<unsigned>(n.qualification)<<"\n";
            for(auto id:h.dependencies(i)){
                auto& x=h.nodes[id];
                std::cout<<"dependency "<<id<<" level="<<static_cast<unsigned>(x.level)<<" qualification="<<static_cast<unsigned>(x.qualification)<<" "<<h.symbols[x.name]<<"\n";
            }
        }
    }catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}
