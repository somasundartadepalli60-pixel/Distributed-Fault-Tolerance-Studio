"""Small discrete-event kernel with stable ordering and a bounded event budget."""
from dataclasses import dataclass, field
from heapq import heappop, heappush
from itertools import count
from typing import Callable, Any

@dataclass(order=True)
class Event:
    time: int
    order: int
    sequence: int
    callback: Callable=field(compare=False,repr=False)
    args: tuple=field(compare=False,repr=False,default_factory=tuple)

class EventBudgetExceeded(RuntimeError):
    """The configured simulation generated too much work."""

class Clock:
    def __init__(self, limit=350000):
        self.now=0
        self._sequence=count()
        self._queue=[]
        self.processed=0
        self.limit=limit

    def schedule(self,when,callback,*args,order=10):
        if when<self.now:
            raise ValueError('Cannot schedule an event in the past')
        event=Event(when,order,next(self._sequence),callback,args)
        heappush(self._queue,event)
        return event

    def after(self,delay,callback,*args,order=10):
        if delay<0:
            raise ValueError('Negative event delay')
        return self.schedule(self.now+delay,callback,*args,order=order)

    def run(self,end):
        while self._queue and self._queue[0].time<=end:
            event=heappop(self._queue)
            self.now=event.time
            self.processed+=1
            if self.processed>self.limit:
                raise EventBudgetExceeded('Event budget exceeded; reduce workload')
            event.callback(*event.args)
        self.now=end

    @property
    def pending(self):
        return len(self._queue)
