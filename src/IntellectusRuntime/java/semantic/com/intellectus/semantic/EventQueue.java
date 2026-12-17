package com.intellectus.semantic;

import com.google.gson.*;
import java.util.*;
import static com.intellectus.semantic.Json.*;

/** One run. Commit all completions at t before admitting work at t. */
final class EventQueue {
    record Job(String id, String party, String operation, int ready, int duration, String error) {}
    record Finish(Job job, int end) {}
    interface Listener { void finished(Job job, int minute) throws Exception; }

    private final JsonObject operations;
    private final Map<String,Integer> free = new HashMap<>();
    private final List<Job> pending = new ArrayList<>();
    private final PriorityQueue<Finish> running = new PriorityQueue<>(
        Comparator.comparingInt(Finish::end).thenComparing(f -> f.job().id()));
    private final Set<String> ids = new HashSet<>();
    private int now = -1;
    final JsonArray calls = new JsonArray(), ledger = new JsonArray();
    final JsonObject bindings = new JsonObject(), waits = new JsonObject();

    EventQueue(JsonObject schema) {
        operations = schema.getAsJsonObject("operations");
        schema.getAsJsonObject("resources").entrySet().forEach(e -> free.put(e.getKey(),e.getValue().getAsInt()));
    }

    void submit(Job job) {
        check(ids.add(job.id()),"duplicate job");
        check(job.ready() >= now && job.ready() <= 1440 && job.duration()>0 && job.duration()<=1440,"job time");
        pending.add(job);
    }

    private JsonObject demand(Job job) {
        return operations.getAsJsonObject(job.operation()).getAsJsonObject("uses");
    }

    private boolean available(Job job) {
        return demand(job).entrySet().stream().allMatch(e -> free.get(e.getKey()) >= e.getValue().getAsInt());
    }

    private void start(Job job) {
        int end = now + job.duration();
        check(end<=1440,"day overflow");
        for (var entry : demand(job).entrySet()) {
            int units = entry.getValue().getAsInt();
            free.merge(entry.getKey(),-units,Integer::sum);
            ledger.add(obj("call",job.id(),"resource",entry.getKey(),"units",units,"start",now,"end",end));
        }
        waits.addProperty(job.id(),now-job.ready());
        bindings.add(job.id(),obj("party",job.party(),"operation",job.operation()));
        calls.add(obj("id",job.id(),"start",now,"end",end,"exception",job.error()));
        running.add(new Finish(job,end));
    }

    private void admit() {
        pending.sort(Comparator.comparingInt(Job::ready).thenComparing(Job::id));
        for (var it=pending.iterator(); it.hasNext();) {
            var job=it.next();
            if (job.ready()<=now && available(job)) {
                start(job);
                it.remove();
            }
        }
    }

    void run(Listener listener) throws Exception {
        while (!pending.isEmpty() || !running.isEmpty()) {
            int next = running.isEmpty() ? Integer.MAX_VALUE : running.peek().end();
            for (Job job : pending)
                if (job.ready()>now) next=Math.min(next,job.ready());
            check(next!=Integer.MAX_VALUE,"blocked queue");
            now=next;
            while (!running.isEmpty() && running.peek().end()==now) {
                var job=running.remove().job();
                demand(job).entrySet().forEach(e -> free.merge(e.getKey(),e.getValue().getAsInt(),Integer::sum));
                listener.finished(job,now);
            }
            admit();
        }
    }
}
