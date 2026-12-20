"""Network connectivity, failures and cached shortest-path lookup."""
from collections import defaultdict
from heapq import heappop, heappush
from math import inf

from .model import link_name

class Network:
    def __init__(self, config):
        self.locations={item.name:item for item in config.locations}
        self.links={link_name(item.source,item.destination):item for item in config.links}
        self.replicas={item.name:item for item in config.replicas}
        self.up_locations={name:True for name in self.locations}
        self.up_links={name:True for name in self.links}
        self.up_replicas={name:True for name in self.replicas}
        self.forced={'location':{},'link':{},'replica':{}}
        self._paths={}

    def update(self, rng, scheduled):
        changes=[]
        for item in scheduled:
            entity, action=item.kind.rsplit('_',1)
            if action=='down':
                self.forced[entity][item.target]=False
            else:
                self.forced[entity].pop(item.target,None)
                getattr(self,f'up_{entity}s')[item.target]=True
            changes.append({'kind':item.kind,'target':item.target,'source':'schedule'})
        for entity,specs,states in (
            ('location',self.locations,self.up_locations),
            ('link',self.links,self.up_links),
            ('replica',self.replicas,self.up_replicas),
        ):
            for name,spec in specs.items():
                old=states[name]
                if name in self.forced[entity]:
                    states[name]=False
                elif old:
                    states[name]=rng.random()>=spec.failure
                else:
                    states[name]=rng.random()<spec.recovery
                if states[name]!=old:
                    changes.append({'kind':f'{entity}_{"up" if states[name] else "down"}','target':name,'source':'state'})
        self._paths.clear()
        return changes

    def replica_online(self,name):
        return self.up_replicas[name] and self.up_locations[self.replicas[name].location]

    def adjacency(self):
        result=defaultdict(list)
        for name,link in self.links.items():
            if self.up_links[name] and self.up_locations[link.source] and self.up_locations[link.destination]:
                result[link.source].append((link.destination,link.latency))
                result[link.destination].append((link.source,link.latency))
        return result

    def distances(self,origin):
        if origin in self._paths:
            return self._paths[origin]
        distances={}
        if self.up_locations[origin]:
            graph=self.adjacency()
            queue=[(0,origin)]
            while queue:
                distance,node=heappop(queue)
                if node in distances:
                    continue
                distances[node]=distance
                for neighbor,weight in graph[node]:
                    if neighbor not in distances:
                        heappush(queue,(distance+weight,neighbor))
        self._paths[origin]=distances
        return distances

    def distance(self,a,b):
        return self.distances(a).get(b,inf)

    def components(self):
        remaining={name for name,up in self.up_locations.items() if up}
        components=[]
        while remaining:
            origin=min(remaining)
            group=set(self.distances(origin))
            components.append(sorted(group))
            remaining.difference_update(group)
        return components

    def snapshot(self):
        return {
            'locations':dict(self.up_locations),
            'links':dict(self.up_links),
            'replicas':{name:self.replica_online(name) for name in self.replicas},
            'components':self.components(),
        }
