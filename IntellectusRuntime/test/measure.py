import os, sys, subprocess
from pathlib import Path
from dependencies import root, prepare

os.chdir(root)
work = Path(sys.argv[1]).resolve()
jdk = Path(os.environ["JAVA_HOME"])/"bin"
gson, agent, cli = prepare()
out = work/"test-classes"
cp = os.pathsep.join(map(str,[out, gson, agent, cli, work/"bundles/api", work/"bundles/semantic", work/"bundles/store",work/"bundles/probe",work/"bundles/provider",work/"bundles/persistence",work/"apache-karaf-4.4.13/lib/boot/osgi.core-8.0.0.jar"]))
def run(*args):
    subprocess.run(args, check=True)
run(jdk/"javac", "-encoding","UTF-8","-cp",cp,"-d",out,"IntellectusRuntime/test/Direct.java","IntellectusRuntime/test/RegistryChecks.java","IntellectusRuntime/test/Report.java")
run(jdk/"java",f"-javaagent:{agent}=includes=com.intellectus.*,output=none,sessionid=direct","-cp",cp,"Direct",work)
run(jdk/"java","-cp",cp,"Report",work)
run("node","IntellectusRuntime/test/deeptest.cjs",work)
