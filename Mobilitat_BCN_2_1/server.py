import csv,zipfile,io,json,datetime,math,functools
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import urlparse,parse_qs
import os
ROOT=Path(__file__).parent
os.chdir(ROOT)
def rows(z,n):
 if n+'.txt' not in z.namelist(): return []
 return csv.DictReader(io.TextIOWrapper(z.open(n+'.txt'),encoding='utf-8-sig'))
def sec(t):
 h,m,s=map(int,t.split(':'));return h*3600+m*60+s
def dist(a,b):return math.hypot((a[0]-b[0])*111.2,(a[1]-b[1])*83.5)
feeds=[]
for file in ['gtfs','TBX','TBS']:
 with zipfile.ZipFile(file+'.zip') as z:
  stops={r['stop_id']:(float(r['stop_lat']),float(r['stop_lon']),r['stop_name']) for r in rows(z,'stops') if r['stop_lat'] and r['stop_lon']}
  routes={r['route_id']:(r['route_short_name'],r['route_type']) for r in rows(z,'routes')}
  trips={r['trip_id']:(r['service_id'],routes[r['route_id']],r.get('shape_id')) for r in rows(z,'trips')}
  dates={};cal=list(rows(z,'calendar'))
  for r in rows(z,'calendar_dates'):dates.setdefault(r['date'],{})[r['service_id']]=r['exception_type']
  times={}; freq={r['trip_id'] for r in rows(z,'frequencies')}
  for r in rows(z,'stop_times'):
   if r['trip_id'] in freq or r['stop_id'] not in stops:continue
   if r['arrival_time'] and r['departure_time']:times.setdefault(r['trip_id'],[]).append((int(r['stop_sequence']),r['stop_id'],sec(r['arrival_time']),sec(r['departure_time'])))
  for v in times.values():v.sort()
  feeds.append((stops,trips,dates,cal,times))
 print('Carregat',file,len(times),flush=True)
@functools.lru_cache(maxsize=3)
def connections(day):
 d=datetime.date.fromisoformat(day); out=[]; points={}
 for i,(stops,trips,dates,cal,times) in enumerate(feeds):
  points.update({(i,k):v for k,v in stops.items()})
  for offset in [-1,0,1]:
   dt=d+datetime.timedelta(days=offset); ds=dt.strftime('%Y%m%d'); active={r['service_id'] for r in cal if r['start_date']<=ds<=r['end_date'] and r[dt.strftime('%A').lower()]=='1'}
   for k,v in dates.get(ds,{}).items():
    if v=='1':active.add(k)
    else:active.discard(k)
   for tid,ts in times.items():
    if tid not in trips or trips[tid][0] not in active:continue
    line=trips[tid][1]; shift=offset*86400
    for a,b in zip(ts,ts[1:]):
     dep=a[3]+shift;arr=b[2]+shift
     if -7200<=dep<=100800 and arr>=dep:out.append((dep,arr,(i,a[1]),(i,b[1]),(i,tid,offset),line))
 out.sort();return out,points

def plan(a,b,when):
 day,clock=when.split('T'); start=sec(clock+':00' if len(clock)==5 else clock); con,p=connections(day); results=[]
 for mode in ['1','3','0','all']:
  best={}; paths={}; onboard={}; near={k:dist(a,v) for k,v in p.items()}; ends={k:dist(b,v) for k,v in p.items()}; grid={}
  for k,v in p.items():grid.setdefault((int(v[0]*300),int(v[1]*300)),[]).append(k)
  def relax(k,t,path):
   if t>=best.get(k,1e20):return
   best[k]=t;paths[k]=path
   v=p[k];x,y=int(v[0]*300),int(v[1]*300)
   for dx in [-1,0,1]:
    for dy in [-1,0,1]:
     for j in grid.get((x+dx,y+dy),[]):
      dd=dist(v,p[j]); tt=t+dd*960+90
      if j!=k and dd<=.25 and tt<best.get(j,1e20):best[j]=tt;paths[j]=path
  for k,dd in near.items():
   if dd<=.9:best[k]=start+dd*960+60;paths[k]=()
  for dep,arr,u,v,tid,line in con:
   if dep<start or dep>start+10800 or (mode!='all' and line[1]!=mode) or line[1] not in ['0','1','3']:continue
   if tid in onboard: path=onboard[tid]
   elif best.get(u,1e20)<=dep:path=paths[u]
   else:continue
   path=path+((u,v,dep,arr,tid,line),);onboard[tid]=path;relax(v,arr,path)
  candidates=[(t+ends[k]*960,k) for k,t in best.items() if ends[k]<=.9 and paths[k]]
  if not candidates:continue
  end,k=min(candidates); path=paths[k]; legs=[]; ps=[a]; distance=0
  for u,v,dep,arr,tid,line in path:
   if not legs or legs[-1]['tid']!=tid:legs.append(dict(tid=tid,line=line[0],mode=line[1],origin=p[u][2],destination=p[v][2],departure=dep,arrival=arr))
   else:legs[-1].update(destination=p[v][2],arrival=arr)
   ps.extend([p[u][:2],p[v][:2]])
  ps.append(b);distance=sum(dist(x,y) for x,y in zip(ps,ps[1:]));results.append(dict(mode=mode,min=(end-start)/60,dist=distance,legs=legs,ps=ps))
 return results
class Handler(SimpleHTTPRequestHandler):
 def do_GET(self):
  u=urlparse(self.path)
  if u.path!='/plan':return super().do_GET()
  try:
   q=parse_qs(u.query);a=json.loads(q['a'][0]);b=json.loads(q['b'][0]);result=plan(a,b,q['when'][0]);data=json.dumps(result).encode();self.send_response(200)
  except Exception as e:data=json.dumps({'error':str(e)}).encode();self.send_response(400)
  self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(data)
if __name__=='__main__':
 print('Obre http://localhost:8000',flush=True);ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
