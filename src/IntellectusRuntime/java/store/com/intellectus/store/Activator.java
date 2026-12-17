package com.intellectus.store;

import com.intellectus.api.KnowledgeStore;
import org.osgi.framework.*;

public final class Activator implements BundleActivator {
    private ServiceRegistration<KnowledgeStore> registration;
    public void start(BundleContext context) throws Exception {
        var store = new FileStore(context.getDataFile("evidence").toPath());
        registration = context.registerService(KnowledgeStore.class, store, null);
    }
    public void stop(BundleContext context) { registration.unregister(); }
}
