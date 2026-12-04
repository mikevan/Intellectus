"""Opt-in Witness temporal execution recorder, independent of boundary parity records.

Explicitly selected operations only. No argument or return-value recording unless
an observer supplies a bounded state projection. Monotonic time is comparable only
within this recorder/process; wall time is provenance, not a causal ordering.
"""
from contextvars import ContextVar
from contextlib import contextmanager
import functools
import inspect
import json
import os
import threading
import sys
from pathlib import Path
import time
import uuid

class TemporalRecorder:
    def __init__(self, path):
        self.run_id=uuid.uuid4().hex
        self.pid=os.getpid()
        self._sequence=0
        self._lock=threading.Lock()
        self._stack=ContextVar("witness_temporal_stack_"+self.run_id,default=())
        self._file=open(path,"x",encoding="utf-8")
        self.errors=0

    def close(self):
        with self._lock:self._file.close()

    def __enter__(self):return self
    def __exit__(self,*_):self.close()

    def _emit(self, event):
        try:
            with self._lock:
                self._sequence+=1
                event.update(run_id=self.run_id,process_id=self.pid,sequence=self._sequence,
                             monotonic_ns=str(time.monotonic_ns()),wall_ns=str(time.time_ns()),
                             thread_id=threading.get_native_id())
                self._file.write(json.dumps(event,separators=(",",":"),ensure_ascii=False)+"\n")
                self._file.flush()
        except Exception:
            # Instrumentation never changes subject outcomes; errors invalidate coverage.
            self.errors+=1

    def _state(self,snapshot):
        if snapshot is None:return None
        try:return snapshot()
        except Exception:
            self.errors+=1
            return None

    @contextmanager
    def span(self,activity_type,*,flow_definition=None,resource=None,snapshot=None,observed_exit=False):
        stack=self._stack.get()
        instance=uuid.uuid4().hex
        parent=stack[-1]["activity_id"] if stack else None
        if flow_definition is not None:
            flow_id=instance
            flow_type=flow_definition
        elif stack:
            flow_id=stack[-1]["flow_instance"]
            flow_type=stack[-1]["flow_definition"]
        else:
            # Detached activities are traceable, but not assigned an invented flow.
            flow_id=None;flow_type=None
        identity=dict(activity_id=instance,activity_type=activity_type,flow_instance=flow_id,
                      flow_definition=flow_type,parent_activity=parent,resource=resource)
        token=self._stack.set(stack+(identity,))
        self._emit(dict(identity,event="start",state=self._state(snapshot)))
        outcome="observed-exit" if observed_exit else "return"
        try:
            yield instance
        except BaseException:
            outcome="throw"
            raise
        finally:
            try:self._emit(dict(identity,event="end",outcome=outcome,state=self._state(snapshot)))
            finally:self._stack.reset(token)

    def wrap(self,function,activity_type,*,resource=None):
        if inspect.iscoroutinefunction(function):
            @functools.wraps(function)
            async def wrapped(*args,**kwargs):
                with self.span(activity_type,resource=resource):
                    return await function(*args,**kwargs)
        else:
            @functools.wraps(function)
            def wrapped(*args,**kwargs):
                with self.span(activity_type,resource=resource):
                    return function(*args,**kwargs)
        return wrapped

    @contextmanager
    def profile_package(self, package, *, resource=None):
        """Record Python profile call/exit segments in selected files.

        A profile return event may be a normal return, exception unwind, or
        generator suspension. It is deliberately not called a successful return.
        No arguments, local variables, return values, or line-level security
        details are captured. Existing profiling tools are not displaced.
        """
        root=Path(package).resolve()
        if sys.getprofile() is not None or threading.getprofile() is not None:
            raise RuntimeError("another Python profiler is active")
        local=threading.local()
        file_cache={}
        def selected(filename):
            known=file_cache.get(filename)
            if known is not None:return known
            try:
                p=Path(filename).resolve();known=p.is_relative_to(root)
            except Exception:known=False
            file_cache[filename]=known
            return known
        def profile(frame,event,arg):
            try:
                if event not in ("call","return") or not selected(frame.f_code.co_filename):return
                spans=getattr(local,"spans",None)
                if spans is None:spans={};local.spans=spans
                if event=="call" and self._stack.get():
                    code=frame.f_code
                    label=Path(code.co_filename).name+":"+code.co_qualname+":"+str(code.co_firstlineno)
                    ctx=self.span(label,resource=resource,observed_exit=True)
                    ctx.__enter__();spans[id(frame)]=ctx
                elif event=="return":
                    ctx=spans.pop(id(frame),None)
                    if ctx:ctx.__exit__(None,None,None)
            except Exception:
                self.errors+=1
        threading.setprofile(profile);sys.setprofile(profile)
        try:yield
        finally:
            sys.setprofile(None);threading.setprofile(None)
