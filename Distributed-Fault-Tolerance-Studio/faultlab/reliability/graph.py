"""Evaluate a coherent system graph and derive minimal cut sets."""
from itertools import combinations

class Graph:
    def __init__(self,model):
        self.model=model
        self.components={x.name:x for x in model.components}
        self.causes={x.name:x for x in model.common_causes}
        self.gates={x.name:x for x in model.gates}
        self.names=tuple(self.components)+tuple(self.causes)
        self.order=self._topological_order()
        self.membership={name:set() for name in self.components}
        for cause in self.causes.values():
            for member in cause.members:
                self.membership[member].add(cause.name)

    def _topological_order(self):
        result=[]
        seen=set()
        def append(name):
            if name in self.components or name in seen:
                return
            for child in self.gates[name].inputs:
                append(child)
            seen.add(name)
            result.append(name)
        append(self.model.output)
        return result

    def physical_states(self,up,maintenance=frozenset()):
        return {
            name: bool(up[name] and name not in maintenance and all(up[cause] for cause in self.membership[name]))
            for name in self.components
        }

    def evaluate(self,up,maintenance=frozenset(),details=False):
        values=self.physical_states(up,maintenance)
        for name in self.order:
            gate=self.gates[name]
            inputs=[values[child] for child in gate.inputs]
            if gate.kind=='all':
                values[name]=all(inputs)
            elif gate.kind=='any':
                values[name]=any(inputs)
            else:
                values[name]=sum(inputs)>=gate.threshold
        if details:
            return values
        return values[self.model.output]

    def minimal_cuts(self,max_order=3,limit=100):
        baseline={name:True for name in self.names}
        found=[]
        checked=0
        truncated=False
        for size in range(1,min(max_order,len(self.names))+1):
            for candidates in combinations(self.names,size):
                candidate=set(candidates)
                if any(set(cut)<=candidate for cut in found):
                    continue
                checked+=1
                states=baseline|{name:False for name in candidates}
                if not self.evaluate(states):
                    found.append(candidates)
                    if len(found)>=limit:
                        truncated=True
                        break
            if truncated:
                break
        return {
            'cuts':[list(cut) for cut in found],
            'checked':checked,
            'max_order':max_order,
            'truncated':truncated,
            'explanation':'A cut is a minimal combination of unavailable basic events that makes the output unavailable.',
        }

    def dependencies(self):
        return [
            {
                'gate':name,
                'kind':self.gates[name].kind,
                'inputs':self.gates[name].inputs,
                'required':len(self.gates[name].inputs) if self.gates[name].kind=='all' else
                           1 if self.gates[name].kind=='any' else self.gates[name].threshold,
            }
            for name in self.order
        ]
